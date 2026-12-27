"""离线选图回归：python3 -B -m unittest script.test_view_refs。"""
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from io import StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import yaml

ROOT = Path(__file__).resolve().parents[1]
for folder in ("mcps/shared", "mcps/volc-ark/scripts", "mcps/minimax/scripts", "scripts"):
    sys.path.insert(0, str(ROOT / folder))
import ark_seedance_video
import dedup
import minimax_video
import view_refs as vr
import yaml_check


LOOK, SCENE, PROP = "CHAR-001-L02", "SCENE-001", "PROP-004-tea"


def url(stem):
    return f"https://cdn.example.org/自定义前缀/{stem}.png"


def draft(kind, number):
    item = {
        "duration_sec": 6,
        "refs": {"scene_id": SCENE},
        "assets": {
            "look_urls": {LOOK: f"{LOOK}-mesh.png"},
            "scene_urls": {SCENE: f"{SCENE}-night.png"},
            "prop_urls": {PROP: f"{PROP}.png"},
            "view_refs": {LOOK: "left" if number == 1 else "right", SCENE: "reverse", PROP: "detail"},
        },
        "api": {
            "text": "【图1】人物【图2】夜景【图3】茶担。",
            "content_roles": [
                {"file": key, "role": "reference_image", "label": f"图{i}"}
                for i, key in enumerate([LOOK, SCENE, PROP], 1)
            ],
        },
    }
    if kind == "shots":
        item.update(shot_id=f"EP01-S{number:02}", shot_no=number, mode="i2v_ref", dialogue=[])
    else:
        item.update(segment_id=f"EP01-SEG{number:02}", shot_ids=[f"EP01-S{number:02}"], speakers=[])
    return item


class ViewTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.ep = self.root / "剧本/EP01"
        self.ep.mkdir(parents=True)
        (self.root / "制片规范.md").touch()
        self.registries = {}
        for category, names in {
            "looks": [LOOK, LOOK+"-mesh", LOOK+"-v-left-mesh", LOOK+"-v-right-mesh", LOOK+"-v-back"],
            "scenes": [SCENE, SCENE+"-night", SCENE+"-night-v-reverse", SCENE+"-v-left"],
            "props": [PROP, PROP+"-v-detail"],
        }.items():
            path = self.root / "assets" / category / "cdn_urls.json"
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps({stem: {"local": f"{stem}.png", "tos_url": url(stem)}
                                        for stem in names}), encoding="utf-8")
            self.registries[category] = str(path.relative_to(self.root))

    def episode(self, kind):
        defaults = dict.fromkeys(yaml_check.DEFAULTS_FIELDS, "")
        defaults.update(ratio="9:16", resolution="720p")
        return {"episode_id": "EP01", "defaults": defaults, "voice_prompts": {},
                "image_cdn_registry": self.registries, kind: [draft(kind, 1), draft(kind, 2)]}

    def test_views(self):
        for key, category in ((LOOK, "looks"), ("CHAR-GRP-12-L01", "looks"),
                              (SCENE+"-night", "scenes"), ("PROP-005-inner", "props")):
            for i, angle in enumerate(vr.VIEWS[category]):
                self.assertEqual(vr.view_stem(key, angle), key if i == 0 else f"{key}-v-{angle}")
        for key, angle in ((LOOK, "main"), (SCENE, "front"), (PROP, "left"),
                           (SCENE+"-v-left", "right"), (LOOK+"-mesh", "back"), ("bad", "front")):
            with self.assertRaises(ValueError):
                vr.view_stem(key, angle)

    def test_sidecar_preserves_comments_and_source(self):
        text = "# SOURCE FIDELITY PROOF\n" + yaml.safe_dump(self.episode("shots"), allow_unicode=True)
        path = self.ep / "draft.yaml"
        path.write_text(text, encoding="utf-8")
        out = self.ep / "resolved.yaml"
        args = ["view_refs", "--project-root", str(self.root), "--input", str(path), "--output", str(out)]
        with patch.object(sys, "argv", args), redirect_stderr(StringIO()):
            self.assertEqual(vr.main(), 0)
            self.assertEqual(vr.main(), 1)  # 不可覆盖
            args[-1] = str(path)
            self.assertEqual(vr.main(), 1)
        self.assertEqual(path.read_text(encoding="utf-8"), text)
        rendered = out.read_text(encoding="utf-8")
        self.assertTrue(rendered.startswith("# SOURCE FIDELITY PROOF"))
        self.assertEqual(vr.resolve_yaml(rendered, self.root), rendered)
        self.assertEqual(vr.check_view_refs(yaml.safe_load(rendered)["shots"], self.root), [])
        with self.assertRaises(yaml.YAMLError):
            vr.load_episode_yaml("view_refs: {PROP-001: front, PROP-001: side}")

    def test_resolve_preserves_id_state_and_mesh_or_fails(self):
        data = self.episode("segments")
        original = deepcopy(data)
        items = vr.resolve_view_refs(data, self.root)["segments"]
        self.assertEqual(data, original)
        self.assertEqual(items[0]["assets"]["look_urls"], {LOOK: url(LOOK+"-v-left-mesh")})
        self.assertEqual(items[1]["assets"]["look_urls"], {LOOK: url(LOOK+"-v-right-mesh")})
        self.assertEqual(items[0]["assets"]["scene_urls"], {SCENE: url(SCENE+"-night-v-reverse")})
        self.assertEqual(items[0]["assets"]["prop_urls"], {PROP: url(PROP+"-v-detail")})
        self.assertNotEqual(dedup.fingerprint_segment(items[0]), dedup.fingerprint_segment(items[1]))
        for key, angle in ((SCENE, "left"), (LOOK, "back")):
            clone = deepcopy(data)
            clone["segments"][1]["assets"]["view_refs"][key] = angle
            with self.assertRaisesRegex(ValueError, "tos_url"):
                vr.resolve_view_refs(clone, self.root)  # 有日间左图/普通背图也不能跨状态或降级

    def test_bad_files_and_bindings(self):
        valid = vr.resolve_view_refs(self.episode("segments"), self.root)["segments"][0]
        for field, key, name in (("scene_urls", SCENE, "SCENE-002-night-v-reverse"),
                                 ("scene_urls", SCENE, SCENE+"-v-reverse-night"),
                                 ("prop_urls", PROP, "PROP-004-v-detail"),
                                 ("look_urls", LOOK, LOOK+"-v-right-mesh")):
            item = deepcopy(valid)
            item["assets"][field][key] = url(name)
            self.assertTrue(vr.check_view_refs([item], self.root))
        for token in ("sheet", "gallery", "board", "GRID", "contact", "four_views"):
            self.assertTrue(vr.check_view_refs([{"assets": {"prop_urls": {PROP: url(PROP+"-"+token)}}}]))
        for change in (
            lambda a: a["assets"]["view_refs"].update({"PROP-008": "front"}),
            lambda a: a["assets"]["view_refs"].update({PROP: ["front", "back"]}),
            lambda a: a["assets"]["view_refs"].pop(SCENE),
            lambda a: a["api"]["content_roles"].pop(),
            lambda a: a["api"]["content_roles"][2].update(file=SCENE),
            lambda a: a["api"]["content_roles"].extend([{}]*4),
            lambda a: a["api"].update(subjects=[]),
            lambda a: a["refs"].update(scene_id="SCENE-001-dawn"),
            lambda a: a["assets"]["look_urls"].update({LOOK: "https://wrong/" + LOOK + "-v-left-mesh.png"}),
        ):
            item = deepcopy(valid)
            change(item)
            self.assertTrue(vr.check_view_refs([item], self.root))

    def test_new_project_requires_explicit_angles_even_on_primary(self):
        spec = self.root / "制片规范.md"
        spec.write_text('asset_views: "four"  # 新项目\n', encoding="utf-8")
        item = draft("shots", 1)
        item["assets"].pop("view_refs")
        self.assertIn("缺少 assets.view_refs", vr.check_view_refs([item], self.root)[0])
        item["assets"]["view_refs"] = {SCENE: "main"}
        with self.assertRaisesRegex(ValueError, "缺少 assets.view_refs"):
            vr.resolve_view_refs({"shots": [item]}, self.root)
        item["assets"]["view_refs"].update({PROP: "front", LOOK: "front"})
        doc = vr.resolve_view_refs({"shots": [item]}, self.root)
        self.assertEqual([], vr.check_view_refs(doc["shots"], self.root))
        spec.write_text("asset_views: foru", encoding="utf-8")
        self.assertIn("asset_views", vr.check_view_refs(doc["shots"], self.root)[0])

    def test_legacy_and_partial_selection(self):
        item = draft("segments", 1)
        assets = item["assets"]
        assets.pop("view_refs")
        assets["look_urls"][LOOK] = url(LOOK+"-mesh")
        assets["prop_urls"][PROP] = url(PROP)
        assets["scene_urls"][SCENE] = url(SCENE)
        self.assertEqual(vr.check_view_refs([item], self.root), [])
        fp = dedup.fingerprint_segment(item)
        assets["view_refs"] = {SCENE: "main"}
        self.assertEqual(dedup.fingerprint_segment(item), fp)
        item["assets"]["first_frame"] = "assets/open.png"
        item["api"]["content_roles"].append({"file": "first_frame", "role": "reference_image", "label": "图4"})
        self.assertEqual(vr.check_view_refs([item], self.root), [])
        self.assertEqual(vr.resolve_view_refs({"segments": [item]}, self.root)["segments"], [item])

    def test_g5_compares_scene_state_not_angle(self):
        shots = vr.resolve_view_refs(self.episode("shots"), self.root)
        (self.ep / "EP01_shots.yaml").write_text(yaml.safe_dump(shots), encoding="utf-8")
        args = ["yaml_check", "--ep", "EP01", "--project-root", str(self.root), "--type", "both"]
        for state, expected in (("-night", 0), ("", 1)):
            doc = self.episode("segments")
            assets = doc["segments"][0]["assets"]
            assets["view_refs"][SCENE] = "main"  # 镜头为 reverse，分段为 main，允许
            assets["scene_urls"][SCENE] = f"{SCENE}{state}.png"
            resolved = vr.resolve_view_refs(doc, self.root)
            self.assertEqual(vr.check_view_refs(resolved["segments"], self.root), [])
            (self.ep / "EP01_segments.yaml").write_text(yaml.safe_dump(resolved), encoding="utf-8")
            out = StringIO()
            with patch.object(sys, "argv", args), redirect_stdout(out), self.assertRaises(SystemExit) as rc:
                yaml_check.main()
            self.assertEqual(rc.exception.code, expected, out.getvalue())
            if expected:
                self.assertIn("SCENE-001-night", out.getvalue())

    def test_scene_missing_vs_unneeded(self):
        shot = vr.resolve_view_refs(self.episode("shots"), self.root)["shots"][0]
        seg = vr.resolve_view_refs(self.episode("segments"), self.root)["segments"][0]
        for item in (seg, shot):
            item["assets"].pop("scene_urls")
            item["assets"]["view_refs"].pop(SCENE)
            roles = item["api"]["content_roles"]
            roles.pop(1)
            roles[1]["label"] = "图2"
            self.assertEqual(vr.check_view_refs([item], self.root), [])
            errors = vr.check_scene_states([shot], [seg])
            if item is seg:
                self.assertIn("SCENE-001-night", str(errors))  # 仅段丢图
            else:
                self.assertEqual(errors, [])  # 全部为无场景参考的特写

    def test_registry_project_and_partial_selection(self):
        item = vr.resolve_view_refs(self.episode("segments"), self.root)["segments"][0]
        assets = item["assets"]
        assets["view_refs"].pop(SCENE)
        stem = SCENE + "-night"
        assets["scene_urls"][SCENE] = url(stem)
        self.assertEqual(vr.check_view_refs([item], self.root), [])  # 自定义 CDN
        path = self.root / self.registries["scenes"]
        registry = json.loads(path.read_text())
        host = "https://drama-reference-images.tos-cn-beijing.volces.com"
        for folder, ok in (("scenes/别的项目", False), (f"props/{self.root.name}", False),
                           (f"scenes/{self.root.name}", True)):
            ref = f"{host}/prefix/{folder}/{stem}.png"
            assets["scene_urls"][SCENE] = registry[stem]["tos_url"] = ref
            path.write_text(json.dumps(registry))
            for views in ({LOOK: "left", PROP: "detail"}, {LOOK: "left", SCENE: "main", PROP: "detail"}):
                assets["view_refs"] = views
                self.assertEqual(not vr.check_view_refs([item], self.root), ok, folder)

    def test_structured_prompt_matches_final_request_not_empty_api_text(self):
        for kind in ("shots", "segments"):
            doc = vr.resolve_view_refs(self.episode(kind), self.root)
            item = doc[kind][0]
            item["api"].pop("text")
            item["api"]["subjects"] = [
                dict(id=k, role=r, name=k) for k, r in zip([LOOK, SCENE, PROP], ["character", "scene", "prop"])
            ]
            item["api"]["shots"] = [dict(shot_no=1, visual="她抱起茶担。", duration_sec=6)]
            other = deepcopy(item)
            other["api"]["shots"][0]["visual"] = "她放下茶担。"
            for engine in (ark_seedance_video, minimax_video):
                if engine == minimax_video:
                    body = engine._build_body(doc, item, self.root, None)
                    fp = engine._segment_fingerprint
                elif kind == "shots":
                    body = engine.build_shot_body(doc, item, self.root)
                    fp = engine._shot_fingerprint
                else:
                    body = engine.build_segment_body(doc, item, self.root)
                    fp = engine._segment_fingerprint
                self.assertIn("反打机位", body["content"][0]["text"])
                self.assertEqual(fp(item, doc, self.root), dedup.remote_fingerprint_from_task(body))
                self.assertNotEqual(fp(item, doc, self.root), fp(other, doc, self.root))

    def test_legacy_state_history_blocks_without_merging_new_states(self):
        for kind in ("shots", "segments"):
            doc = self.episode(kind)
            doc[kind] = doc[kind][:1]
            item = doc[kind][0]
            item["assets"]["view_refs"] = {LOOK: "front", SCENE: "main", PROP: "front"}
            doc = vr.resolve_view_refs(doc, self.root)
            item = doc[kind][0]
            item["assets"]["view_refs"] = {SCENE: "main"}
            legacy = deepcopy(item)
            legacy["assets"].pop("view_refs")
            other = deepcopy(item)
            other["assets"]["scene_urls"][SCENE] = url(SCENE + "-wasteland")
            path = self.ep / f"EP01_{kind}.yaml"
            path.write_text(yaml.safe_dump(doc, allow_unicode=True), encoding="utf-8")
            for engine in (ark_seedance_video, minimax_video):
                fp = engine._segment_fingerprint
                old_fp, new_fp, other_fp = [fp(d, doc) for d in (legacy, item, other)]
                self.assertEqual(len({old_fp, new_fp, other_fp}), 3)
                task = {"task_id": "existing", "status": "submitted", "params": {"fingerprint": old_fp}}
                with patch.object(dedup, "find_local_by_identity", return_value=[task]):
                    code, report = self.run_video_cli(engine, kind, path)
                    self.assertEqual(code, 1, report)
                    self.assertIn("legacy_view_conflict", str(report))
                    self.assertNotIn("dry_run", str(report))
                    task["params"]["fingerprint"] = new_fp
                    args = dict(kind="test", episode_id="EP01", identity_key="id")
                    self.assertEqual(dedup.local_lookup(self.root, fingerprint=new_fp, **args)["kind"], "submitted")
                    self.assertFalse(dedup.local_lookup(self.root, fingerprint=other_fp, **args)["matched"])
                    self.assertEqual(dedup.local_lookup(self.root, fingerprint=old_fp, **args)["kind"],
                                     "legacy_view_conflict")

    def run_video_cli(self, engine, kind, path):
        args = [engine.__name__, kind, "EP01", "--project-root", str(self.root),
                f"--{kind}-file", str(path), "--dry-run", "--no-remote"]
        out = StringIO()
        with patch.object(sys, "argv", args), redirect_stdout(out), redirect_stderr(StringIO()), \
                patch.object(engine, "create_task") as create, patch.object(engine, "http_request") as request:
            code = engine.main()
            create.assert_not_called()
            request.assert_not_called()
        return code, json.loads(out.getvalue())

    def test_gate_and_video_clis(self):
        for kind in ("shots", "segments"):
            path = self.ep / f"EP01_{kind}.yaml"
            doc = vr.resolve_view_refs(self.episode(kind), self.root)
            for valid in (True, False):
                if not valid:
                    doc[kind][1]["assets"]["view_refs"][LOOK] = "left"
                path.write_text(yaml.safe_dump(doc, allow_unicode=True), encoding="utf-8")
                args = ["yaml_check", "--ep", "EP01", "--project-root", str(self.root), "--type", kind]
                with patch.object(sys, "argv", args), redirect_stdout(StringIO()), self.assertRaises(SystemExit) as rc:
                    yaml_check.main()
                self.assertEqual(rc.exception.code, 0 if valid else 1)
                for engine in (ark_seedance_video, minimax_video):
                    with self.subTest(engine=engine.__name__, kind=kind, valid=valid):
                        code, report = self.run_video_cli(engine, kind, path)
                        if not valid:
                            self.assertEqual(code, 1)
                            self.assertIn("view_refs", str(report))
                            self.assertNotIn("dry_run", str(report))  # 第二条错图时第一条也不提交
                            continue
                        self.assertEqual(code, 0, report)
                        self.assertEqual(report["ready"], 2)
                        for result, angle in zip(report["results"], ("left", "right")):
                            refs = result["body"]["content"][1:]
                            self.assertEqual([r["image_url"]["url"] for r in refs], [
                                url(f"{LOOK}-v-{angle}-mesh"), url(SCENE+"-night-v-reverse"),
                                url(PROP+"-v-detail")])


if __name__ == "__main__":
    unittest.main()
