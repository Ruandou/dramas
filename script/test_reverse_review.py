"""对照组、共同可判率、模板输入的离线测试。"""
from copy import deepcopy
import unittest

from script import reverse_review as trial


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.refs = {sid: {a: ["base" if a == "A" else "side"] for a in arms}
                     for sid, arms in trial.ARMS.items()}
        self.plan = {"shots": {s: {"refs": deepcopy(refs), "checks": {"scene": [{"label": "hook"}], "people": []}}
                               for s, refs in self.refs.items()}}
        self.results = {"summary": "", "people": "", "scene": "", "ratings": {
            sid: dict(notes="", **{a: {"scene": [int(a == "B")], "people": []} for a in arms})
            for sid, arms in trial.ARMS.items()}}

    def test_hidden_is_not_a_pass_and_controls_do_not_enter_main_result(self):
        self.results["ratings"]["S04"]["B"]["scene"] = [None]
        self.results["ratings"]["S13"]["A"]["scene"] = [None]
        shots = trial.combine(self.plan, self.results, self.refs)["shots"]
        self.assertEqual(trial.score(shots, "scene"), dict(total=4, paired=2, A=0, B=2, points=100,
                                                               all_hits={"A": 0, "B": 3}))
        self.assertEqual(trial.score(shots, "scene", "C")["total"], 1)
        self.assertIsNone(trial.score(shots, "people")["points"])

    def test_reject_changed_inputs(self):
        self.plan["shots"]["S13"]["refs"]["B"] = ["base"]
        with self.assertRaisesRegex(ValueError, "参考图"):
            trial.combine(self.plan, self.results, self.refs)

    def test_reject_missing_or_invalid_rating(self):
        for score in ([], [0, 1], [2], [True], ["1"]):
            self.results["ratings"]["S06"]["C"]["scene"] = score
            with self.subTest(score=score), self.assertRaises(ValueError):
                trial.combine(deepcopy(self.plan), self.results, self.refs)
