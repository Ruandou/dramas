"""python3 -B -m unittest script.test_review_views；内存模拟登记、文件及 PNG 元信息。"""
from contextlib import redirect_stderr, redirect_stdout
from io import BytesIO, StringIO
from pathlib import Path
import unittest
from unittest.mock import MagicMock, patch

from script import review_views as rv


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.root = Path("/样剧")
        self.assets = {
            "CHAR-001-L01": dict(name="甲", anchor="left hip knot", views=dict(
                front="front", left="knot", right="plain", back="seam")),
            "SCENE-001": dict(name="双门铺", anchor="two hooks", views=dict(
                main="west", left="south", right="north", reverse="east"),
                stations=dict(reverse="move to west threshold and look east"),
                props={"PROP-001": dict(visible=["left"], contact="fixed on south wall")}),
            "SCENE-001-night": dict(delta="moonlight only"),
            "PROP-001": dict(name="钟", anchor="copper", views=dict(
                front="dial", side="edge", back="screw", detail="scratch")),
        }
        self.files = {}
        self.blocked = {}

        def lookup(key):
            if key in self.blocked:
                raise ValueError(self.blocked[key])
            return "registered" if key in self.files else None

        def open_file(path, mode):
            self.assertEqual(mode, "rb")
            return BytesIO(self.files[path.stem])

        self.png = MagicMock(format="PNG", is_animated=False, size=(1600, 2848))
        self.png.__enter__.return_value = self.png
        mocks = [
            patch.object(rv.pv, "assert_valid_drama_project_root", return_value=self.root),
            patch.object(rv.pv, "read_yaml", return_value={"assets": self.assets}),
            patch.object(rv.pv, "spec_ratio", return_value="9:16"),
            patch.object(rv.pv.Inventory, "lookup", side_effect=lookup),
            patch.object(Path, "resolve", lambda path: path),
            patch.object(Path, "is_file", lambda path: path.stem in self.files),
            patch.object(Path, "open", open_file),
            patch.object(rv.Image, "open", return_value=self.png),
        ]
        for mock in mocks:
            mock.start()
            self.addCleanup(mock.stop)

    def run_cli(self, *args):
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                code = rv.main(["--project-root", str(self.root), *args])
            except SystemExit as exc:
                code = exc.code
        return code, out.getvalue(), err.getvalue()

    def fill(self, *keys):
        for key in keys:
            folder, _ = rv.pv.identify(key)
            for view in rv.pv.VIEWS[folder]:
                stem = rv.pv.view_stem(key, view)
                self.files[stem] = stem.encode()

    def test_design_only_and_selected_ids(self):
        args = ["--ids", "CHAR-001-L01,SCENE-001", "PROP-001"]
        code, page, err = self.run_cli(*args)
        self.assertEqual((code, err), (0, ""))
        self.assertTrue(page.startswith("<!doctype html>"))
        self.assertTrue(page.rstrip().endswith("</html>"))
        self.assertEqual(page.count("<article "), 3)
        self.assertEqual(page.count("<figure "), 12)
        self.assertIn("<b>12</b>未生成", page)
        self.assertNotIn("<img", page)
        self.assertNotIn("-night", page)
        self.assertIn("本人左侧", page)
        self.assertIn("指定机位 · move to west threshold and look east", page)
        self.assertNotIn("原地转向 · 180°", page)
        self.assertIn("接触面 · PROP-001 · fixed on south wall", page)
        self.assertEqual(self.run_cli("--strict", *args), (1, page, ""))
        self.png.verify.assert_not_called()

    def test_episode_usage_on_panel(self):
        report = dict(summary=dict(total=dict(distinct=1, missing=1, blocked=0), shots=dict(count=1),
                                   segments=dict(count=1, missing=1)),
                      usage={"CHAR-001-L01-v-left": dict(shots=["EP01-S02"], segments=["EP01-SEG01"])})
        with patch.object(rv.episode_views, "audit", return_value=report):
            code, page, _ = self.run_cli("--ep", "EP01", "--ids", "CHAR-001-L01")
        self.assertEqual(code, 0)
        for fragment in ["分段直接缺 1 张", "1 镜　S02", "1 段　SEG01", "本集未选用"]:
            self.assertIn(fragment, page)

    def test_local_only_pending_and_registry_mismatch(self):
        self.files["PROP-001"] = b"front"
        self.blocked["PROP-001"] = "本地已有图但未登记"
        self.blocked["PROP-001-v-side"] = "登记与本地不符，缺图"
        code, page, _ = self.run_cli("--strict", "--ids", "PROP-001")
        self.assertEqual(code, 1)
        self.assertIn("<b>1</b>待登记", page)
        self.assertIn("<b>1</b>异常", page)
        self.assertIn("<b>2</b>未生成", page)
        self.assertIn("登记与本地不符", page)
        self.assertIn("PROP-001 · 待登记", page)
        self.assertEqual(page.count("<img "), 1)
        self.assertIn('src="../assets/props/PROP-001.png"', page)
        self.assertNotIn(str(self.root), page)
        self.assertNotIn("https:", page)

    def test_ep_local_previews_filter_and_strict_registration_are_independent(self):
        self.fill("CHAR-001-L01")
        stem = "CHAR-001-L01-v-left"
        del self.files[stem]
        self.files["EP01_导演台"] = b"test"
        report = dict(summary=dict(total=dict(distinct=1, missing=1, blocked=0), shots=dict(count=1),
                                   segments=dict(count=1, missing=1)),
                      usage={stem: dict(shots=["EP01-S02"], segments=["EP01-SEG01"])})

        def preview(docs, data, checks):
            self.assertEqual((docs, data["ep"], data["ratio"]), (self.root / "docs", "EP01", "9:16"))
            self.assertEqual(checks[stem].state, "missing")
            data["images"][stem].update(local=True, src=f"EP01_补角/{stem}.png",
                                        size="941 × 1672", issues=["小于交付尺寸 1600×2848"])

        args = ("--strict", "--ids", "CHAR-001-L01")
        with patch.object(rv.episode_views, "audit", return_value=report), \
             patch.object(rv, "attach_previews", side_effect=preview) as attach:
            code, plain, _ = self.run_cli(*args)
            self.assertEqual(code, 1)
            self.assertIn("<b>1</b>未生成", plain)
            self.assertNotIn("本地审片", plain)
            attach.assert_not_called()
            code, page, _ = self.run_cli(*args, "--ep", "EP01")
            attach.assert_called_once()
        self.assertEqual(code, 1)
        for fragment in ("<b>0</b>未生成", "<b>1</b>本地审片", "<b>3</b>已登记",
                         'href="EP01_导演台.html"', f'src="EP01_补角/{stem}.png"',
                         '<option value="local">', "本页分段选图可看 1/1",
                         "小于交付尺寸 1600×2848", "本地审片 · 未登记", "分段直接缺 1 张"):
            self.assertIn(fragment, page)
        self.assertEqual(page.count("<img "), 4)

    def test_ready_not_visual_approval(self):
        self.fill("CHAR-001-L01")
        code, page, _ = self.run_cli("--strict", "--ids", "CHAR-001-L01")
        self.assertEqual(code, 0)
        self.assertIn("不代表视觉验收通过", page)
        self.assertIn("<b>4</b>已登记", page)
        self.assertEqual(page.count("1600 × 2848"), 4)
        self.assertIn('href="../assets/looks/CHAR-001-L01-v-left.png"', page)
        self.assertEqual(page.count("<img "), 4)
        self.assertEqual(self.png.verify.call_count, 4)

    def test_variant_requires_filtered_dependencies(self):
        self.fill("SCENE-001-night", "SCENE-001")
        args = ["--strict", "--ids", "SCENE-001-night"]
        code, page, _ = self.run_cli(*args)
        self.assertEqual(code, 1)
        self.assertIn("状态变化 · moonlight only", page)
        self.assertIn("依赖缺口 1", page)
        self.assertIn("SCENE-001-v-left · 已登记", page)
        self.assertIn("PROP-001 · 未生成", page)
        self.files["PROP-001"] = b"clock"
        self.assertEqual(self.run_cli(*args)[0], 0)

    def test_identical_files_are_only_errors_within_a_group(self):
        self.fill("CHAR-001-L01", "PROP-001")
        args = ["--strict", "--ids", "CHAR-001-L01,PROP-001"]
        self.files["PROP-001"] = self.files["CHAR-001-L01"]
        self.assertEqual(self.run_cli(*args)[0], 0)
        self.files["PROP-001-v-side"] = self.files["PROP-001"]
        code, page, _ = self.run_cli(*args)
        self.assertEqual(code, 1)
        self.assertIn("<b>2</b>异常", page)
        self.assertIn("与 PROP-001-v-side 为完全相同的文件", page)

    def test_old_main_size_is_not_enough_for_new_views(self):
        self.png.size = (941, 1672)
        self.fill("PROP-001")
        code, page, _ = self.run_cli("--strict", "--ids", "PROP-001")
        self.assertEqual(code, 1)
        self.assertEqual(page.count("新参考图尺寸不足"), 3)
        with patch.object(rv.vr, "requires_views", return_value=True):
            self.assertEqual(self.run_cli("--ids", "PROP-001")[1].count("新参考图尺寸不足"), 4)

    def test_wrong_size_format_corruption_and_symlinks(self):
        self.files["PROP-001"] = b"front"

        def issues():
            check = rv.inspect(self.root, "PROP-001", "9:16", "ready")
            self.assertEqual(check.state, "error")
            return " ".join(check.issues)

        self.png.size = (9, 16)
        self.assertIn("短边", issues())
        self.png.size = (1672, 940)
        self.assertIn("偏离 9:16", issues())
        self.png.format = "JPEG"
        self.assertIn("须为静态 PNG", issues())
        self.png.format = "PNG"
        self.png.verify.side_effect = SyntaxError("invalid PNG checksum")
        self.assertIn("损坏", issues())
        with patch.object(Path, "resolve", return_value=self.root):
            self.assertIn("符号链接", issues())

    def test_design_escaping_and_rejection_before_output(self):
        self.assets["PROP-001"]["name"] = '<script>alert("unsafe")</script>'
        self.assets["PROP-001"]["views"]["side"] = "A & B"
        _, page, _ = self.run_cli("--ids", "PROP-001")
        self.assertIn("&lt;script&gt;", page)
        self.assertIn("A &amp; B", page)
        self.assertNotIn("<script>alert", page)
        for ids in ("PROP-001,PROP-001", "../PROP-001", "PROP-001-v-side"):
            code, page, err = self.run_cli("--ids", ids)
            self.assertEqual((code, page), (2, ""))
            self.assertTrue(err)


if __name__ == "__main__":
    unittest.main()
