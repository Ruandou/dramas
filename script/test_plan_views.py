"""python3 -B -m unittest script.test_plan_views；只在临时目录模拟文件和登记，不调用引擎。"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import quote

import yaml

from script import plan_views as pv


class ViewPlannerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "样剧"
        (self.root / "资产").mkdir(parents=True)
        self.spec = self.root / "制片规范.md"
        self.spec.write_text('aspect_ratio: "16:9"', encoding="utf-8")
        self.look = dict(anchor="Chinese woman with a short braid",
                         views=dict(front="front clasp", left="one brass cuff", right="plain sleeve",
                                    back="braid over a red seam"))
        self.scene = dict(anchor="center of hall, 1.5 m high, main faces north",
                          views=dict(main="north steps", left="west window", right="east door",
                                     reverse='south gate marked "茶"'))
        self.prop = dict(anchor="copper clock", views=dict(front="dial", side="thin case",
                                                          back="two screws", detail="scratch on rim"))
        self.design = {"CHAR-001-L01": self.look, "CHAR-001-L02": self.look, "CHAR-GRP-01-L01": self.look,
                       "SCENE-001": self.scene, "SCENE-001-night": {"delta": "moonlight only"},
                       "PROP-001": self.prop}

    def cli(self, *args):
        return subprocess.run([sys.executable, "-B", pv.__file__, "--project-root", str(self.root), *args],
                              cwd=self.root.parent, text=True, capture_output=True)

    def source(self, *keys):
        return dict(project_root=str(self.root), items=[
            dict(id=k, output=str(pv.relative(k)), prompt="FORWARD ONLY, facing camera") for k in keys])

    def register(self, key, **overrides):
        path = self.root / pv.relative(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"offline test fixture")
        registry = path.parent / "cdn_urls.json"
        entries = json.loads(registry.read_text()) if registry.exists() else {}
        url = f"https://cdn.example/prefix/{path.parent.name}/{quote(self.root.name)}/{key}.png"
        entry = dict(local=str(pv.relative(key)), tos_url=url)
        entry.update(overrides)
        entries[key] = entry
        registry.write_text(json.dumps(entries))
        return entry["tos_url"]

    def batch(self, *keys):
        return pv.build(self.root, self.design, self.source(*keys))["items"]

    def test_reverse_dolly_is_not_a_pan(self):
        self.scene["stations"] = {"reverse": "At west door facing back east"}
        row = pv.build(self.root, self.design, ids=["SCENE-001"], plan=True)["plan"][-1]
        self.assertIn("west door facing back east", row["prompt"])
        self.assertIn("Original MAIN camera and set (map only", row["prompt"])
        self.assertGreater(row["prompt"].index("Only render this target camera"), row["prompt"].index("main faces north"))
        self.assertNotIn("Fixed optical center", row["prompt"])

    def test_size_requires_explicit_pixel_approval(self):
        for settings in (dict(size="2K"), dict(tier="standard"), dict(size="1024x1536"),
                         dict(size="2848x1600"), dict(size="1601x2848"), dict(size="2400x2848")):
            with self.assertRaisesRegex(ValueError, "size"):
                pv.image_settings("PROP-001", settings, "9:16")
        self.assertEqual(pv.image_settings("PROP-001", dict(size="1600×2848"), "9:16")["size"], "1600x2848")

    def test_no_silent_truncation(self):
        self.scene["props"] = {f"PROP-{n:03d}": dict(contact="bolted to floor", visible=["left"])
                               for n in range(1, 11)}
        with patch.object(pv, "default_engine", return_value="seedream"):
            with self.assertRaisesRegex(ValueError, "不得截断"):
                pv.build(self.root, self.design, ids=["SCENE-001"], plan=True)

    def test_no_images_design_only_and_filter(self):
        (self.root / "资产/四视图.yaml").write_text(yaml.safe_dump(dict(assets=self.design)))
        result = self.cli("--plan", "--ids", "SCENE-001-night,CHAR-001-L02")
        self.assertEqual(result.returncode, 0, result.stderr)
        report = yaml.safe_load(result.stdout)
        self.assertNotIn("items", report)
        self.assertEqual(report["summary"], dict(assets=2, total=8, missing=8, missing_main=2,
                                                 missing_views=6, ready=0, blocked=0))
        self.assertEqual(report["plan"][1]["requires"],
                         ["SCENE-001-v-left", "SCENE-001-night", "SCENE-001"])
        self.assertEqual(report["plan"][-1]["requires"],
                         ["CHAR-001-L01", "CHAR-001-L02", "CHAR-001-L01-v-back"])
        self.assertFalse((self.root / "assets").exists())
        self.assertIn("--yaml", self.cli().stderr)

    def test_real_batch_cli_and_incremental_skip(self):
        design = self.root / "design.yaml"
        design.write_text(yaml.safe_dump(dict(assets=self.design)))
        source = self.root / "batch.yaml"
        source.write_text('''ratio: 16:9
model: example-model
quality: high
items:
- id: CHAR-GRP-01-L01
  prompt_en: facing the camera
  output: assets/looks/CHAR-GRP-01-L01.png
  quality: medium
''')
        url = self.register("CHAR-GRP-01-L01", local="CHAR-GRP-01-L01.png")
        self.register("CHAR-GRP-01-L01-v-left")
        before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        proc = self.cli("--yaml", source, "--design", design)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        result = yaml.safe_load(proc.stdout)
        self.assertEqual(result["project_root"], str(self.root))
        self.assertEqual([i["id"] for i in result["items"]],
                         ["CHAR-GRP-01-L01-v-right", "CHAR-GRP-01-L01-v-back"])
        for item in result["items"]:
            self.assertEqual(item["output"], f"assets/looks/{item['id']}.png")
            self.assertEqual(item["image_urls"], [url])
            self.assertEqual((item["ratio"], item["model"], item["quality"], item["size"]),
                             ("16:9", "example-model", "medium", "2848x1600"))
            self.assertNotIn("facing the camera", item["prompt"])
            self.assertNotIn("front clasp", item["prompt"])
            self.assertIn("SAME person", item["prompt"])
        self.assertIn("no face visible", item["prompt"])
        self.assertEqual({p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}, before)
        for item in result["items"]:
            self.register(item["id"])
        self.assertEqual(self.batch("CHAR-GRP-01-L01"), [])

    def test_l02_needs_identity_main_current_main_and_same_angle(self):
        base = self.register("CHAR-001-L01")
        current = self.register("CHAR-001-L02")
        with self.assertRaisesRegex(ValueError, "CHAR-001-L01-v-left"):
            self.batch("CHAR-001-L02")
        angles = [self.register("CHAR-001-L01-v-" + v) for v in ("left", "right", "back")]
        source = self.source("CHAR-001-L02")
        source["items"][0]["image_url"] = base
        items = pv.build(self.root, self.design, source)["items"]
        self.assertEqual([i["image_urls"] for i in items], [[base, current, a] for a in angles])
        source["items"][0]["image_url"] = self.register("CHAR-002-L01")
        with self.assertRaisesRegex(ValueError, "错基准"):
            pv.build(self.root, self.design, source)

    def test_scene_variant_preserves_geometry_and_declared_contacts_only(self):
        base = self.register("SCENE-001")
        night = self.register("SCENE-001-night")
        prop = self.register("PROP-001")
        self.scene["props"] = {"PROP-001": dict(contact="ONE clock bolted to west wall", visible=["left"])}
        with self.assertRaisesRegex(ValueError, "SCENE-001-v-left"):
            self.batch("SCENE-001-night")
        angles = [self.register("SCENE-001-v-" + v) for v in ("left", "right", "reverse")]
        items = self.batch("SCENE-001-night")
        self.assertEqual(items[0]["image_urls"], [angles[0], night, base, prop])
        self.assertIn("Image 4: ONE clock bolted to west wall", items[0]["prompt"])
        self.assertEqual(items[2]["image_urls"], [angles[2], night, base])
        self.assertNotIn("bolted", items[2]["prompt"])
        self.assertIn("pan 180 degrees", items[2]["prompt"])
        self.assertEqual(items[1]["output"], "assets/scenes/SCENE-001-night-v-right.png")
        for item in items:
            for part in ("moonlight only", "north steps", "south gate", "Simplified Chinese",
                         "Fixed optical center", "no story props", "human faces"):
                self.assertIn(part, item["prompt"])
        self.design["SCENE-001-night"]["anchor"] = "second location"
        with self.assertRaisesRegex(ValueError, "delta"):
            self.batch("SCENE-001-night")

    def test_vertical_prop_and_settings(self):
        self.spec.write_text("| 画幅 | 9:16 vertical |")
        main = self.register("PROP-001")
        source = self.source("PROP-001")
        source.update(size="2160x3840", tier="4k")
        items = pv.build(self.root, self.design, source)["items"]
        self.assertEqual([i["id"] for i in items], ["PROP-001-v-side", "PROP-001-v-back", "PROP-001-v-detail"])
        for item in items:
            self.assertEqual(item["image_urls"], [main])
            self.assertEqual((item["tier"], item["size"], item["ratio"]), ("4k", "2160x3840", "9:16"))
            self.assertIn("warm neutral silk", item["prompt"])
            self.assertIn("human faces", item["prompt"])
        self.assertIn("scratch on rim", items[-1]["prompt"])
        source["ratio"] = "16:9"
        with self.assertRaisesRegex(ValueError, "ratio"):
            pv.build(self.root, self.design, source)

    def test_no_partial_output_or_unregistered_replacement(self):
        self.register("PROP-001")
        design = self.root / "design.yaml"
        design.write_text(yaml.safe_dump(dict(assets=self.design)))
        source = self.root / "batch.yaml"
        source.write_text(yaml.safe_dump(self.source("PROP-001", "SCENE-001")))
        result = self.cli("--yaml", source, "--design", design)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("SCENE-001", result.stderr)
        (self.root / "assets/props/PROP-001-v-side.png").write_bytes(b"pending")
        with self.assertRaisesRegex(ValueError, "未登记"):
            self.batch("PROP-001")
        report = pv.build(self.root, self.design, plan=True, ids=["PROP-001"])
        self.assertEqual(report["summary"]["blocked"], 1)
        self.assertEqual(report["summary"]["ready"], 1)

    def test_reject_wrong_registry(self):
        url = self.register("CHAR-001-L01")
        for invalid in (url.replace("https:", "http:"), url + "?X-Tos-Expires=600",
                        url.replace("looks", "props"), url.replace(quote(self.root.name), "other"),
                        url.replace("L01.png", "L01-mesh.png"), ""):
            with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, "tos_url"):
                self.register("CHAR-001-L01", tos_url=invalid)
                self.batch("CHAR-001-L01")
        self.register("CHAR-001-L01", local="CHAR-002-L01.png")
        with self.assertRaisesRegex(ValueError, "local"):
            self.batch("CHAR-001-L01")

    def test_reject_path_and_input_confusion(self):
        for key in ("PROP-001/../../else", "SCENE-001-night-v-left", "CHAR-001-L01-mesh", "CHAR-001"):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "非法"):
                pv.identify(key)
        bad = self.source("PROP-001")
        bad["items"][0]["output"] = "../PROP-001.png"
        with self.assertRaisesRegex(ValueError, "output"):
            pv.build(self.root, self.design, bad)
        bad["project_root"] = str(self.root.parent)
        with self.assertRaisesRegex(ValueError, "project_root"):
            pv.build(self.root, self.design, bad)
        self.register("PROP-001")
        (self.root / "assets/props/PROP-001-v-back.png").symlink_to(self.spec)
        with self.assertRaisesRegex(ValueError, "符号链接"):
            self.batch("PROP-001")

    def test_reject_missing_design_and_duplicates(self):
        with self.assertRaisesRegex(ValueError, "重复"):
            yaml.load("assets: {a: 1, a: 2}", Loader=pv.Loader)
        with self.assertRaisesRegex(ValueError, "重复"):
            self.batch("SCENE-001", "SCENE-001")
        self.scene["views"].pop("reverse")
        with self.assertRaisesRegex(ValueError, "reverse"):
            pv.build(self.root, self.design, plan=True)
        self.look["props"] = {"PROP-001": {"visible": ["left"]}}
        with self.assertRaisesRegex(ValueError, "contact"):
            pv.build(self.root, self.design, ids=["CHAR-001-L01"], plan=True)


if __name__ == "__main__":
    unittest.main()
