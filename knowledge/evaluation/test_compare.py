"""可在投票前运行；验证匿名渲染、镜像位置和解盲计分，不代替主观盲评。"""
from contextlib import redirect_stdout
from io import StringIO
import re
import unittest
from unittest.mock import patch

from knowledge.evaluation import compare as ab


class ComparisonTests(unittest.TestCase):
    def test_paired_budget_and_speech(self):
        _, queries, versions = ab.load_inputs()
        self.assertEqual(sum(sum(q["budget"]) for q in queries.values()), 214)
        for version in versions:
            self.assertEqual(sum(len(t["shots"]) for t in version.values()), 50)
            for key, row in version.items():
                lines = []
                for shot, seconds in zip(row["shots"], queries[key]["budget"]):
                    spoken = re.findall(r"「([^「」]+)」", shot)
                    self.assertEqual(shot.count("「"), shot.count("」"))
                    self.assertEqual(len(spoken), shot.count("「"))
                    # 仅针对这份固定样本的描述性检查，不是生产门控。
                    self.assertLessEqual(sum(map(len, spoken)), seconds * 5, key)
                    lines.extend(spoken)
                self.assertGreaterEqual(len(lines), 2, key)  # 说话人仍需人工核对

    def test_mirrored_anonymous(self):
        sides = ab.left_sides()
        self.assertEqual(len(sides[1]), 10)
        self.assertEqual(sides[2], set(ab.IDS) - sides[1])
        dims, scenes, versions = ab.load_inputs()
        for j in ab.JUDGES:
            stream = StringIO()
            with redirect_stdout(stream):
                ab.blind(j, dims, scenes, versions, sides)
            body = stream.getvalue()
            self.assertNotRegex(body, "辅助版|基线版|baseline|assisted|知识卡")
            self.assertEqual(re.findall(r"^(T\d+)｜", body, re.M),
                             list(ab.IDS if j == 1 else reversed(ab.IDS)))
            for k in ab.IDS:
                first, second = (v[k]["shots"][0] for v in versions)
                self.assertEqual(body.index(second) < body.index(first), k in sides[j])

    def test_decode_both_positions(self):
        sides = ab.left_sides()
        for j in ab.JUDGES:
            rows = [dict(id=k, votes="LL=RR" if k in sides[j] else "RR=LL", reason="测试")
                    for k in reversed(ab.IDS)]
            with patch.object(ab, "read", return_value=rows):
                self.assertEqual(ab.scores(j, sides), {k: [1, 1, 0, -1, -1] for k in ab.IDS})
                rows[0]["votes"] = "L==X="
                with self.assertRaises(ValueError):
                    ab.scores(j, sides)

    def test_reject_duplicated_or_missing_id(self):
        for ids in (ab.IDS[:-1], ab.IDS + ("T02",)):
            with self.assertRaises(ValueError):
                ab.indexed([dict(id=k) for k in ids], "测试", set())


if __name__ == "__main__":
    unittest.main()
