"""角色设定板实包集成、来源及显式失败；不产生图片或任务。"""
from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from script import character_boards as boards


class PortraitBoards(unittest.TestCase):
    root = Path(__file__).resolve().parents[1] / "dramas/这间铺子只卖近路"

    def setUp(self):
        self.folder = boards.folder_for(self.root, "EP01")
        if not (self.folder / "manifest.json").is_file():
            self.skipTest("未安装首集独立角色板")

    def test_cast_and_sizes(self):
        rows = boards.load_boards(self.root, "EP01")
        self.assertEqual(len(rows), 6)
        self.assertEqual(len({s["sha256"] for row in rows for s in row["sources"]}), 24)
        self.assertEqual(len({row["src"] for row in rows}), 6)
        for row in rows:
            key = row["asset"]
            self.assertEqual(row["size"], [3768, 1664])
            self.assertEqual(row["views"], [s["view"] for s in row["sources"]])
            self.assertEqual(row["views"], ["face", "front", row["views"][2], "back"])
            self.assertIn(row["views"][2], ("left", "right"))
            self.assertTrue(row["sources"][0]["src"].endswith(f"/{key}-face.png"))
            self.assertTrue(row["sources"][1]["src"].endswith(f"/{key}.png"))
            self.assertNotIn("pro-", row["src"])

    def test_missing_or_swapped_sources(self):
        spec = json.loads(boards.read(self.folder / "directions.json"))
        first = sorted(spec["looks"])[0]
        _, stock = boards.sheets.inventory(self.root, "EP01")
        ids = list(spec["looks"])
        for defect in ("omitted", "side", "sha", "missing", "duplicate"):
            raw = deepcopy(spec)
            inputs = deepcopy(stock)
            item = raw["looks"][first]
            if defect == "omitted":
                del raw["looks"][first]
            elif defect == "side":
                item["side"] = "front"
            elif defect == "sha":
                item["front_sha256"] = "0" * 64
            elif defect == "missing":
                inputs[first + "-v-" + item["side"]].pop("src")
            def read(path):
                if path == self.folder / "directions.json":
                    return json.dumps(raw).encode()
                if defect == "duplicate" and path.name == first + "-face.png":
                    return (self.root / "assets/looks" / (first + ".png")).read_bytes()
                return path.read_bytes()
            with self.subTest(defect=defect), patch.object(boards.sheets, "inventory", return_value=(ids,inputs)), \
                 patch.object(boards,"read",side_effect=read), self.assertRaises(ValueError):
                boards.build(self.root, "EP01", check=True)

    def test_disallow_path_escape(self):
        with self.assertRaises(ValueError):
            boards.folder_for(self.root, "../EP01")
        with self.assertRaises(ValueError):
            boards.trial_clips(self.root, "EP01", "../SEG02", [])

    def test_hybrid_without_g_board_or_body_files(self):
        recipe = self.folder / "近景实测/hybrid.json"
        if not recipe.is_file():
            self.skipTest("未安装混合板")
        spec = json.loads(boards.read(recipe))
        with patch.object(boards, "load_boards", side_effect=AssertionError("不应依赖 G")), \
                patch.object(boards.sheets, "inventory", side_effect=AssertionError("不应读取独立侧背")):
            row = boards.hybrid(self.root, "EP01")
            self.assertEqual([s["sha256"] for s in row["sources"]],
                             [spec["anchor_sha256"], spec["face_sha256"]])
            self.assertEqual(row["size"], [1886, 834])
            original = boards.read
            for field, bad in [("first_width", 890), ("asset", "../X"), ("face_sha256", "0"*64)]:
                def change(path):
                    if path == recipe:
                        return json.dumps({**spec, field: bad}).encode()
                    return original(path)
                with self.subTest(field=field), patch.object(boards, "read", side_effect=change), \
                        self.assertRaises(ValueError):
                    boards.hybrid(self.root, "EP01")

    def test_desk_planned_six_inputs_match_submission(self):
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mcps/minimax/scripts"))
        import sheet_trials
        from script import director_desk
        plan = sheet_trials.prepare_portraits(self.root, "EP01", "SEG02")
        row, = plan["variants"]
        data = director_desk.build(self.root, "EP01")
        self.assertEqual(data["blocking"]["SEG02"]["boardRefs"], row["refs"])
        self.assertEqual(row["id"], "G")
        self.assertEqual([b["src"] for k in plan["keys"][:4] for b in data["boards"]
                          if b["asset"] == k], row["refs"][:4])
        self.assertEqual(len(sheet_trials.body_for(self.root, plan, "G")["content"]), 7)
