"""离线导演台回归。真实首集只读，错误数据仅存在于内存。"""
import json
from copy import deepcopy
from io import BytesIO
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import quote

from script import director_desk as desk


class DirectorDeskTests(unittest.TestCase):
    def setUp(self):
        self.docs = Path("/样剧/docs")
        self.angle = "SCENE-001-v-reverse"
        self.local = self.docs / "EP01_补角" / f"{self.angle}.png"
        self.checks = {self.angle: desk.rv.Check("missing")}
        self.data = dict(ep="EP01", ratio="9:16", images={
            self.angle: dict(state="未生成", src=None)
        }, meta=dict(segments={"missing": 19}))

    def preview(self, content, symlink=None):
        with patch.object(Path, "is_symlink", lambda p: p == symlink), \
             patch.object(Path, "exists", return_value=True), patch.object(Path, "is_dir", return_value=True), \
             patch.object(Path, "is_file", return_value=True), patch.object(Path, "stat") as stat, \
             patch.object(Path, "open", lambda p, _mode: BytesIO(content)):
            stat.return_value.st_size = len(content)
            desk.attach_previews(self.docs, self.data, self.checks)

    def test_preview_is_offline_and_never_a_production_registration(self):
        # 仅读取一张既有主图作为 PNG 解码测试数据，不在项目中创建替代图。
        raw = (desk.HERE.parent / "dramas/这间铺子只卖近路/assets/scenes/SCENE-001.png").read_bytes()
        self.preview(raw)
        row = self.data["images"][self.angle]
        self.assertTrue(row["local"])
        self.assertEqual(row["src"], "EP01_补角/SCENE-001-v-reverse.png")
        self.assertEqual(self.data["comparison"], "EP01_正反打对比.html")
        self.assertEqual(row["state"], "未生成")
        self.assertEqual(self.data["meta"]["segments"]["missing"], 19)
        self.assertTrue(any("交付尺寸" in issue for issue in row["issues"]))
        self.assertEqual(self.checks[self.angle].state, "missing")
        self.checks["SCENE-001"] = desk.rv.Check("ready", digest=row["digest"])
        with self.assertRaisesRegex(ValueError, "文件完全相同"):
            self.preview(raw)
        with self.assertRaisesRegex(ValueError, "无法读取补角 PNG"):
            self.preview(raw[:64])

    def test_no_review_overlay_masks_production_assets_or_errors(self):
        for state in ("ready", "error", "pending"):
            with self.subTest(state=state):
                self.checks[self.angle].state = state
                self.preview(b"not PNG")
                self.assertNotIn("local", self.data["images"][self.angle])

    def test_sheets_are_read_only_do_not_reset_notes_or_promote_an_angle(self):
        root = desk.HERE.parent / "dramas/这间铺子只卖近路"
        pack = root / "docs/EP01_拼版/manifest.json"
        if not pack.is_file():
            self.skipTest("首集本地拼版包未安装")
        data = desk.build(root, "EP01")
        with patch.object(desk, "attach_sheets"):
            old = desk.build(root, "EP01")
        self.assertEqual(data["notesVersion"], old["notesVersion"])
        self.assertNotEqual(data["version"], old["version"])
        for key in ("meta", "images", "groups", "items"):
            self.assertEqual(data[key], old[key])
        raw = json.loads(pack.read_text(encoding="utf-8"))
        self.assertEqual(len(data["sheets"]), len(raw["sheets"]))
        for change, error in ((dict(src="../other.jpg"), "路径非法"),
                              (dict(sha256="incorrect"), "文件校验失败"),
                              (dict(sources=["PROP-003", "PROP-003-v-detail"]), "来源与视角不符"),
                              (dict(size=[1, 1]), "尺寸或格式异常")):
            tampered = dict(raw, sheets=[dict(raw["sheets"][0], **change)])
            with self.subTest(change=change), patch.object(desk, "_manifest", return_value=tampered), \
                 self.assertRaisesRegex(ValueError, error):
                checks = {k: desk.rv.Check("ready", digest=raw["sheets"][0]["source_sha256"].get(k))
                          for k in old["images"]}
                desk.attach_sheets(root / "docs", old, checks)

    def test_comparison_accepts_unequal_rounds_but_only_verified_local_media(self):
        folder = "EP01_拼版"
        group = dict(id="SEG02", refs=["a", "b"])
        images = dict(a=dict(asset="A"), b=dict(asset="B"))
        refs = {"image.png": "A", "single.png": "B", "sheet.jpg": "B"}
        a = dict(id="A", title="单张", refs=["image.png", "single.png"], clips=[])
        clip = dict(round=2, src=f"{folder}/SEG02/B2.mp4", note="2 秒处核对", token="secret",
                    sha256=desk.hashlib.sha256(b"mock").hexdigest())
        b = dict(id="B", title="拼版", refs=["image.png", "sheet.jpg"], clips=[clip])
        original = f"{folder}/SEG02/original.mp4"
        raw = dict(segment="SEG02", rounds=3, variants=[a, b], original=original, secret="hidden")

        def compare(obj):
            return desk._comparison(self.docs, folder, group, refs, images, obj)

        with patch.object(Path, "resolve", lambda p: p), patch.object(Path, "is_file", return_value=True), \
                patch.object(Path, "open", lambda p, mode: BytesIO(b"mock")), patch.object(Path, "stat") as stat:
            stat.return_value.st_size = 8192
            result = compare(raw)
            self.assertNotIn("secret", json.dumps(result))
            self.assertEqual(result["variants"][1]["clips"][0]["round"], 2)
            self.assertEqual(result["original"], original)
            duplicate = dict(clip, src=f"{folder}/SEG02/X.mp4")
            invalid = [dict(segment="SEG01"), dict(preferred=["A", "X"]), dict(original=clip["src"]),
                       dict(rounds=1), dict(variants=[a, a]), dict(summary="https://x.invalid"),
                       dict(variants=[dict(b, clips=[dict(clip, sha256="0" * 64)])]),
                       dict(variants=[dict(b, clips=[dict(clip, sha256=None)])]),
                       dict(variants=[dict(b, refs=["sheet.jpg", "image.png"])]),
                       dict(variants=[dict(b, clips=[clip, duplicate])]),
                       dict(variants=[dict(b, clips=[clip, dict(duplicate, round=3)])])]
            invalid.extend(dict(original=src) for src in ("file:///tmp/a.mp4", "../SEG02/a.mp4",
                          f"{folder}/SEG02/../X.mp4", f"{folder}/SEG02/a.mp4?token",
                          f"{folder}/SEG01/B2.mp4"))
            for change in invalid:
                with self.subTest(change=change), self.assertRaises(ValueError):
                    compare(dict(raw, **change))
            with patch.object(Path, "exists", return_value=False):
                result = compare(raw)
                self.assertIsNone(result["original"])
                self.assertIsNone(result["variants"][1]["clips"][0]["src"])
                self.assertEqual(result["variants"][1]["clips"][0]["note"], "2 秒处核对")
            stat.return_value.st_size = 0
            with self.assertRaisesRegex(ValueError, "视频缺失"):
                compare(raw)

    def test_trial_rejects_planned_image_drift_and_swaps(self):
        group = dict(id="SEG02", refs=["asset"], seconds=7)
        data = dict(ep="EP01", images={"asset": {"asset": "asset"}})
        hashes = {"single.png": "x", "sheet.jpg": "y"}
        owner = {src: "asset" for src in hashes}
        variant = dict(id="A", title="单图", refs=["single.png"], clips=[])
        raw = dict(segment="SEG02", rounds=1, variants=[variant])
        plan = dict(episode="EP01", segment="SEG02", duration=7, variants=[dict(variant, hashes=["x"])])
        args = self.docs, "EP01_拼版", group, data, owner, hashes
        with patch.object(desk, "_manifest", side_effect=[raw, plan]):
            self.assertEqual(desk._trial_data(*args)["segment"], "SEG02")
        for change in (dict(duration=8), dict(episode="EP02"), dict(variants=[dict(variant, hashes=["z"])]),
                       dict(variants=[dict(variant, refs=["sheet.jpg"], hashes=["y"])])):
            with self.subTest(change=change), patch.object(desk, "_manifest", side_effect=[raw, dict(plan, **change)]), \
                 self.assertRaisesRegex(ValueError, "试片"):
                desk._trial_data(*args)

    def test_blocking_does_not_change_baseline_and_keeps_only_requested_fields(self):
        variants = [dict(id=k, title=k, refs=[f"{k}{i}" for i in range(6)], clips=[])
                    for k in "ABCDE"]
        variants[2]["clips"] = [dict(round=i, src=f"C{i}.mp4", note="参考") for i in (1, 2)]
        trial = dict(variants=variants, preferred=["A", "C"], rounds=2)
        data = dict(ep="EP01", groups=[dict(id="SEG02", refs=list("abcdef"))],
                    trials={"SEG02": trial}, images={"e": dict(type="scenes")}, notesVersion="sticky")
        raw = dict(segment="SEG02", board="EP01_构图/SEG02/coverage.jpg", summary="对照",
                   frames=[dict(shot=s, note="机位", people=["a"], props=["b"], scene="e",
                                src=f"EP01_构图/SEG02/{s}.png", token="secret") for s in ("S04", "S05", "S06")],
                   clips=[], token="secret")
        before = deepcopy(data)
        with patch.object(desk, "load_blocking", return_value=None):
            desk.attach_blocking(self.docs.parent, data)
        self.assertEqual(data, before)
        with patch.object(desk, "load_blocking", return_value=raw) as load:
            desk.attach_blocking(self.docs.parent, data)
            load.assert_called_once_with(self.docs.parent, "EP01", "SEG02")
        self.assertEqual(trial, before["trials"]["SEG02"])
        self.assertEqual(len(data["blocking"]["SEG02"]["frames"]), 3)
        raw["clips"].append(dict(round=1, src="EP01_构图/SEG02/F1.mp4", note="核验", token="secret"))
        with patch.object(desk, "load_blocking", return_value=raw):
            desk.attach_blocking(self.docs.parent, data)
            with self.assertRaisesRegex(ValueError, "F 已存在"):
                desk.attach_blocking(self.docs.parent, data)
        self.assertEqual(trial["preferred"], ["C", "F"])
        self.assertEqual(variants[:5], before["trials"]["SEG02"]["variants"])
        self.assertEqual(variants[5]["refs"], ["C0", "C1", "C2", "C3", raw["board"], "C5"])
        self.assertEqual(variants[5]["clips"][0]["note"], "核验")
        self.assertEqual(data["notesVersion"], "sticky")
        self.assertNotIn("secret", desk.render(data))

    def test_portrait_boards_are_independent_of_shots_legacy_sheets_trials_and_notes(self):
        root = desk.HERE.parent / "dramas/这间铺子只卖近路"
        with patch.object(desk, "load_boards", return_value=[]), \
             patch.object(desk.board_strategy, "load_strategy", return_value=[]):
            old = desk.build(root, "EP01")
        self.assertNotIn("boards", old)
        rows = []
        for asset, image in old["images"].items():
            if image["type"] != "looks" or image["asset"] != asset:
                continue
            views = ["face", "front", "left" if not rows else "right", "back"]
            rows.append(dict(asset=asset, kind="portrait4", views=views, sha256="a"*64, size=[2048, 960],
                             src=f"EP01_角色设定板/{asset}-sheet-portrait4.jpg", internal_token="hidden",
                             sources=[dict(view=v, src=f"{asset}-{v}.png", private_url="hidden") for v in views]))
        with patch.object(desk, "load_boards", return_value=rows) as load, \
             patch.object(desk.board_strategy, "load_strategy", return_value=[]), \
             patch.object(desk, "trial_clips", return_value=[]):
            data = desk.build(root, "EP01")
            load.assert_called_once_with(root, "EP01")
        self.assertNotEqual(data.pop("version"), old.pop("version"))
        boards = data.pop("boards")
        self.assertEqual(len(boards), 6)
        self.assertNotIn("hidden", json.dumps(boards))
        for board, row in zip(boards, rows):
            self.assertEqual(board["asset"], row["asset"])
            self.assertEqual([src["view"] for src in board["sources"]], row["views"])
            self.assertTrue(all(set(src) == {"src", "view"} for src in board["sources"]))
        for sid, block in data.get("blocking", {}).items():
            refs = block.pop("boardRefs")
            c = next(v for v in data["trials"][sid]["variants"] if v["id"] == "C")
            self.assertEqual(refs[4:], [block["board"], c["refs"][5]])
        self.assertEqual(data, old)
        with patch.object(desk, "load_boards", return_value=[dict(rows[0], asset="SCENE-001")]), \
                self.assertRaisesRegex(ValueError, "未绑定本集形象"):
            desk.attach_boards(root, data)

    def test_board_trial_keeps_legacy_refs_and_only_adds_g_for_actual_clips(self):
        keys = list("abcdef")
        group = dict(id="SEG02", refs=keys)
        images = {k: dict(asset=k, type="scenes" if k=="e" else "looks") for k in keys}
        baseline = dict(id="C", refs=list("123456"), clips=[])
        boards = [dict(asset=k, src=f"{k}.jpg") for k in keys[:4]]
        for has_f, has_g in ((False, False), (False, True), (True, False), (True, True)):
            with self.subTest(has_f=has_f, has_g=has_g):
                trial = dict(variants=[deepcopy(baseline)], rounds=2, preferred=["A", "C"])
                data = dict(ep="EP01", groups=[group], images=images, trials={"SEG02": trial})
                f = [dict(round=1, src="F1.mp4", note="F")] if has_f else []
                g = [dict(round=1, src="G1.mp4", note="G", extra="secret")] if has_g else []
                block = dict(frames=[], board="coverage.jpg", summary="核对", clips=f)
                with patch.object(desk, "load_blocking", return_value=block), \
                     patch.object(desk, "trial_clips", return_value=g) as load:
                    desk.attach_blocking(self.docs.parent, data, boards)
                    load.assert_called_once_with(self.docs.parent, "EP01", "SEG02", boards)
                self.assertEqual(trial["variants"][0], baseline)
                paths = [b["src"] for b in boards] + ["coverage.jpg", "6"]
                self.assertEqual(data["blocking"]["SEG02"]["boardRefs"], paths)
                self.assertEqual([v["id"] for v in trial["variants"]],
                                 ["C"] + (["F"] if has_f else []) + (["G"] if has_g else []))
                if has_f:
                    self.assertEqual(trial["variants"][1]["refs"], list("1234")+paths[4:])
                if has_g:
                    self.assertEqual(trial["variants"][-1]["refs"], paths)
                    self.assertEqual(trial["preferred"], ["F" if has_f else "C", "G"])
                else:
                    self.assertEqual(trial["preferred"], ["C", "F"] if has_f else ["A", "C"])
                self.assertNotIn("secret", json.dumps(data))

    def test_board_strategy_exposes_only_review_fields(self):
        key = "CHAR-001-L01"
        data = dict(ep="EP01", images={key: dict(asset=key, type="looks")})
        sample = dict(src="direct.png", size=[1886, 834], sha256="a"*64, status="只做小样", prompt="secret")
        row = dict(asset=key, tier="lead", reason="多次正反打", method="独立拼版", supplements=["back"],
                   needs={"back": ["S31"]}, anchor=sample, text=dict(sample, src="cast.png"), token="secret")
        with patch.object(desk.board_strategy, "load_strategy", return_value=[]):
            self.assertEqual(desk.attach_strategy(self.docs.parent, data), [])
            self.assertNotIn("strategy", data)
        with patch.object(desk.board_strategy, "load_strategy", return_value=[row]) as load:
            self.assertEqual(desk.attach_strategy(self.docs.parent, data), [row])
            load.assert_called_once_with(self.docs.parent, "EP01")
        self.assertNotIn("secret", json.dumps(data))
        self.assertEqual(data["strategy"][key]["anchor"]["status"], sample["status"])
        self.assertEqual(data["strategy"][key]["text"]["src"], "cast.png")
        self.assertEqual(data["strategy"][key]["needs"]["back"], ["S31"])
        self.assertNotIn("boards", data)
        for rows in ([row, row], [dict(row, asset="unknown")]):
            with patch.object(desk.board_strategy, "load_strategy", return_value=rows), self.assertRaises(ValueError):
                desk.attach_strategy(self.docs.parent, data)

    def test_strategy_without_portrait_boards_has_no_h_references(self):
        root = desk.HERE.parent / "dramas/这间铺子只卖近路"
        strategy = [dict(asset="CHAR-001-L01", tier="lead", method="单次有锚", supplements=[], reason="特写")]
        with patch.object(desk, "load_boards", return_value=[]), \
             patch.object(desk.board_strategy, "load_strategy", return_value=strategy), \
             patch.object(desk.board_strategy, "trial_clips") as get_clips:
            data = desk.build(root, "EP01")
        get_clips.assert_not_called()
        self.assertEqual(data["strategy"]["CHAR-001-L01"]["tier"], "lead")
        self.assertNotIn("boards", data)
        for row in data.get("blocking", {}).values():
            self.assertNotIn("anchorRefs", row)

    def test_h_requires_both_anchored_samples_and_changes_only_slots_one_and_four(self):
        group = dict(id="SEG02", refs=list("abcdef"))
        images = {k: dict(asset=k, type="scenes" if k == "e" else "looks") for k in group["refs"]}
        images["a"]["asset"] = "CHAR-001-L01"
        images["d"]["asset"] = "CHAR-002-L01"
        boards = [dict(asset=images[k]["asset"], src=f"{k}.jpg") for k in "abcd"]
        expected_g = ["a.jpg", "b.jpg", "c.jpg", "d.jpg", "coverage.jpg", "6"]
        c = dict(id="C", refs=list("123456"), clips=[])
        block = dict(frames=[], board=expected_g[4], summary="核对", clips=[])
        for anchors, has_g, has_h in (("", False, False), ("a", True, False), ("d", False, True),
                                      ("ad", True, False), ("ad", True, True), ("ad", False, True)):
            with self.subTest(anchors=anchors, has_g=has_g, has_h=has_h):
                trial = dict(variants=[deepcopy(c)], rounds=2, preferred=["A", "C"])
                data = dict(ep="EP01", groups=[group], images=images, trials={"SEG02": trial})
                strategy = [dict(asset=b["asset"], text=dict(src="no.png")) for b in boards]
                for k, row in zip("abcd", strategy):
                    if k in anchors:
                        row["anchor"] = dict(src=f"{k}-direct.png")
                videos = [dict(round=n, src=f"H{n}.mp4", note=f"H{n}", prompt="secret") for n in (1, 2)]
                legacy = [dict(round=1, src="G1.mp4", note="G")] if has_g else []
                with patch.object(desk, "load_blocking", return_value=block), \
                     patch.object(desk, "trial_clips", return_value=legacy), \
                     patch.object(desk.board_strategy, "trial_clips", return_value=videos if has_h else []) as load:
                    desk.attach_blocking(self.docs.parent, data, boards, strategy)
                result = data["blocking"]["SEG02"]
                self.assertEqual(result["boardRefs"], expected_g)
                self.assertEqual(trial["variants"][0], c)
                if has_g:
                    self.assertEqual(trial["variants"][1]["refs"], expected_g)
                if anchors != "ad":
                    self.assertNotIn("anchorRefs", result)
                    load.assert_not_called()
                else:
                    load.assert_called_once_with(self.docs.parent, "EP01", "SEG02", boards, strategy)
                    self.assertEqual(result["anchorRefs"],
                                     ["a-direct.png", "b.jpg", "c.jpg", "d-direct.png", "coverage.jpg", "6"])
                h = [v for v in trial["variants"] if v["id"] == "H"]
                self.assertEqual(bool(h), anchors == "ad" and has_h)
                if h:
                    self.assertEqual(trial["preferred"], ["G" if has_g else "C", "H"])
                    self.assertEqual(h[0]["refs"], result["anchorRefs"])
                    self.assertEqual(len(h[0]["clips"]), 2)
                    self.assertNotIn("secret", json.dumps(data))

        for ep, sid, refs in (("EP02", "SEG02", "abcdef"), ("EP01", "SEG03", "abcdef"),
                              ("EP01", "SEG02", "dbcaef"), ("EP01", "SEG02", "bbcaef")):
            data = dict(ep=ep, groups=[dict(id=sid, refs=list(refs))], images=images,
                        trials={sid: dict(variants=[deepcopy(c)], rounds=2)})
            with self.subTest(ep=ep, sid=sid, refs=refs), patch.object(desk, "load_blocking", return_value=block), \
                 patch.object(desk, "trial_clips", return_value=[]), \
                 patch.object(desk.board_strategy, "trial_clips") as load:
                desk.attach_blocking(self.docs.parent, data, boards, strategy)
                self.assertNotIn("anchorRefs", data["blocking"][sid])
                load.assert_not_called()

    def test_closeups_are_separate_pairs_without_trial_metadata(self):
        items = [dict(id="S10", sec=4, seg="SEG03", refs=list("abcd")),
                 dict(id="S36", sec=5, seg="SEG10", refs=list("abcef"))]
        data = dict(ep="EP01", items=items, trials={"SEG02": dict(preferred=["G", "H"])},
                    groups=[dict(id="SEG02")], notesVersion="sticky")
        original = deepcopy(data)
        boards, strategy = [dict(src="board.jpg")], [dict(anchor=dict(src="direct.png"))]
        pairs = {}
        for s in items:
            groups = []
            for name in ("H", "G"):
                clip = dict(src=f'{s["id"]}/{name}1.mp4', round=1, note="近景测试", task_id="secret")
                groups.append(dict(id=name, title="测试", refs=[name, *s["refs"][1:]],
                                   clips=[clip], prompt="secret"))
            pairs[s["id"]] = dict(duration=s["sec"], variants=groups, secret=True)
        with patch.object(desk.board_strategy, "load_closeups", return_value=pairs) as load:
            desk.attach_closeups(self.docs.parent, data, boards, strategy)
            load.assert_called_once_with(self.docs.parent, "EP01", boards, strategy)
        public = data.pop("closeups")
        self.assertEqual(data, original)
        self.assertNotIn("secret", json.dumps(public))
        self.assertEqual(list(public), ["S10", "S36"])
        for s in items:
            trial = public[s["id"]]
            self.assertEqual(trial["duration"], s["sec"])
            self.assertEqual([v["id"] for v in trial["variants"]], ["G", "H"])
            self.assertEqual(trial["variants"][0]["clips"][0]["note"], "近景测试")
            self.assertEqual(trial["variants"][1]["refs"], ["H", *s["refs"][1:]])
        with patch.object(desk.board_strategy, "load_closeups", return_value=pairs):
            for key, value in (("sec", 5), ("refs", ["a"])):
                changed = deepcopy(data)
                changed["items"][0][key] = value
                with self.subTest(key=key), self.assertRaisesRegex(ValueError, "与镜表不符"):
                    desk.attach_closeups(self.docs.parent, changed, boards, strategy)
            pairs["S10"]["variants"][0]["clips"][0]["note"] = "https://private.invalid"
            with self.assertRaisesRegex(ValueError, "本地纯文本"):
                desk.attach_closeups(self.docs.parent, data, boards, strategy)
            pairs["S10"]["variants"][0]["clips"] = []
            desk.attach_closeups(self.docs.parent, data, boards, strategy)
            self.assertEqual(list(data.pop("closeups")), ["S36"])
            pairs["S36"]["variants"].pop()
            desk.attach_closeups(self.docs.parent, data, boards, strategy)
            self.assertEqual(data, original)
            pairs.clear()
            desk.attach_closeups(self.docs.parent, data, boards, strategy)
            self.assertEqual(data, original)

    def test_hybrid_is_optional_per_shot_and_only_replaces_picture_one(self):
        actor = "CHAR-001-L01"
        anchor = dict(src="H.png", size=[1886, 834])
        original = dict(ep="EP01", strategy={actor: dict(anchor=anchor)}, notesVersion="unchanged",
                        items=[dict(id=s, sec=4, refs=[actor, "鲁七", "小铺"]) for s in ("S10", "S36")])

        def trial(sid, keys):
            rows = []
            for k in keys:
                clip = dict(src=f"{sid}/{k}1.mp4", round=1, note="近景", task_id="secret")
                rows.append(dict(id=k, title=k, refs=[k+".png", "b.jpg", "c.png"],
                                 clips=[clip], prompt="secret"))
            return dict(duration=4, variants=rows)

        trials = {"S10": trial("S10", "IHG"), "S36": trial("S36", "GH")}

        def project():
            data = deepcopy(original)
            with patch.object(desk.board_strategy, "load_closeups", return_value=trials):
                desk.attach_closeups(self.docs.parent, data, [True], [True])
            return data

        data = project()
        self.assertEqual(data["notesVersion"], original["notesVersion"])
        self.assertNotIn("secret", json.dumps(data))
        self.assertEqual(data["strategy"][actor]["hybrid"], dict(src="I.png", size=anchor["size"]))
        self.assertEqual(data["strategy"][actor]["anchor"], anchor)
        for sid, keys in (("S10", "GHI"), ("S36", "GH")):
            self.assertEqual([v["id"] for v in data["closeups"][sid]["variants"]], list(keys))
        trials["S36"] = trial("S36", "GHI")
        self.assertEqual(project()["closeups"]["S36"]["variants"][2]["clips"][0]["src"], "S36/I1.mp4")
        for i, replacement, message in ((0, "H.png", "图 1"), (1, "wrong.jpg", "图 1"),
                                       (0, "other.png", "与其他镜头不一致")):
            trials["S36"] = trial("S36", "GHI")
            trials["S36"]["variants"][2]["refs"][i] = replacement
            with self.subTest(replacement=replacement), self.assertRaisesRegex(ValueError, message):
                project()
        trials["S36"] = trial("S36", "GHII")
        with self.assertRaisesRegex(ValueError, "组别重复"):
            project()

    def test_atomic_snapshot_preserves_prior_version_on_error(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "page.html"
            desk.write_page(path, "original")
            with patch.object(Path, "replace", side_effect=OSError), self.assertRaises(OSError):
                desk.write_page(path, "new")
            self.assertEqual(path.read_text(), "original")
            self.assertEqual(list(path.parent.iterdir()), [path])
            alias = path.with_name("alias.html")
            alias.symlink_to(path)
            with self.assertRaisesRegex(ValueError, "拒绝写入"):
                desk.write_page(alias, "new")

    def test_review_rejects_links_bad_png_and_paths(self):
        for p in (self.local, self.local.parent, self.docs, self.docs / "EP01_正反打对比.html"):
            with self.subTest(p=p), self.assertRaisesRegex(ValueError, "符号链接"):
                self.preview(b"", p)
        with self.assertRaisesRegex(ValueError, "无法读取补角 PNG"):
            self.preview(b"not PNG")
        self.data["images"] = {"../SCENE-001-v-left": {}}
        with self.assertRaisesRegex(ValueError, "非法补角名"):
            self.preview(b"")
        self.data["ep"] = "../EP01"
        with self.assertRaisesRegex(ValueError, "集号非法"):
            self.preview(b"")

    def test_ep01_timeline_staging_and_safe_payload(self):
        root = desk.HERE.parent / "dramas/这间铺子只卖近路"
        data = desk.build(root, "EP01")
        self.assertEqual((len(data["items"]), len(data["groups"]), data["duration"]), (36, 12, 120))
        self.assertEqual(sum(len(s["marks"]) for s in data["items"]), 63)
        elapsed = 0
        for i, shot in enumerate(data["items"], 1):
            self.assertEqual((shot["id"], shot["start"]), (f"S{i:02}", elapsed))
            self.assertEqual(set(shot["people"].values()), set(shot["marks"]))
            self.assertTrue(set(shot["refs"]) <= data["images"].keys())
            elapsed += shot["sec"]
        self.assertEqual(elapsed, data["duration"])
        self.assertEqual(sum(g["seconds"] for g in data["groups"]), elapsed)
        self.assertIn("SCENE-001-v-reverse", data["items"][5]["refs"])
        self.assertEqual(data["items"][0]["lines"][0]["line"], "哎，那张我送的！")
        cut = data.pop("cut")
        self.assertEqual(cut, desk.registered_cut(root, "EP01"))
        public = json.dumps(data, ensure_ascii=False)
        self.assertNotRegex(public, r'(?i)https?://|voice_prompt|"voice":|image_urls|tos_url|X-Tos-Signature')
        self.assertNotIn(str(root), public)

    def test_each_view_follows_official_role_order_not_first_occurrence(self):
        root = desk.HERE.parent / "dramas/这间铺子只卖近路"
        data = desk.build(root, "EP01")
        for field, items in (("shots", "items"), ("segments", "groups")):
            rows = desk.pv.read_yaml(root / "剧本/EP01" / f"EP01_{field}.yaml")[field]
            for row, rendered in zip(rows, data[items]):
                ordered = [r["file"] for r in row["api"]["content_roles"]
                           if r["file"] not in ("first_frame", "last_frame")]
                self.assertEqual([data["images"][v]["asset"] for v in rendered["refs"]], ordered, rendered["id"])

    def test_segment_rejects_missing_shot_duration_and_changed_direction(self):
        row = dict(duration_sec=3, visual="托起空篮", speakers=[{"dialogue": "我送。"}],
                   camera="固定", shot_type="近景")
        shot = dict(shot_id="EP01-S01", duration_sec=3, api=dict(shots=[row]))
        seg = dict(segment_id="EP01-SEG01", duration_sec=3, shot_ids=["EP01-S01"], api=dict(shots=[row]))
        self.assertEqual(desk.compare_segments([shot], [seg]), {"EP01-S01": "EP01-SEG01"})
        for changes in (dict(duration_sec=4), dict(visual="放下空篮"), dict(speakers=[]),
                        dict(camera="前推"), dict(shot_type="全景")):
            altered = dict(seg, api=dict(shots=[dict(row, **changes)]))
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                desk.compare_segments([shot], [altered])
        for invalid in ([], [dict(seg, api=dict(shots=[]))], [dict(seg, duration_sec=2)]):
            with self.assertRaises(ValueError):
                desk.compare_segments([shot], invalid)

    def test_staging_rejects_missing_performer_and_impossible_position(self):
        root = desk.HERE.parent / "dramas/这间铺子只卖近路"
        read = desk.pv.read_yaml

        def override(path):
            doc = read(path)
            if path.name == "EP01_走位.yaml":
                doc["shots"]["S01"]["marks"] = marks
            return doc

        with patch.object(desk.pv, "read_yaml", side_effect=override):
            for marks, error in (({"鲁七": [23, 30]}, "走位人物"),
                                 ({"鲁七": [101, 30], "田酥": [42, 35]}, "坐标越界")):
                with self.subTest(marks=marks), self.assertRaisesRegex(ValueError, error):
                    desk.build(root, "EP01")

    def test_cut_must_belong_to_project_without_credentials(self):
        root = Path("/样剧")
        name = "EP01/EP01_成片.mp4"
        good = desk.storage_url("generated/样剧/" + name)
        with patch.object(Path, "is_file", return_value=True), patch.object(Path, "is_symlink", return_value=False), \
                patch.object(Path, "read_text") as read:
            for url in (good, quote(good, safe=":/"), good.replace("样剧", "别剧"), good + "?signature=invalid",
                        good + "#fragment", good.replace("https://", "https://user@"), "https://else.invalid/v.mp4"):
                read.return_value = json.dumps({name: {"tos_url": url}})
                expected = url if url in (good, quote(good, safe=":/")) else None
                self.assertEqual(desk.registered_cut(root, "EP01"), expected)

    def test_payload_cannot_break_out_of_json_script(self):
        sample = {"title": "</script><img src=x> & 中文"}
        page = desk.render(sample)
        content = re.search(r'<script [^>]*id="payload"[^>]*>(.*?)</script>', page, re.S)
        self.assertIsNotNone(content)
        self.assertEqual(json.loads(content[1]), sample)
        self.assertNotIn("<img src=x>", page)
        for ident in ("pilot", "gaps", "play", "seek", "rail", "movie", "floor", "refs", "note", "export",
                      "sheets", "trials", "modePack", "blocking", "boards", "closeups"):
            self.assertEqual(page.count(f'id="{ident}"'), 1, ident)


if __name__ == "__main__":
    unittest.main()
