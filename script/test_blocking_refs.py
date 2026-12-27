"""三层构图的本地校验与余额保护；不创建视频、不发请求。"""
from argparse import Namespace
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from script import blocking_refs as refs

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "mcps/minimax/scripts"))
import minimax_video as cli
import sheet_trials as st


class BlockingTests(unittest.TestCase):
    def test_real_shots_and_source_binding(self):
        project = ROOT / "dramas/这间铺子只卖近路"
        folder = refs.folder_for(project, "EP01", "SEG02")
        if not (folder / "manifest.json").is_file():
            self.skipTest("未安装本段构图")
        actual = refs.load_blocking(project, "EP01", "SEG02")
        a, b, c = actual["frames"]
        self.assertEqual([s["shot"] for s in (a,b,c)], ["S04","S05","S06"])
        self.assertEqual(a["scene"], b["scene"])
        self.assertEqual(c["scene"], a["scene"] + "-v-reverse")
        self.assertEqual(c["text_only"], ["PROP-004"])
        self.assertEqual([s["duration"] for s in (a,b,c)], [3,2,2])
        for frame in actual["frames"]:
            for source in frame["sources"].values():
                self.assertEqual(source["sha256"], refs.digest(refs.read(project / "docs" / source["src"])))
        self.assertEqual(actual["sha256"], refs.digest(refs.read(folder / "coverage.jpg")))
        self.assertEqual(len({s["sha256"] for s in (a,b,c)}), 3)

    def test_no_overwrite_no_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            with self.assertRaises(ValueError):
                refs.folder_for(root, "EP01", "../SEG01")
            self.assertIsNone(refs.load_blocking(root, "EP01", "SEG02"))
            file = root / "file"
            refs.save(file, b"original", False)
            with self.assertRaises(ValueError):
                refs.save(file, b"other", False)
            refs.save(file, b"original", True)
            linked = root / "linked"
            linked.symlink_to(file)
            with self.assertRaises(ValueError):
                refs.read(linked)

    def test_receipt_checks_request_fingerprint_and_local_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            folder = refs.folder_for(root, "EP01", "SEG02")
            (folder / "assets").mkdir(parents=True)
            manifest = dict(episode="EP01", segment="SEG02", control_sha256=refs.digest(b"{}"))
            fingerprint = refs.digest(b"{}")
            raw = b"testftyp"
            task = dict(status="succeeded", local_mp4="F1.mp4", sha256=refs.digest(raw),
                        params=dict(segment_id="EP01-SEG02-F1", fingerprint=fingerprint))
            def read(path):
                if path.name == "tasks_minimax_video.json":
                    return json.dumps(dict(tasks=[task])).encode()
                return raw if path.name.endswith(".mp4") else b"{}"
            (folder / "assets/tasks_minimax_video.json").touch()
            with patch.object(refs, "read", side_effect=read), \
                 patch.object(st, "with_blocking", return_value={}), \
                 patch.object(st, "body_for", return_value={}):
                clip, = refs.verified_clips(folder, manifest)
                self.assertEqual(clip["round"], 1)
                task["params"]["fingerprint"] = "stale"
                with self.assertRaisesRegex(ValueError, "归档校验"):
                    refs.verified_clips(folder, manifest)
                task["params"]["fingerprint"] = fingerprint
                task["sha256"] = "bad"
                with self.assertRaisesRegex(ValueError, "摘要"):
                    refs.verified_clips(folder, manifest)

    def test_quote_is_metadata_only(self):
        body = dict(model="MiniMax-H3", duration=7, resolution="768P",
                    content=[{"text":"private"}] + [{"image_url":"secret"}]*6)
        price = dict(taskType="GENERATION", resolution="768P", outputVideoSeconds=7,
                     inputImageCount=6, totalCreditCost=82.8)
        with patch.object(cli, "http_request", side_effect=[{"data":price},{"balance":44.8}]) as http:
            cost, balance = cli.sheet_trial_quote(body)
            self.assertEqual(cost - balance, 38)
            payload = http.call_args_list[0].kwargs["body"]
            self.assertEqual(payload["inputImageCount"], 6)
            self.assertNotIn("content", payload)
            self.assertNotIn("secret", json.dumps(payload))
            self.assertEqual([c.args[1] for c in http.call_args_list],
                             ["/v2/credits/estimate", "/v2/credits/balance"])
        for mismatch in [dict(inputImageCount=5), dict(outputVideoSeconds=6), dict(totalCreditCost="NaN")]:
            with patch.object(cli, "http_request", side_effect=[{"data":dict(price, **mismatch)},{"balance":100}]), \
                 self.assertRaises(ValueError):
                cli.sheet_trial_quote(body)

    def test_no_credit_stops_before_writing_plan_or_request(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root / "制片规范.md").touch()
            sheets = root / "docs/EP01_拼版"
            sheets.mkdir(parents=True)
            (sheets / "manifest.json").touch()
            folder = root / "docs/EP01_构图/SEG02"
            folder.mkdir(parents=True)
            args = Namespace(project_root=root, episode="EP01", segment="SEG02",
                             sample="F1", submit=True, collect=False)
            err = StringIO()
            with patch.object(cli, "api_key", return_value="offline"), \
                 patch.object(cli, "default_model", return_value=cli.DEFAULT_MODEL), \
                 patch.object(cli, "BASE_URL", "https://metaso.cn/api/minimax"), \
                 patch.object(cli.engine_registry, "default_engine", return_value="minimax"), \
                 patch.object(cli, "http_request", side_effect=AssertionError), \
                 patch.object(st, "prepare_blocking", return_value={}), \
                 patch.object(st, "body_for", return_value=dict(duration=7, content=[{}]*7)), \
                 patch.object(cli, "sheet_trial_quote", return_value=(82.8,44.8)), \
                 patch.object(cli, "create_task", side_effect=AssertionError) as create, \
                 redirect_stdout(StringIO()), redirect_stderr(err):
                self.assertEqual(cli.cmd_sheet_trial(args), 1)
                self.assertIn("余额", err.getvalue())
                create.assert_not_called()
                self.assertFalse((folder / "plan.json").exists())
                self.assertFalse((folder / "assets/tasks_minimax_video.json").exists())
