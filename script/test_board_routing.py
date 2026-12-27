"""G/H/I：镜级路由、合段、身份、库存、验收和旧项目兼容。全程离线。"""
from copy import deepcopy
from pathlib import Path
import unittest
from unittest.mock import patch

from script import board_routing as br

A, B = "CHAR-001-L01", "CHAR-002-L01"
ROOT = Path(__file__).resolve().parents[1] / "dramas/这间铺子只卖近路"


def actor(key=A, tier="standard", **kwargs):
    return br.bs._plan(key, dict(tier=tier, side="left", reason="test", **kwargs), None)


def take(num, *keys, visual="", size="近景"):
    return dict(shot_id=f"EP01-S{num:02}", refs=dict(scene_id="SCENE-001", look_ids=list(keys)),
                assets=dict(look_urls={k: k + ".png" for k in keys}),
                api=dict(content_roles=[dict(file=k, role="reference_image") for k in keys],
                         subjects=[dict(id=k, role="character") for k in keys],
                         shots=[dict(shot_type=size, visual=visual, speakers=[])]))


def group(*shots):
    keys = list(dict.fromkeys(k for s in shots for k in s["refs"]["look_ids"]))
    seg = take(1, *keys)
    del seg["shot_id"]
    seg.update(segment_id="EP01-SEG01", shot_ids=[s["shot_id"] for s in shots])
    seg["api"]["shots"] = [deepcopy(s["api"]["shots"][0]) for s in shots]
    return seg


def run(shots, rows, seg=None, views=None, stock=None):
    if stock is None:
        stock = {row["asset"]: {g: {"src": g, "sha256": g*64} for g in "GHI"} for row in rows}
    return br.route("EP01", shots, [seg or group(*shots)], rows, stock, views)


