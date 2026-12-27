"""python3 -B -m unittest script.test_episode_views；只在临时目录创建测试数据。"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import yaml

from script import episode_views as ev


class EpisodeViewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "Test"
        self.root.mkdir()
        (self.root / "制片规范.md").touch()
        self.frame = self.root / "assets/keyframes/first.png"
        self.frame.parent.mkdir(parents=True)
        self.frame.write_bytes(b"fixture")
        self.source = self.root / "剧本/EP01"
        self.selection = self.root / "docs/EP01_选图预案.yaml"
        self.design = self.root / "资产/四视图.yaml"
        self.scene = "SCENE-001"
        self.night = "SCENE-001-night"
        self.designs = {self.scene: dict(anchor="door", views=dict(main="a", left="b", right="c", reverse="d")),
                        self.night: dict(delta="light")}
        self.put(self.design, dict(assets=self.designs))

        def item():
            return dict(assets=dict(scene_urls={self.scene: self.url(self.night)},
                                    first_frame="assets/keyframes/first.png"),
                        api=dict(content_roles=[dict(label="图1", file=self.scene, role="reference_image"),
                                                dict(label="图2", file="first_frame", role="first_frame")]),
                        refs=dict(scene_id=self.scene))

        self.shots = [dict(item(), shot_id=sid) for sid in ("EP01-S01", "EP01-S02")]
        self.segs = [dict(item(), segment_id="EP01-SEG01", shot_ids=["EP01-S01", "EP01-S02"])]
        self.plan = dict(shots={i["shot_id"]: {self.scene: "reverse"} for i in self.shots},
                         segments={"EP01-SEG01": {self.scene: "main"}})
        self.write()

    def url(self, stem):
        return f"https://cdn.example/scenes/Test/{stem}.png"

    def put(self, path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(yaml.safe_dump(value, allow_unicode=True), encoding="utf-8")

    def write(self):
        self.put(self.source / "EP01_shots.yaml", dict(episode_id="EP01", shots=self.shots))
        self.put(self.source / "EP01_segments.yaml", dict(episode_id="EP01", segments=self.segs))
        self.put(self.selection, self.plan)

    def register(self, *stems):
        folder = self.root / "assets/scenes"
        folder.mkdir(parents=True, exist_ok=True)
        entries = {}
        for stem in stems:
            (folder / f"{stem}.png").write_bytes(b"fixture")
            entries[stem] = dict(local=f"{stem}.png", tos_url=self.url(stem))
        (folder / "cdn_urls.json").write_text(json.dumps(entries))

    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-B", ev.__file__, "--project-root", str(self.root),
                               "--ep", "EP01", *args], cwd=self.root.parent, text=True, capture_output=True)

    def test_distinct_missing_then_ready_read_only(self):
        self.register(self.night)
        before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        regular = self.run_cli()
        strict = self.run_cli("--strict", "--selection", str(self.selection))
        self.assertEqual(regular.returncode, 0, regular.stderr)
        self.assertEqual(strict.returncode, 1, strict.stderr)
        self.assertEqual(regular.stdout, strict.stdout)
        result = yaml.safe_load(strict.stdout)
        self.assertEqual(result["summary"]["total"], dict(references=3, distinct=2, ready=1, missing=1, blocked=0))
        self.assertEqual(result["summary"]["segments"]["missing"], 0)
        self.assertEqual(result["images"][0], dict(id=self.night + "-v-reverse", shots=2, segments=0, status="missing"))
        self.assertEqual({p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}, before)
        self.register(self.night, self.night + "-v-reverse")
        strict = self.run_cli("--strict")
        self.assertEqual(strict.returncode, 0, strict.stderr)
        self.assertEqual(yaml.safe_load(strict.stdout)["summary"]["total"]["ready"], 2)

    def test_pending_registry_not_counted_as_ready(self):
        self.register(self.night)
        (self.root / f"assets/scenes/{self.night}-v-reverse.png").touch()
        self.assertEqual(ev.audit(self.root, "EP01")["summary"]["total"]["blocked"], 1)

    def test_export_round_trip_and_refuse_existing_directory(self):
        self.register(self.night, self.night + "-v-reverse")
        path = self.source / "EP01_shots.yaml"
        body = path.read_text().replace("assets:", "assets:  # 保留行尾注释", 1)
        body = "# SOURCE FIDELITY PROOF\n" + body + "note: |-\n  原稿\n  ⚠️ 不能改\n"
        path.write_bytes(body.replace("\n", "\r\n").encode())
        other = self.source / "EP01_segments.yaml"
        other.write_text(yaml.safe_dump(yaml.safe_load(other.read_text()), default_flow_style=True,
                                        width=9999, allow_unicode=True))
        before = {f: f.read_bytes() for f in self.root.rglob("*") if f.is_file()}
        outdir = self.root / "docs/补角-v1"
        run = self.run_cli("--drafts", outdir.name)
        self.assertEqual(run.returncode, 0, run.stderr)
        report = yaml.safe_load(run.stdout)
        self.assertEqual(report["drafts"], ["docs/补角-v1/EP01_shots.draft.yaml", "docs/补角-v1/EP01_segments.draft.yaml"])
        self.assertEqual({p.name for p in outdir.iterdir()}, {Path(n).name for n in report["drafts"]})
        for field in ("shots", "segments"):
            draft = outdir / f"EP01_{field}.draft.yaml"
            text = draft.read_bytes().decode()
            items = yaml.safe_load(text)[field]
            self.assertEqual(ev.vr.check_view_refs(items, self.root), [])
            for row in items:
                self.assertEqual(row["assets"]["view_refs"], self.plan[field][row[field[:-1] + "_id"]])
                dest = self.night + ("-v-reverse" if field == "shots" else "")
                self.assertEqual(row["assets"]["scene_urls"][self.scene], self.url(dest))
                self.assertEqual(row["assets"]["first_frame"], "assets/keyframes/first.png")
            if field == "shots":
                self.assertTrue(text.startswith("# SOURCE FIDELITY PROOF\r\n"))
                self.assertIn("assets:  # 保留行尾注释\r\n", text)
                self.assertTrue(text.endswith("note: |-\r\n  原稿\r\n  ⚠️ 不能改\r\n"))
            else:
                self.assertIn("assets: {view_refs:", text)
        for f, old in before.items():
            self.assertEqual(f.read_bytes(), old)
        saved = {f: f.read_bytes() for f in outdir.iterdir()}
        self.assertEqual(self.run_cli("--drafts", outdir.name).returncode, 2)
        self.assertEqual({f: f.read_bytes() for f in outdir.iterdir()}, saved)

    def test_existing_angles_are_updated_without_losing_comments(self):
        self.register(self.night, self.night + "-v-reverse")
        self.shots[0]["assets"]["view_refs"] = {self.scene: "main"}
        self.write()
        path = self.source / "EP01_shots.yaml"
        path.write_text(path.read_text().replace("SCENE-001: main", "SCENE-001: main  # 选图备注"))
        result = self.run_cli("--drafts", "第二版")
        self.assertEqual(result.returncode, 0, result.stderr)
        text = (self.root / "docs/第二版/EP01_shots.draft.yaml").read_text()
        self.assertIn("SCENE-001: reverse  # 选图备注", text)
        self.assertEqual(text.count("view_refs:"), 2)

    def test_rejects_missing_blocked_and_bad_members_before_output(self):
        outdir = self.root / "docs/未就绪"
        self.register(self.night)
        self.assertEqual(self.run_cli("--drafts", outdir.name).returncode, 1)
        self.assertFalse(outdir.exists())
        (self.root / f"assets/scenes/{self.night}-v-reverse.png").touch()
        self.assertEqual(self.run_cli("--drafts", outdir.name).returncode, 1)
        self.assertFalse(outdir.exists())
        self.register(self.night, self.night + "-v-reverse")
        self.segs[0]["shot_ids"].reverse()
        self.write()
        self.assertEqual(self.run_cli("--drafts", outdir.name).returncode, 2)
        self.assertFalse(outdir.exists())

    def test_no_output_outside_new_docs_leaf(self):
        self.register(self.night, self.night + "-v-reverse")
        docs = self.root / "docs"
        generated = self.root / "assets/generated"
        generated.mkdir()
        (docs / "link").symlink_to(generated, target_is_directory=True)
        (docs / "empty").mkdir()
        for name in ("", ".", "..", "../assets/generated/test", "子/目录", str(generated / "new"), "link", "empty"):
            with self.subTest(name=name), self.assertRaises((ValueError, OSError)):
                ev._run(self.root, "EP01", drafts=name)
        docs.rename(self.root / "plans")
        docs.symlink_to(generated, target_is_directory=True)
        proc = self.run_cli("--selection", str(self.root / "plans" / self.selection.name), "--drafts", "错误目标")
        self.assertEqual(proc.returncode, 2)
        self.assertIn("符号链接", proc.stderr)
        self.assertEqual(list(generated.iterdir()), [])

    def test_second_write_failure_rolls_back_own_new_files(self):
        self.register(self.night, self.night + "-v-reverse")
        old = Path.open

        def fail(path, mode="r", *args, **kwargs):
            if mode == "xb" and path.name.endswith("_segments.draft.yaml"):
                raise OSError("模拟磁盘已满")
            return old(path, mode, *args, **kwargs)

        with patch.object(Path, "open", fail), self.assertRaisesRegex(OSError, "模拟磁盘已满"):
            ev._run(self.root, "EP01", drafts="写入异常")
        self.assertFalse((self.root / "docs/写入异常").exists())
        self.assertTrue(self.selection.is_file())

    def test_unavailable_keyframe_stops_both_drafts(self):
        self.register(self.night, self.night + "-v-reverse")
        self.segs[0]["assets"]["first_frame"] = "assets/keyframes/missing.png"
        self.write()
        proc = self.run_cli("--drafts", "无关键帧")
        self.assertEqual(proc.returncode, 2)
        self.assertIn("first_frame", proc.stderr)
        self.assertFalse((self.root / "docs/无关键帧").exists())

    def test_empty_bindings_cannot_be_reported_as_migrated(self):
        for name, rows in (("shots", self.shots), ("segments", self.segs)):
            for item in rows:
                item["assets"].pop("scene_urls")
                item["api"]["content_roles"] = [dict(file="first_frame", role="first_frame", label="图1")]
                self.plan[name][item[name[:-1] + "_id"]] = {}
        self.write()
        proc = self.run_cli("--drafts", "无绑定")
        self.assertEqual(proc.returncode, 2)
        self.assertIn("没有任何选图绑定", proc.stderr)
        self.assertFalse((self.root / "docs/无绑定").exists())

    def test_wrong_scene_state_and_malformed_roles(self):
        self.segs[0]["assets"]["scene_urls"][self.scene] = self.url(self.scene)
        self.write()
        with self.assertRaisesRegex(ValueError, "场景或状态"):
            ev.audit(self.root, "EP01")
        self.shots[0]["api"]["content_roles"][0]["label"] = "图3"
        self.write()
        with self.assertRaisesRegex(ValueError, "图1"):
            ev.audit(self.root, "EP01")

    def test_bad_design_or_angle(self):
        self.put(self.design, dict(assets={self.scene: self.designs[self.scene]}))
        with self.assertRaisesRegex(ValueError, "night"):
            ev.audit(self.root, "EP01")
        self.plan["shots"]["EP01-S01"][self.scene] = "front"
        self.write()
        with self.assertRaisesRegex(ValueError, "视角"):
            ev.audit(self.root, "EP01")

    def test_missing_or_reordered_members(self):
        for ids in (["EP01-S01"], ["EP01-S02", "EP01-S01"], ["EP01-S01"] * 2):
            self.segs[0]["shot_ids"] = ids
            self.write()
            with self.assertRaisesRegex(ValueError, "按原顺序"):
                ev.audit(self.root, "EP01")

    def test_preserve_existing_look_suffix(self):
        look = "CHAR-001-L01"
        self.designs[look] = dict(anchor="shirt", views=dict(front="a", left="b", right="c", back="d"))
        self.put(self.design, dict(assets=self.designs))
        shot = self.shots[0]
        shot["assets"]["look_urls"] = {look: "https://cdn.example/looks/Test/CHAR-001-L01-mesh.png"}
        shot["api"]["content_roles"].append(dict(file=look, role="reference_image", label="图3"))
        self.plan["shots"]["EP01-S01"][look] = "front"
        self.write()
        rows = ev.audit(self.root, "EP01")["images"]
        self.assertIn(dict(id=look + "-mesh", shots=1, segments=0, status="missing"), rows)

    def test_duplicate_and_missing_or_extra_ids(self):
        for path, key in ((self.plan, "shots"), (self.plan["shots"], "EP01-S02"),
                          (self.plan["segments"]["EP01-SEG01"], self.scene)):
            value = path.pop(key)
            for extra in (False, True):
                if extra:
                    path["other"] = value
                self.put(self.selection, self.plan)
                with self.assertRaisesRegex(ValueError, "不匹配"):
                    ev.audit(self.root, "EP01")
            path[key] = path.pop("other")
        self.shots.append(self.shots[0].copy())
        self.write()
        with self.assertRaisesRegex(ValueError, "重复"):
            ev.audit(self.root, "EP01")
        self.selection.write_text("shots: {}\nshots: {}\nsegments: {}\n")
        self.assertEqual(self.run_cli().returncode, 2)


if __name__ == "__main__":
    unittest.main()
