"""分级制板只读规划、身份与实验数据门控。"""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from script import board_strategy as bs

PROJECT = Path(__file__).resolve().parents[1] / "dramas/这间铺子只卖近路"
ASSET = "CHAR-GRP-01-L01"


def row(tier="extra", key=ASSET, **extra):
    return bs._plan(key, dict(tier=tier, side="right", reason="镜内识别", **extra), None)


class StrategyTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name).resolve()

    def test_no_config_or_shots(self):
        self.assertEqual(bs.load_strategy(self.root, "EP01"), [])
        with self.assertRaises(ValueError):
            bs.load_strategy(self.root, "../EP01")
        with patch.object(bs.pv, "read_yaml", side_effect=AssertionError):
            rows = list(bs.plan(self.root, "EP01", [row(), row("lead"), row("complex")]))
        self.assertEqual([r["route"] for r in rows], ["casting-only", "front-first", "split"])
        self.assertEqual([len(r["pending"]) for r in rows], [1, 2, 4])
        self.assertEqual(bs.proposal(self.root, row("complex"))["route"], "split")
        self.assertEqual(bs.proposal(self.root, row("lead"))["route"], "front-first")

    def test_bad_id_tier_or_shot(self):
        for key in ("PROP-001", "SCENE-001", "CHAR-001-L00", "../CHAR-001-L01"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                row(key=key)
        for spec in (dict(tier="boss"), dict(needs={"front": ["S01"]}),
                     dict(needs={"face": []}), dict(needs={"face": ["S01", "S01"]})):
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                row(**spec)
        with self.assertRaisesRegex(ValueError, "出场"):
            bs._plan(ASSET, dict(tier="extra", side="left", needs={"back": ["S02"]}),
                     {"S02": {"CHAR-001-L01"}})

    def test_text_only_casting(self):
        design = dict(assets={ASSET: dict(anchor="Man", views={v: v for v in bs.pv.VIEWS["looks"]})})
        with patch.object(bs.pv, "read_yaml", return_value=design), \
             patch.object(bs.extract_prompt, "extract", return_value=("heading", "wheat-grey " + bs.VERTICAL)) as extract:
            draft = bs.proposal(self.root, row(), "wheat-grey")
            extract.assert_called_once_with(self.root/"资产/角色卡片.md", "CHAR-GRP-01")
            self.assertEqual(draft["image_urls"], [])
            self.assertEqual(draft["route"], "casting-only")
            self.assertNotIn(bs.VERTICAL, draft["prompt"])
            self.assertIn("screen RIGHT", draft["prompt"])
            with self.assertRaisesRegex(ValueError, "关键词"):
                bs.proposal(self.root, row(), "missing")
        for r in (row("complex"), row("lead"), row(key="CHAR-001-L02")):
            with self.assertRaises(ValueError):
                bs.card_text(self.root, r, "gold")

    def test_derived_look_never_casts(self):
        key = "CHAR-001-L02"
        derived = row("standard", key)
        with self.assertRaisesRegex(ValueError, "L01"):
            bs.proposal(self.root, derived)
        with patch.object(bs.pv.Inventory, "lookup", side_effect=lambda k: None if k == key else k):
            self.assertEqual(bs.proposal(self.root, derived)["route"], "front-first")
        design = dict(assets={key: dict(anchor="Adult", views={v: v for v in bs.pv.VIEWS["looks"]})})
        with patch.object(bs.pv.Inventory, "lookup", side_effect=lambda k: k), \
             patch.object(bs.pv, "read_yaml", return_value=design):
            draft = bs.proposal(self.root, derived)
            self.assertEqual(draft["image_urls"], ["CHAR-001-L01", key])
            self.assertIn("Keep the SAME face", draft["prompt"])
            self.assertIn("SAME person as the reference image", draft["prompt"])

    def test_agent_studio_template(self):
        for ratio in ("Vertical 9:16", "Horizontal 16:9"):
            result = bs.reframe(f"{bs.STUDIO} Brown eyes. {ratio}, cinematic lighting.", "four views.")
            self.assertNotIn(ratio, result)
            self.assertIn("Brown eyes.", result)
            self.assertTrue(result.startswith("four views."))
        with self.assertRaisesRegex(ValueError, "模板"):
            bs.reframe("unexpected composition", "four views")

    def test_full_body_inventory_reuses_all_views(self):
        with patch.object(bs.pv.Inventory, "lookup", return_value="existing"):
            todo, = bs.plan(self.root, "EP01", [row()])
            self.assertEqual(todo["route"], "split")
            self.assertEqual(todo["pending"], ["face"])

    def test_existing_look_must_not_cast(self):
        with patch.object(bs.pv.Inventory, "lookup", side_effect=lambda k: "front" if k == ASSET else None):
            for tier in ("standard", "lead", "extra"):
                todo, = bs.plan(self.root, "EP01", [dict(row(tier), text={"src":"sample"})])
                self.assertEqual(todo["route"], "anchor")
                self.assertEqual(todo["pending"], ["board"])
            todo, = bs.plan(self.root, "EP01", [dict(row(), anchor={"src":"anchor"})])
            self.assertEqual(todo["pending"], [])
            self.assertEqual(todo["route"], "review-anchor")


class RealStrategyTests(unittest.TestCase):
    def setUp(self):
        self.path = bs.folder_for(PROJECT, "EP01") / "样板记录.json"
        if not self.path.exists():
            self.skipTest("未安装整板实测")

    def test_real_people_sources_and_shots(self):
        rows = bs.load_strategy(PROJECT, "EP01")
        self.assertEqual(len(rows), 6)
        self.assertEqual([r["asset"] for r in rows if "anchor" in r], ["CHAR-001-L01", "CHAR-002-L01"])
        self.assertEqual([r["asset"] for r in rows if "text" in r], [ASSET, "CHAR-GRP-02-L01"])
        self.assertEqual(rows[0]["needs"]["face"], ["S10", "S36"])
        self.assertEqual(bs.proposal(PROJECT, rows[4])["route"], "anchor")
        with patch.object(bs.boards, "load_boards", return_value=[
            dict(asset=r["asset"], views=["face", "front", r["side"], "back"]) for r in rows
        ]):
            self.assertTrue(all(r["pending"] == [] for r in bs.plan(PROJECT, "EP01", rows)))

    def test_cannot_change_shas_side_text_or_refs(self):
        from json import loads, dumps
        read = bs.read
        for i, key, value in [(0, "front_sha256", ""), (0, "sha256", ""), (1, "side", "left"),
                              (2, "prompt", "different"), (2, "refs", ["x"]), (3, "card_sha256", "")]:
            data = loads(read(self.path))
            data["samples"][i][key] = value
            with self.subTest(key=key), patch.object(bs, "read", side_effect=lambda p:
                    dumps(data).encode() if p == self.path else read(p)), self.assertRaises(ValueError):
                bs.load_strategy(PROJECT, "EP01")


if __name__ == "__main__":
    unittest.main()
