"""四视图文字提示的离线回归，不调用任何平台。"""
from copy import deepcopy
from pathlib import Path
import unittest

from mcps.shared.prompt_renderer import render


class ViewPromptTests(unittest.TestCase):
    def setUp(self):
        self.api = {
            "subjects": [
                {"id": "CHAR-001-L01", "name": "小陆", "role": "character", "gender": "male"},
                {"id": "CHAR-002-L01", "name": "田娘", "role": "character", "gender": "female",
                 "file": "CHAR-002-L01", "desc": "白围腰"},
                {"id": "SCENE-001", "role": "scene", "desc": "东门有钩"},
                {"id": "PROP-001", "role": "prop"},
            ],
            "shots": [{"shot_no": 1, "duration_sec": 4, "visual": "小陆提担往东门走。",
                       "speakers": [{"subject": "小陆", "dialogue": "慢点！"},
                                    {"subject": "CHAR-002-L01", "dialogue": "等等我！"}]}],
        }
        self.views = {"CHAR-001-L01": "back", "CHAR-002-L01": "left",
                      "SCENE-001": "reverse", "PROP-001": "back"}

    def test_rear_subject_only(self):
        original = deepcopy(self.api)
        for engine in ("minimax", "seedance"):
            text = render(engine, self.api, view_refs=self.views)
            for phrase in ("后脑发型", "不回头", "白围腰；人物本人左侧面", "东门有钩；反打机位", "物件背面",
                           "慢点！", "等等我！"):
                self.assertIn(phrase, text)
            if engine == "minimax":
                self.assertNotIn("LOCK HIS FACE", text)
                self.assertIn("LOCK HER FACE", text)
                self.assertEqual(1, text.count("脸/发型/服装完全保留"))
                self.assertIn("慢点！</d>。", text)
                self.assertIn("等等我！</d>，说完闭唇。", text)
            self.assertEqual(original, self.api)

    def test_multishot_cast_and_speech_follow_shot_not_reference(self):
        self.api["shots"][0].update(visual="小陆背向镜头，独自走到门前。",
                                    speakers=[{"subject": "小陆", "dialogue": "等等。"}])
        self.api["shots"].append(dict(shot_no=2, duration_sec=4, visual="反打小陆正脸，田娘这才入画。",
                                      speakers=[dict(subject="CHAR-001-L01", dialogue="进来吧。")]))
        for engine in ("minimax", "seedance"):
            text = render(engine, self.api, view_refs=self.views)
            self.assertIn("不规定每镜出场", text)
            self.assertIn("其他镜头按分镜转身或露脸", text)
            self.assertNotIn("appears in all shots", text)
            self.assertIn("正脸", text)
            if engine == "minimax":
                self.assertEqual(4, text.count("when visible"))
                self.assertIn("进来吧。</d>，仅嘴部可见时说完闭唇。", text)
                self.assertNotIn("</d>，说完闭唇。", text)

    def test_side_camera_reprojects_main_view_and_respects_horizontal(self):
        self.api["subjects"][2]["desc"] = "茶桌在左，交货处在右。"
        self.views["SCENE-001"] = "right"
        for engine in ("minimax", "seedance"):
            text = render(engine, self.api, prompt_suffix="横屏16比9", view_refs=self.views)
            self.assertIn("主机位空间说明（非当前构图）：茶桌在左，交货处在右", text)
            self.assertIn("画面左右及遮挡以该机位参考图为准", text)
            self.assertIn("横屏16比9", text)
            self.assertNotIn("竖屏9比16", text)

    def test_exact_state_before_base_id(self):
        api = {"subjects": [{"id": "PROP-005", "role": "prop"},
                            {"id": "PROP-005-inner", "role": "prop"}],
               "shots": [{"shot_no": 1, "visual": "从PROP-005翻到PROP-005-inner。"}]}
        views = {"PROP-005": "front", "PROP-005-inner": "detail"}
        for engine, expected in [("minimax", "从<Subject 1>翻到<Subject 2>。"), ("seedance", "从图1翻到图2。")]:
            self.assertIn(expected, render(engine, api, view_refs=views))

    def test_prop_detail_and_character_side(self):
        views = {"CHAR-001-L01": "right", "PROP-001": "detail"}
        text = render("minimax", self.api, view_refs=views)
        for phrase in ("人物本人右侧面", "物件细节", "LOCK HIS FACE", "LOCK HER FACE"):
            self.assertIn(phrase, text)

    def test_cli_passes_views_to_text_and_image(self):
        from script.test_view_refs import ark_seedance_video, minimax_video

        assets = {"view_refs": self.views}
        api = deepcopy(self.api)
        api["content_roles"] = []
        for i, subject in enumerate(api["subjects"], 1):
            field = {"character": "look_urls", "scene": "scene_urls", "prop": "prop_urls"}[subject["role"]]
            key = subject["id"]
            assets.setdefault(field, {})[key] = f"https://cdn.invalid/{key}-v-{self.views[key]}.png"
            api["content_roles"].append({"file": key, "label": f"图{i}", "role": "reference_image"})
        for build in (ark_seedance_video.build_segment_content_array, ark_seedance_video.build_content_array,
                      minimax_video.build_content_array):
            content = build({"api": api, "assets": assets}, Path("."))
            self.assertIn("后脑发型", content[0]["text"])
            self.assertIn("反打机位", content[0]["text"])
            self.assertEqual(content[1]["image_url"]["url"], assets["look_urls"]["CHAR-001-L01"])
            self.assertEqual(content[3]["image_url"]["url"], assets["scene_urls"]["SCENE-001"])

    def test_primary_and_legacy(self):
        views = {key: "main" if key == "SCENE-001" else "front" for key in self.views}
        for engine in ("minimax", "seedance"):
            baseline = render(engine, self.api)
            self.assertEqual(baseline, render(engine, self.api, view_refs=views))
            self.assertEqual(baseline, render(engine, self.api, view_refs={}))
            self.assertEqual("原句", render(engine, {"text": "原句"}, view_refs=self.views))
            if engine == "minimax":
                self.assertEqual(2, baseline.count("说完闭唇。"))


if __name__ == "__main__":
    unittest.main()
