"""离线回归：不联网，不提交，含与首集实际归档的可选比对。"""
from pathlib import Path
import json
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "mcps/minimax/scripts"))
import minimax_video as cli
import sheet_trials as trial


class SheetTrial(unittest.TestCase):
    def test_invalid_folder(self):
        for ep, seg in [("../EP01", "SEG01"), ("EP01", ".."), ("EP01", "SEG01/a")]:
            with self.assertRaises(ValueError):
                trial.folder_for(ROOT, ep, seg)

    def test_block_archive_failure(self):
        with patch.object(cli.dedup, "add_submitting_placeholder", side_effect=OSError("disk")), \
             patch.object(cli, "http_request") as http:
            with self.assertRaisesRegex(RuntimeError, "未提交"):
                cli.create_task({}, archive_meta=dict(project_root=str(ROOT), segment_id="test",
                                                     require_archive=True))
            http.assert_not_called()

    def test_ep01_materials_and_archive(self):
        root = ROOT / "dramas/这间铺子只卖近路"
        folder = trial.folder_for(root, "EP01", "SEG02")
        if not (folder / "plan.json").exists():
            self.skipTest("未安装 SEG02 试片")
        plan = trial.prepare(root, "EP01", "SEG02")
        self.assertEqual(plan, json.loads((folder / "plan.json").read_text()))
        refs = {v["id"]: v["hashes"] for v in plan["variants"]}
        for group, diff in [("B", [5]), ("C", [1,2,3,4]), ("D", [1,2,3,4,5]), ("E", [1,2,3,4,5,6])]:
            self.assertEqual([i+1 for i, (a,b) in enumerate(zip(refs["A"],refs[group])) if a != b], diff)
        fingerprints = {}
        for key in refs:
            body = trial.body_for(root, plan, key)
            self.assertEqual(body["duration"], 7)
            self.assertEqual(body["content"][0]["text"], plan["prompt"])
            self.assertEqual([v["role"] for v in body["content"][1:]], ["reference_image"] * 6)
            fingerprints[key] = trial.digest(json.dumps(body, sort_keys=True).encode())
        self.assertEqual(len(set(fingerprints.values())), 5)
        archive = folder / "assets/tasks_minimax_video.json"
        if archive.is_file():
            for t in json.loads(archive.read_text())["tasks"]:
                self.assertEqual(t["params"]["fingerprint"], fingerprints[t["params"]["segment_id"][-2]])