class Routing(unittest.TestCase):
    def test_decision_table(self):
        for tier, g in (("complex", "G"), ("lead", "I"), ("supporting", "I"),
                        ("standard", "H"), ("extra", "H")):
            self.assertEqual(br.choose(tier, set())[0], g)
            self.assertEqual(br.bs.initial_target(actor(tier=tier)), g)
            for signal in ("emotion", "reverse", "left", "right", "back"):
                self.assertEqual(br.choose(tier, {signal})[0], "G")
        self.assertEqual(br.choose("lead", {"face"})[0], "G")
        self.assertEqual(br.choose("extra", {"face"})[0], "I")
        self.assertEqual(br.choose("lead", {"detail"}, close=True, speaker=True)[0], "H")
        self.assertEqual(br.choose("lead", set(), close=True, speaker=True)[0], "G")
        self.assertEqual(br.choose("lead", set(), back=True, close=True, speaker=True)[0], "H")
        self.assertEqual(br.bs.initial_target(actor("CHAR-002-L02")), "G")

    def test_config(self):
        for bad in (dict(needs={"right": ["S01"]}), dict(needs={"detail": ["S01"], "emotion": ["S01"]}),
                    dict(accepted={"I": "a"*64}), dict(accepted={"G": "bad"}), dict(anchor_no_back="true")):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                actor(**bad)

    def test_no_downgrade(self):
        board = {"src": "x", "sha256": "a"*64}
        self.assertEqual(br.select(A, "I", "", {"H": board})["state"], "blocked")
        self.assertEqual(br.select(A, "G", "", {"I": board})["state"], "blocked")
        self.assertEqual(br.select(A, "H", "", {"G": board, "I": board})["selected"], "I")
        self.assertEqual(br.select(A, "I", "", {"G": board})["state"], "reuse")

    def test_inventory_acceptance(self):
        h = {"src": "h", "sha256": "a"*64}
        g = dict(asset=B, views=["face", "front", "left", "back"], src="g", sha256="b"*64)
        rows = [dict(actor(), anchor=h, text=h), actor(B, accepted={"G": "b"*64})]
        with patch.object(br.boards, "load_hybrids", return_value={}):
            stock = br.inventory(ROOT, "EP01", rows, [g])
            self.assertEqual(stock, {A: {}, B: {"G": g}})
            rows[0]["accepted"] = {"H": "a"*64}
            self.assertEqual(br.inventory(ROOT, "EP01", rows, [g])[A], {"H": h})
            rows[0]["anchor"] = dict(h, sha256="c"*64)
            with self.assertRaisesRegex(ValueError, "验收板"):
                br.inventory(ROOT, "EP01", rows, [g])

    def test_face_only_for_right_actor(self):
        shots = [take(1, A, B, visual=A+"嘴唇发抖，低声开口。"+B+"握紧拳头。", size="特写"),
                 take(2, A, B, visual=A+"指向烟蓝背影，喊"+B+"停下。"),
                 take(3, A, visual=A+"转身背对镜头。")]
        rows = [actor(A, "lead", anchor_no_back=True), actor(B)]
        data = run(shots, rows)
        self.assertEqual([r["target"] for r in data["shots"]["S01"]], ["G", "H"])
        self.assertEqual([r["target"] for r in data["shots"]["S02"]], ["I", "H"])
        self.assertEqual(data["shots"]["S03"][0]["target"], "G")
        self.assertEqual([r["selected"] for r in data["segments"]["SEG01"]], ["G", "H"])

    def test_reverse_pair_and_segment_order(self):
        shots = [take(1, A, B), take(2, B, A)]
        views = {"EP01-S01": {B: "back"}, "EP01-S02": {A: "back"}}
        rows = [actor(), actor(B)]
        data = run(shots, rows, views=views)
        for values in data["shots"].values():
            self.assertEqual([v["target"] for v in values], ["G", "H"])
        self.assertEqual([(v["asset"], v["target"]) for v in data["segments"]["SEG01"]],
                         [(A, "G"), (B, "G")])
        shots[1]["refs"]["scene_id"] = "SCENE-002"
        self.assertEqual(run(shots, rows, views=views)["summary"]["shots"]["G"], 0)

    def test_single_angle_not_replaced_or_forgotten(self):
        for suffix, views in (("-mesh", {}), ("-v-left", {A: "left"})):
            shot = take(1, A)
            seg = group(shot)
            shot["assets"].update(look_urls={A: A+suffix+".png"}, view_refs=views)
            data = run([shot], [actor()], seg=seg)
            self.assertEqual(data["shots"]["S01"][0]["state"], "pinned")
            self.assertEqual(data["summary"]["segmentBlocked"], 1)
            seg["assets"] = deepcopy(shot["assets"])
            self.assertEqual(run([shot], [actor()], seg=seg)["summary"]["segmentPinned"], 1)
            self.assertEqual(run([take(1, A)], [actor()], seg=seg)["summary"]["segmentBlocked"], 1)

    def test_malformed_mirror_or_identity_not_accepted(self):
        shots = [take(1, A), take(2, B)]
        rows = [actor(), actor(B)]
        for field, value in (("look_urls", {A: B+".png"}), ("look_urls", {B: B+".png"})):
            bad = deepcopy(shots)
            bad[0]["assets"][field] = value
            with self.assertRaises(ValueError):
                run(bad, rows)
        seg = group(*shots)
        seg["api"]["shots"][0]["visual"] = "changed"
        with self.assertRaisesRegex(ValueError, "不同步"):
            run(shots, rows, seg=seg)
        with self.assertRaisesRegex(ValueError, "覆盖"):
            run(shots, rows, seg=group(*shots[::-1]))
        shots[0]["refs"]["look_ids"] = [B]
        with self.assertRaisesRegex(ValueError, "look_ids"):
            run(shots, rows)

    def test_existing_episode(self):
        if not (ROOT / "docs/EP01_角色设定板/manifest.json").exists():
            self.skipTest("未安装本地样板")
        plan = br.build(ROOT, "EP01")
        self.assertEqual((len(plan["shots"]), len(plan["segments"])), (36, 12))
        self.assertEqual(plan["summary"]["blocked"] + plan["summary"]["segmentBlocked"], 0)
        for sid, expected in {"S04":"I", "S05":"G", "S10":"G", "S21":"H", "S36":"G"}.items():
            row, = [v for v in plan["shots"][sid] if v["asset"] == A]
            self.assertEqual(row["selected"], expected, sid)
        self.assertFalse(any(v["selected"] != "G" for rows in plan["shots"].values()
                             for v in rows if v["asset"] == B))

    def test_partial_g_requires_explicit_scope(self):
        boards = br.boards
        from json import dumps
        spec = dict(episode="EP01", looks={A: {"side": "left"}})
        with patch.object(boards.pv, "assert_valid_drama_project_root", return_value=ROOT), \
             patch.object(boards.sheets, "inventory", return_value=([A, B], {})), \
             patch.object(boards, "_input", side_effect=lambda f,s,k,v,d: (dict(sha256=v, view=v), v)), \
             patch.object(boards, "_compose", return_value=None), \
             patch.object(boards.sheets, "save_sheet", return_value={}), \
             patch.object(boards.blocking, "save"), \
             patch.object(boards, "read", side_effect=lambda path: dumps(spec).encode()):
            with self.assertRaisesRegex(ValueError, "覆盖"):
                boards.build(ROOT, "EP01", check=True)
            spec["portrait_assets"] = [A]
            row, = boards.build(ROOT, "EP01", check=True)
            self.assertEqual(row["asset"], A)

    def test_multi_hybrid_and_legacy_collision(self):
        from json import dumps
        boards = br.boards
        folder = boards.folder_for(ROOT, "EP01") / "近景实测"
        files = [folder / (k + "-hybrid.json") for k in (A, B)]
        def read(path):
            return dumps({"asset": B if path == files[1] else A})
        with patch.object(Path, "glob", return_value=files), patch.object(Path, "exists", return_value=True), \
             patch.object(boards, "read", side_effect=read), \
             patch.object(boards, "hybrid", side_effect=lambda *a, **kwargs: kwargs["asset"]):
            self.assertEqual(boards.load_hybrids(ROOT, "EP01", []), {A:A, B:B})
            files.append(folder / "hybrid.json")
            with self.assertRaisesRegex(ValueError, "重复"):
                boards.load_hybrids(ROOT, "EP01", [])


if __name__ == "__main__":
    unittest.main()
