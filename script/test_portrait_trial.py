"""G/H 组仅使用临时样剧和离线桩；禁止真实报价、建单、查询或下载。"""
from argparse import Namespace
from contextlib import ExitStack, redirect_stderr, redirect_stdout
from copy import deepcopy
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "mcps/minimax/scripts"))
import minimax_video as cli
import sheet_trials as trial
import character_boards


class PortraitTrial(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.root = Path(stack.enter_context(tempfile.TemporaryDirectory())).resolve() / "样剧"
        self.args = self.root, "EP01", "SEG02"
        self.docs = self.root / "docs"
        self.g = self.docs / "EP01_角色设定板/SEG02"
        self.f = self.docs / "EP01_构图/SEG02"
        self.g.parent.mkdir(parents=True)
        self.f.mkdir(parents=True)
        (self.root / "制片规范.md").touch()
        lock = self.docs / "EP01_拼版/manifest.json"
        lock.parent.mkdir()
        lock.touch()
        keys = ["CHAR-001-L01", "CHAR-003-L01", "CHAR-GRP-01-L01", "CHAR-002-L01", "SCENE-001", "PROP-003"]
        refs = [f"F-{k}.jpg" for k in keys]
        for ref in refs:
            (self.docs / ref).write_bytes(ref.encode())
        base = dict(id="F", title="构图", refs=refs, hashes=[trial.digest(ref.encode()) for ref in refs])
        self.plan = dict(episode="EP01", segment="SEG02", variants=[base], keys=keys, duration=7,
                         ratio="9:16", model="MiniMax-H3", resolution="768P", generate_audio=True,
                         prompt="剧情不变。" + trial.BLOCKING_RULE + "声音不变。")
        self.boards = []
        for k in reversed(keys[:4]):  # 清单顺序不得改变参考位次。
            sha = trial.digest(k.encode())
            src = f"EP01_角色设定板/{k}-sheet-portrait4-{sha[:12]}.jpg"
            (self.docs / src).write_bytes(k.encode())
            side = "left" if k == keys[0] else "right"
            self.boards.append(dict(asset=k, kind="portrait4", src=src, sha256=sha,
                                    views=["face", "front", side, "back"]))
        self.load = stack.enter_context(patch.object(character_boards, "load_boards", return_value=self.boards))
        self.blocking = stack.enter_context(patch.object(trial, "prepare_blocking", return_value=self.plan))
        for obj, name in [(cli, "http_request"), (cli, "create_task"), (cli, "get_task"),
                          (cli, "cmd_download"), (cli.requests.Session, "request")]:
            stack.enter_context(patch.object(obj, name, side_effect=AssertionError(f"离线测试禁止 {name}")))
        stack.enter_context(patch.object(cli, "api_key", return_value="offline"))
        stack.enter_context(patch.object(cli, "default_model", return_value=cli.DEFAULT_MODEL))
        stack.enter_context(patch.object(cli.engine_registry, "default_engine", return_value="minimax"))
        stack.enter_context(patch.object(cli, "BASE_URL", "https://metaso.cn/api/minimax"))
        self.price = stack.enter_context(patch.object(cli, "sheet_trial_quote", return_value=(80, 40)))

    def run_cli(self, sample, *, submit=False, collect=False, quote=False):
        args = Namespace(project_root=self.root, episode="EP01", segment="SEG02",
                         sample=sample, submit=submit, collect=collect, quote=quote)
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cli.cmd_sheet_trial(args)
        return code, out.getvalue(), err.getvalue()

    def test_same_f_body_except_positions_one_to_four(self):
        original = deepcopy(self.plan)
        result = trial.prepare_portraits(*self.args)
        self.load.assert_called_once_with(self.root, "EP01")
        self.blocking.assert_called_once_with(*self.args)
        self.assertEqual(original, self.plan)
        self.assertEqual(result, trial.with_portraits(original, self.boards))
        self.assertEqual(dict(result, variants=[]), dict(original, variants=[]))
        variant, = result["variants"]
        self.assertEqual(variant["id"], "G")
        self.assertEqual(variant["refs"][:4], [r["src"] for r in reversed(self.boards)])
        before = trial.body_for(self.root, original, "F")["content"]
        after = trial.body_for(self.root, result, "G")["content"]
        self.assertEqual(len(after), 7)
        self.assertEqual([i for i, (x, y) in enumerate(zip(before, after)) if x != y], [1, 2, 3, 4])
        (self.docs / self.boards[0]["src"]).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "变动"):
            trial.body_for(self.root, result, "G")

    def test_absent_incomplete_duplicate_and_renamed_board_are_rejected(self):
        self.load.return_value = []
        with self.assertRaisesRegex(ValueError, "无角色设定板"):
            trial.prepare_portraits(*self.args)
        self.blocking.assert_not_called()
        first, *rest = self.boards
        for rows in (rest, self.boards + [first], [dict(first, views=["face", "front", "back"])] + rest,
                     [dict(first, kind="standard")] + rest, [dict(first, src="../bad.jpg")] + rest):
            with self.assertRaises(ValueError):
                trial.with_portraits(self.plan, rows)

    def test_wrong_baseline_or_frozen_f_drift_is_rejected(self):
        for bad in [dict(self.plan, prompt="另一个提示词"),
                    dict(self.plan, keys=list(reversed(self.plan["keys"]))),
                    dict(self.plan, variants=[dict(self.plan["variants"][0], id="C")])]:
            with self.assertRaises(ValueError):
                trial.with_portraits(bad, self.boards)
        (self.f / "plan.json").write_text(json.dumps(dict(self.plan, duration=8)))
        with self.assertRaisesRegex(ValueError, "F 组基线已变更"):
            trial.prepare_portraits(*self.args)

    def test_dry_run_and_collection_are_isolated(self):
        for sample in ("G1", "G2"):
            code, out, err = self.run_cli(sample)
            self.assertEqual(code, 0, err)
            info = json.loads(out)
            self.assertEqual((info["sample"], info["dry_run"], info["pictures"]), (sample, True, 6))
        for sample in ("G3", "G0", "G11", "H3", "H0", "H11", "I1"):
            self.assertIn("轮次错误", self.run_cli(sample)[2])
        self.assertFalse(self.g.exists())
        self.price.assert_not_called()
        with patch.object(cli.dedup, "find_local_by_identity", return_value=[]) as lookup:
            self.assertIn("无唯一已建任务", self.run_cli("G2", collect=True)[2])
            lookup.assert_called_once_with(self.g, kind=cli.KIND_MINIMAX, episode_id="EP01",
                                           identity_key="EP01-SEG02-G2")

    def test_f_still_uses_original_inputs_when_portraits_exist(self):
        f_status, f_info, err = self.run_cli("F1")
        self.assertEqual(f_status, 0, err)
        self.load.assert_not_called()
        g_status, g_info, err = self.run_cli("G1")
        self.assertEqual(g_status, 0, err)
        self.assertNotEqual(json.loads(f_info)["fingerprint"], json.loads(g_info)["fingerprint"])
        (self.f / "plan.json").write_text(json.dumps(self.plan))
        g2_status, g2_info, err = self.run_cli("G2")
        self.assertEqual(g2_status, 0, err)
        self.assertEqual(json.loads(g2_info), dict(json.loads(g_info), sample="G2"))

    def test_duplicate_credit_and_round_guards_precede_creation(self):
        with patch.object(cli.dedup, "find_local_by_identity", return_value=[{"status": "succeeded"}]):
            self.assertIn("禁止重投", self.run_cli("G1", submit=True)[2])
            self.price.assert_not_called()
        self.assertIn("余额", self.run_cli("G1", submit=True)[2])
        self.price.assert_called_once()
        self.assertFalse((self.g / "plan.json").exists())
        self.price.return_value = (80, 100)
        self.assertIn("请先取回上轮", self.run_cli("G2", submit=True)[2])
        self.assertEqual(json.loads((self.g / "plan.json").read_text()), trial.with_portraits(self.plan, self.boards))
        self.assertFalse((self.f / "plan.json").exists())
        self.plan["duration"] = 8
        self.assertIn("实验方案或素材已变更", self.run_cli("G1", submit=True)[2])

    def test_invalid_segment_or_linked_archive_is_rejected(self):
        for seg in ("../SEG02", "SEG02/other"):
            with self.assertRaises(ValueError):
                trial.portrait_folder_for(self.root, "EP01", seg)
        self.g.symlink_to(self.f, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "链接目录"):
            trial.portrait_folder_for(*self.args)

    def setup_anchors(self):
        import board_strategy

        self.h = self.g.parent / "整板实测/SEG02"
        self.h.parent.mkdir()
        self.strategy = []
        for key in ("CHAR-002-L01", "CHAR-001-L01"):
            src = f"EP01_角色设定板/整板实测/{key}-direct.png"
            raw = src.encode()
            (self.docs / src).write_bytes(raw)
            self.strategy.append(dict(asset=key, anchor=dict(src=src, sha256=trial.digest(raw)),
                                      text=dict(src="text.png", sha256=trial.digest(b"text"))))
        strategy = patch.object(board_strategy, "load_strategy", return_value=self.strategy)
        self.strategy_load = strategy.start()
        self.addCleanup(strategy.stop)

    def test_h_only_changes_anchored_slots_one_and_four(self):
        self.setup_anchors()
        g = trial.prepare_portraits(*self.args)
        original = deepcopy(g)
        h = trial.prepare_anchored(*self.args)
        self.strategy_load.assert_called_once_with(self.root, "EP01")
        self.assertEqual(h, trial.with_anchors(g, self.strategy))
        self.assertEqual(g, original)
        self.assertEqual(dict(h, variants=[]), dict(g, variants=[]))
        before = trial.body_for(self.root, g, "G")["content"]
        after = trial.body_for(self.root, h, "H")["content"]
        self.assertEqual(len(after), 7)
        self.assertEqual([i for i, (a, b) in enumerate(zip(before, after)) if a != b], [1, 4])
        for pos, item in zip((3, 0), self.strategy):
            self.assertEqual(h["variants"][0]["refs"][pos], item["anchor"]["src"])
        (self.docs / self.strategy[0]["anchor"]["src"]).write_bytes(b"wrong")
        with self.assertRaisesRegex(ValueError, "变动"):
            trial.body_for(self.root, h, "H")

    def test_h_refuses_text_only_wrong_slot_and_bad_digest(self):
        self.setup_anchors()
        g = trial.prepare_portraits(*self.args)
        a, b = self.strategy
        text_only = dict(asset=a["asset"], text=a["text"])
        for invalid in ([], [a], [a, a, b], [text_only, b], [dict(a, anchor=b["anchor"]), b]):
            with self.assertRaises(ValueError):
                trial.with_anchors(g, invalid)
        for sha in ("invalid", b["anchor"]["sha256"], a["text"]["sha256"], g["variants"][0]["hashes"][3]):
            with self.assertRaises(ValueError):
                trial.with_anchors(g, [dict(a, anchor=dict(a["anchor"], sha256=sha)), b])
        swapped = deepcopy(g)
        for field in ("refs", "hashes"):
            data = swapped["variants"][0][field]
            data[0], data[3] = data[3], data[0]
        for plan in (self.plan, swapped, dict(g, keys=list(reversed(g["keys"]))), dict(g, segment="SEG01")):
            with self.assertRaises(ValueError):
                trial.with_anchors(plan, self.strategy)
        self.strategy_load.return_value = []
        self.assertIn("无整板实测记录", self.run_cli("H1", quote=True)[2])
        self.price.assert_not_called()

    def test_h_frozen_g_and_link_guards(self):
        self.setup_anchors()
        self.g.mkdir()
        frozen = trial.prepare_portraits(*self.args)
        (self.g / "plan.json").write_text(json.dumps(dict(frozen, duration=8)))
        self.assertIn("G 组基线已变更", self.run_cli("H1")[2])
        for ep, seg in (("EP01", "SEG01"), ("EP02", "SEG02"), ("EP01", "../SEG02")):
            with self.assertRaises(ValueError):
                trial.anchored_folder_for(self.root, ep, seg)
        self.h.symlink_to(self.g, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "链接目录"):
            trial.anchored_folder_for(*self.args)

    def test_h_receipt_reconstructs_request_from_frozen_c(self):
        self.setup_anchors()
        h = trial.prepare_anchored(*self.args)
        body = trial.body_for(self.root, h, "H")
        fingerprint = trial.digest(json.dumps(body, sort_keys=True).encode())
        f, = self.plan["variants"]
        c = dict(self.plan, prompt=self.plan["prompt"].replace(trial.BLOCKING_RULE, trial.RULE),
                 variants=[dict(f, id="C", hashes=f["hashes"][:4] + ["0"*64, f["hashes"][5]])])
        frozen = json.dumps(c).encode()
        manifest = dict(episode="EP01", segment="SEG02", control_sha256=trial.digest(frozen),
                        board=f["refs"][4], sha256=f["hashes"][4])
        archive = self.h / "assets/tasks_minimax_video.json"
        archive.parent.mkdir(parents=True)
        archive.touch()
        control = self.docs / "EP01_拼版/SEG02/plan.json"
        raw = b"testftyp"
        task = dict(status="succeeded", local_mp4="H1.mp4", sha256=trial.digest(raw),
                    params=dict(segment_id="EP01-SEG02-H1", fingerprint=fingerprint))
        files = {control: frozen, self.h / "plan.json": json.dumps(h).encode(), self.h / "H1.mp4": raw,
                 archive: json.dumps(dict(tasks=[task])).encode()}
        with patch.object(trial.blocking_refs, "read", side_effect=files.__getitem__):
            clip, = trial.blocking_refs.verified_clips(self.h, manifest, portraits=self.boards, strategy=self.strategy)
            self.assertEqual(clip["src"], "EP01_角色设定板/整板实测/SEG02/H1.mp4")
            files[self.h / "H1.mp4"] = raw + b"changed"
            with self.assertRaisesRegex(ValueError, "摘要"):
                trial.blocking_refs.verified_clips(self.h, manifest, portraits=self.boards, strategy=self.strategy)

    def test_h_quote_collection_and_submission_guards_are_isolated(self):
        self.setup_anchors()
        for sample in ("H1", "H2"):
            code, out, err = self.run_cli(sample)
            self.assertEqual(code, 0, err)
            self.assertTrue(json.loads(out)["dry_run"])
        self.assertIn("未建单", self.run_cli("H1", quote=True)[1])
        self.price.assert_called_once()
        self.assertFalse(self.h.exists())
        with patch.object(cli.dedup, "find_local_by_identity", return_value=[]) as lookup:
            self.assertIn("无唯一已建任务", self.run_cli("H2", collect=True)[2])
            lookup.assert_called_once_with(self.h, kind=cli.KIND_MINIMAX, episode_id="EP01",
                                           identity_key="EP01-SEG02-H2")
            lookup.return_value = [{"status": "submitted"}]
            self.assertIn("禁止重投", self.run_cli("H1", submit=True)[2])
            self.price.assert_called_once()
        self.assertIn("余额", self.run_cli("H1", submit=True)[2])
        self.assertFalse((self.h / "plan.json").exists())
        self.price.return_value = (80, 100)
        self.assertIn("请先取回上轮", self.run_cli("H2", submit=True)[2])
        self.assertEqual(json.loads((self.h / "plan.json").read_text()), trial.prepare_anchored(*self.args))
        self.assertFalse(self.g.exists())
