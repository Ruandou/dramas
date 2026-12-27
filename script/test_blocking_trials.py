"""离线回归：构图试片 F 只允许替换冻结 C 组的图 5 和对应引用规则。"""
import argparse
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
import blocking_refs


class BlockingTrials(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.root = Path(stack.enter_context(tempfile.TemporaryDirectory())).resolve() / "样剧"
        self.docs = self.root / "docs"
        self.args = (self.root, "EP01", "SEG02")
        self.baseline = trial.folder_for(*self.args)
        self.baseline.mkdir(parents=True)
        (self.root / "制片规范.md").touch()
        self.folder = self.docs / "EP01_构图/SEG02"
        self.folder.mkdir(parents=True)
        self.plan = dict(episode="EP01", segment="SEG02", duration=7, ratio="9:16",
                         model="MiniMax-H3", resolution="768P", generate_audio=True,
                         keys=["CHAR-001-L01", "CHAR-003-L01", "CHAR-GRP-01-L01",
                               "CHAR-002-L01", "SCENE-001", "PROP-003"],
                         prompt="田酥端饼过门。" + trial.RULE + "\n镜头3：哎，还烫手呢。\n木门轴轻响。",
                         variants=[])
        for group, title in trial.TITLES.items():
            refs = [f"{group}-{k}.jpg" for k in self.plan["keys"]]
            hashes = [trial.digest(ref.encode()) for ref in refs]
            self.plan["variants"].append(dict(id=group, title=title, refs=refs, hashes=hashes))
            for src in refs:
                (self.docs / src).write_bytes(src.encode())
        self.frozen = self.baseline / "plan.json"
        self.frozen.write_text(json.dumps(self.plan), encoding="utf-8")
        self.board = self.folder / "coverage.jpg"
        self.board.write_bytes(b"test-board-bytes")
        self.blocking = dict(board=self.board.relative_to(self.docs).as_posix(),
                             sha256=trial.digest(self.board.read_bytes()))
        self.prepare = stack.enter_context(patch.object(trial, "prepare", return_value=deepcopy(self.plan)))
        self.load = stack.enter_context(patch.object(blocking_refs, "load_blocking", return_value=self.blocking))
        for obj, name in [(cli, "http_request"), (cli, "create_task"), (cli, "get_task"),
                          (cli, "cmd_download"), (cli.requests.Session, "request")]:
            stack.enter_context(patch.object(obj, name, side_effect=AssertionError(f"离线测试禁止 {name}")))

    def test_only_fifth_reference_and_its_rule_change(self):
        result = trial.prepare_blocking(*self.args)
        self.prepare.assert_called_once_with(*self.args)
        self.load.assert_called_once_with(*self.args)
        self.assertEqual(self.plan, self.prepare.return_value, "不得原地修改基线")
        self.assertEqual(self.plan, json.loads(self.frozen.read_text()))
        for key in ("episode", "segment", "keys", "model", "duration", "ratio", "resolution", "generate_audio"):
            self.assertEqual(result[key], self.plan[key], key)
        self.assertEqual(result["prompt"], self.plan["prompt"].replace(trial.RULE, trial.BLOCKING_RULE))
        self.assertIn("图5", trial.BLOCKING_RULE)
        variant, = result["variants"]
        self.assertEqual(variant["id"], "F")
        base, = [v for v in self.plan["variants"] if v["id"] == "C"]
        for field, replacement in (("refs", "board"), ("hashes", "sha256")):
            expected = list(base[field])
            expected[4] = self.blocking[replacement]
            self.assertEqual(variant[field], expected)
        a = trial.body_for(self.root, self.plan, "C")["content"]
        b = trial.body_for(self.root, result, "F")["content"]
        self.assertEqual(len(b), 7)
        self.assertEqual([x["role"] for x in b[1:]], ["reference_image"] * 6)
        self.assertEqual([i for i, (x, y) in enumerate(zip(a, b)) if x != y], [0, 5])
        self.board.write_bytes(b"modified-after-prepare")
        with self.assertRaises(ValueError):
            trial.body_for(self.root, result, "F")

    def test_missing_board_never_falls_back_to_old_scene(self):
        self.load.return_value = None
        with self.assertRaisesRegex(ValueError, "未生成构图板"):
            trial.prepare_blocking(*self.args)

    def test_requires_complete_frozen_baseline_not_only_variant_c(self):
        for field in ("prompt", "other_group", "duration"):
            with self.subTest(field=field):
                changed = deepcopy(self.plan)
                if field == "other_group":
                    changed["variants"][0]["hashes"][0] = "0" * 64
                elif field == "duration":
                    changed["duration"] += 1
                else:
                    changed["prompt"] += "漂移"
                self.prepare.return_value = changed
                with self.assertRaisesRegex(ValueError, "原拼版实验已变更"):
                    trial.prepare_blocking(*self.args)
        self.load.assert_not_called()

    def test_linked_or_missing_plan_cannot_replace_local_baseline(self):
        moved = self.frozen.rename(self.baseline / "other.json")
        with self.assertRaises((ValueError, FileNotFoundError)):
            trial.prepare_blocking(*self.args)
        self.frozen.symlink_to(moved)
        with self.assertRaises(ValueError):
            trial.prepare_blocking(*self.args)
        self.load.assert_not_called()

    def test_invalid_frozen_layout_or_non_unique_rule_is_rejected(self):
        for defect in ("wrong_slot", "too_few", "missing_rule", "duplicate_rule", "identical_board"):
            with self.subTest(defect=defect):
                plan = deepcopy(self.plan)
                baseline, = [v for v in plan["variants"] if v["id"] == "C"]
                if defect == "wrong_slot":
                    plan["keys"][4], plan["keys"][5] = plan["keys"][5], plan["keys"][4]
                elif defect == "too_few":
                    baseline["refs"].pop()
                elif defect == "missing_rule":
                    plan["prompt"] = plan["prompt"].replace(trial.RULE, "")
                elif defect == "duplicate_rule":
                    plan["prompt"] += trial.RULE
                else:
                    baseline["hashes"][4] = self.blocking["sha256"]
                self.prepare.return_value = plan
                self.frozen.write_text(json.dumps(plan), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "基线位次或指令不符"):
                    trial.prepare_blocking(*self.args)

    def run_cli(self, sample, collect=False):
        args = argparse.Namespace(project_root=self.root, episode="EP01", segment="SEG02",
                                  sample=sample, submit=False, collect=collect)
        out, err = StringIO(), StringIO()
        with patch.object(cli, "default_model", return_value=cli.DEFAULT_MODEL), \
             patch.object(cli.engine_registry, "default_engine", return_value="minimax"), \
             patch.object(cli, "BASE_URL", "https://metaso.cn/api/minimax"), \
             patch.object(cli, "api_key", return_value="offline-test-only"), \
             redirect_stdout(out), redirect_stderr(err):
            status = cli.cmd_sheet_trial(args)
        return status, out.getvalue(), err.getvalue()

    def test_only_two_dry_runs_and_no_fallback_to_ordinary_trial(self):
        for label in ("F1", "F2"):
            status, out, err = self.run_cli(label)
            self.assertEqual(status, 0, err)
            summary = json.loads(out)
            self.assertEqual((summary["sample"], summary["pictures"], summary["duration"], summary["dry_run"]),
                             (label, 6, 7, True))
        self.assertEqual(self.load.call_count, 2)
        for label in ("F3", "F0", "F11", "G1"):
            self.assertNotEqual(self.run_cli(label)[0], 0)
        self.assertEqual(self.load.call_count, 2)
        self.assertEqual(self.run_cli("C3")[0], 0)
        self.assertEqual(self.load.call_count, 2)
        self.assertFalse((self.folder / "plan.json").exists())

    def test_collection_uses_isolated_blocking_archive(self):
        (self.baseline.parent / "manifest.json").write_text("{}")
        with patch.object(cli.dedup, "find_local_by_identity", return_value=[]) as lookup:
            for label, folder in (("F1", self.folder), ("F2", self.folder), ("C1", self.baseline)):
                status, _, err = self.run_cli(label, collect=True)
                self.assertNotEqual(status, 0)
                self.assertIn("无唯一已建任务", err)
                lookup.assert_called_once_with(folder, kind=cli.KIND_MINIMAX, episode_id="EP01",
                                               identity_key=f"EP01-SEG02-{label}")
                lookup.reset_mock()
            self.assertNotEqual(self.run_cli("F3", collect=True)[0], 0)
            lookup.assert_not_called()
