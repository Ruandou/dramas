"""从仓库根运行：python3 -B -m unittest script.test_knowledge。"""
from copy import deepcopy
import json
import subprocess
import sys
import unittest
from unittest.mock import patch

import yaml

from script import knowledge as kb


class LibraryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lib = kb.Library()
        cls.v1 = kb.Library(version=1)

    def ids(self, query, ratio="any", role="scene-writer", cast_size=None):
        return [c["id"] for c in self.lib.lookup(role, query, ratio, cast_size)]

    def test_catalog(self):
        self.assertEqual(len(self.v1.cards), 100)
        self.assertEqual(len(self.lib.cards), 118)
        for lib in (self.lib, self.v1):
            self.assertEqual({c["source"] for c in lib.cards.values()}, set(lib.sources))
        self.assertEqual({cid: self.lib.cards[cid] for cid in self.v1.cards}, self.v1.cards)
        self.assertEqual(set(self.lib.cards) - set(self.v1.cards),
                         {f"{p}{n:02d}" for p in "VPM" for n in range(1, 7)})

    def test_specialties_are_reachable(self):
        for cid, card in self.lib.cards.items():
            if cid[0] not in "VPM":
                continue
            with self.subTest(cid=cid):
                query = " ".join(card["tags"])
                self.assertIn(cid, self.ids(query, card["ratio"], cast_size=3))
                if cid.startswith("V"):
                    for ratio in ("any", "16:9"):
                        self.assertNotIn(cid, self.ids(query, ratio, cast_size=3))

    def test_context_is_not_a_goal(self):
        for query in ("职场", "老板和下属", "古装 悬疑 师徒", "父女 家庭 亲情", "都市 横屏 中景"):
            for ratio in kb.RATIOS:
                with self.subTest(query=query, ratio=ratio):
                    self.assertEqual(self.ids(query, ratio, cast_size=3), [])
        self.assertIn("D25", [c["id"] for c in self.v1.lookup("scene-writer", "老板", "16:9")])

    def test_cast_size(self):
        for n in (None, 1, 2):
            for ratio in kb.RATIOS:
                self.assertEqual(self.ids("三人调度 站队", ratio, cast_size=n), [])
                self.assertEqual(self.ids("抢答 代答", ratio, cast_size=n), [])
        self.assertEqual(self.ids("三人调度 站队", "9:16", cast_size=3), ["L16", "V03"])
        self.assertEqual(self.ids("三人调度 站队", "16:9", cast_size=4), ["L16", "D25"])
        self.assertEqual(self.ids("抢答 代答", cast_size=3), ["M03"])
        self.assertEqual(self.ids("上下反打 楼梯", "9:16", cast_size=1), [])
        self.assertEqual(self.ids("上下反打 楼梯", "9:16", cast_size=2), ["V02"])
        for n in (0, -1, 2.5, True, "3"):
            with self.assertRaisesRegex(ValueError, "正整数"):
                self.ids("站队", cast_size=n)
        with self.assertRaisesRegex(ValueError, "仅适用于 v2"):
            self.v1.lookup("scene-writer", "站队", cast_size=3)

    def test_intent_conflicts(self):
        self.assertEqual(self.ids("转折 秘密 人情"), ["S14"])  # 有秘密不等于要拒绝或揭穿
        self.assertEqual(self.ids("不想当场拒绝"), [])
        self.assertEqual(self.ids("不能直接拒绝，先旁敲侧击"), ["M01"])
        self.assertEqual(self.ids("对方拒绝，自己顺水推舟套话，不揭穿"), ["M01"])
        self.assertEqual(self.ids("人情 婉拒 还是要明确拒绝"), ["L06"])
        self.assertEqual(self.ids("不拒绝第一项，明确拒绝第二项"), ["L06"])
        self.assertEqual(self.ids("拖延 争取时间"), ["M02"])
        self.assertNotIn("V05", self.ids("递物变成抢夺", "9:16", cast_size=2))

    def test_voice_selection(self):
        for query, cid in (("人物口吻 语言画像 职业 同质化", "P01"), ("遮住名字", "P01"),
                           ("对熟人 口吻", "P02"), ("情绪表达 口吻区分", "P03"),
                           ("职业口吻 词汇", "P04"), ("口癖 方言", "P05"),
                           ("跨集一致 口吻漂移", "P06")):
            with self.subTest(query=query):
                self.assertEqual(self.ids(query)[0], cid)
        self.assertEqual(self.lib.lookup("scene-writer", "遮住名字")[0]["expanded"], ["遮名换人"])

    def test_v2_role_budgets(self):
        query = "角色口吻 句式偏好 主线 站队 三人调度 省略号"
        self.assertEqual(self.ids(query, "9:16", "story-architect", 3), ["S01"])
        self.assertEqual(self.ids(query, "9:16", "scene-writer", 3), ["P01", "V03"])
        self.assertEqual(self.ids(query, "9:16", "script-reviewer", 3), ["F02", "P01"])

    def test_role_scoping(self):
        query = "人物动机 欲望 主线 追逐 方向 出画 追问 省略号"
        self.assertEqual(self.ids(query, role="story-architect"), ["S01"])
        self.assertEqual(self.ids(query), ["S01", "E03"])
        self.assertEqual(self.ids(query, role="script-reviewer"), ["F02", "S01"])
        self.assertNotIn("segment-builder", kb.ROLES)

    def test_ratio_filter(self):
        self.assertEqual(self.ids("认亲 信物", "9:16"), ["D27"])
        self.assertEqual(self.ids("认亲 信物", "16:9"), ["E13"])  # 信物→道具，通用卡可补位
        self.assertEqual(self.ids("认亲", "16:9"), [])
        self.assertEqual(self.ids("负空间"), [])
        self.assertNotIn("D23", self.ids("双人中景 负空间"))
        self.assertEqual(self.ids("双人中景 负空间", "16:9"), ["D23"])

    def test_empty_and_aliases(self):
        self.assertEqual(self.ids("量子计算"), [])
        self.assertEqual(self.ids(""), [])
        self.assertEqual(self.ids("半夜 奔逃 追赶 方向 入画"), ["E03"])
        self.assertEqual(self.ids("凑秒", role="script-reviewer"), ["F06"])
        self.assertEqual(self.ids("凑秒"), [])

    def test_safety(self):
        with self.assertRaisesRegex(ValueError, "重复"):
            yaml.load("title: a\ntitle: b", Loader=kb.Loader)
        with self.assertRaises(yaml.YAMLError):
            yaml.load("!!python/tuple []", Loader=kb.Loader)

    def test_bad_card(self):
        for bad in (dict(id="L88"), dict(source="ghost"), dict(check=" "),
                    dict(ratio="3:2"), dict(tags=["重复"] * 5)):
            def altered(path):
                data = deepcopy(files[path])
                if path.name == "cards.yaml":
                    data[0].update(bad)
                return data

            base = kb.ROOT / "knowledge"
            files = {f: kb.read(f) for f in [base / "index.yaml", base / "index-v2.yaml", base / "sources.yaml",
                                            base / "storytelling/cards.yaml"]}
            with self.subTest(bad=bad), patch.object(kb, "read", altered):
                with self.assertRaises(ValueError):
                    kb.Library()

    def test_invalid_routing_is_rejected(self):
        original = kb.read
        for key, value in (("min_cast", {3: ["D99"]}), ("requires", {"D25": ["套话"]}),
                           ("conflicts", [{"cues": ["拒绝"], "exclude": ["M99"]}])):
            def altered(path):
                data = original(path)
                if path.name == "index-v2.yaml":
                    data[key] = value
                return data

            with self.subTest(key=key), patch.object(kb, "read", altered), self.assertRaises(ValueError):
                kb.Library()

    def test_cli_from_another_directory(self):
        proc = subprocess.run([sys.executable, "-B", kb.__file__, "--json", "--role",
                               "scene-writer", "--query", "连续动作 跨镜"],
                              cwd=kb.ROOT / "knowledge", stdout=subprocess.PIPE,
                              check=True, encoding="utf-8")
        self.assertEqual([c["id"] for c in json.loads(proc.stdout)], ["E01"])

    def test_does_not_read_evaluation(self):
        for version, expected in ((1, 7), (2, 11)):
            with patch.object(kb, "read", wraps=kb.read) as spy:
                kb.Library(version=version).lookup("scene-writer", "站队")
            self.assertEqual(len(spy.call_args_list), expected)
            self.assertFalse(any("evaluation" in c[0][0].parts for c in spy.call_args_list))

    def test_cli_cast_size_and_version(self):
        cli = [sys.executable, "-B", kb.__file__, "--json", "--role", "scene-writer",
               "--query", "抢答", "--cast-size"]
        result = subprocess.run(cli + ["3"], capture_output=True, check=True, encoding="utf-8")
        self.assertEqual([c["id"] for c in json.loads(result.stdout)], ["M03"])
        for args in (["-1"], ["0"], ["2.5"], ["3", "--version", "1"]):
            result = subprocess.run(cli + args, capture_output=True, encoding="utf-8")
            self.assertEqual(result.returncode, 2)
            self.assertIn("--cast-size", result.stderr)


if __name__ == "__main__":
    unittest.main()
