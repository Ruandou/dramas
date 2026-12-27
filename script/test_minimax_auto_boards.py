"""正式 H3 路径的离线测试：隔离临时项目、替换 HTTP，不读取凭据。"""
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
import hashlib
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mcps/minimax/scripts"))
import minimax_video as cli

LOOK = "CHAR-001-L01"
SCENE = "SCENE-001"
PROP = "PROP-003"


def url(name):
    return f"https://example.org/{name}.png"


class BoardCLI(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.folder = self.root / "剧本/EP01"
        self.folder.mkdir(parents=True)
        (self.root / "制片规范.md").touch()
        (self.root / "assets").mkdir()
        sha = hashlib.sha256(b"original").hexdigest()
        src = f"EP01_角色设定板/{LOOK}-sheet-portrait4-{sha[:12]}.jpg"
        self.image = self.root / "docs" / src
        self.image.parent.mkdir(parents=True)
        self.image.write_bytes(b"original")
        self.choice = dict(selected="G", sha256=sha, src=src)
        pairs = [(SCENE, "scene"), (LOOK, "character"), (PROP, "prop"),
                 ("first_frame", "scene"), ("last_frame", "scene")]
        self.item = dict(
            shot_id="EP01-S01", duration_sec=5, mode="i2v_ref",
            assets=dict(look_urls={LOOK: url(LOOK)}, scene_urls={SCENE: url(SCENE)},
                        prop_urls={PROP: url(PROP)}, first_frame=url("a"), last_frame=url("b")),
            api=dict(subjects=[dict(id=k, name=k, role=v) for k, v in pairs],
                     shots=[dict(shot_no=1, duration_sec=5, visual="走入房间。")],
                     content_roles=[dict(file=k, label=f"图{i}", role=k if k.endswith("frame")
                                         else "reference_image") for i, (k, _) in enumerate(pairs, 1)]))
        self.episode = dict(episode_id="EP01", defaults=dict(model="MiniMax-H3"), shots=[self.item])
        self.segments = [dict(segment_id="EP01-SEG01", shot_ids=["EP01-S01"])]
        self.routes = {"EP01-S01": {LOOK: self.choice}}
        self.http = self.replace(cli, "http_request", return_value={"task_id": "test_task"})
        self.credentials = self.replace(cli, "api_key", return_value="mock")
        self.replace(cli.engine_registry, "default_engine", return_value="minimax")
        self.replace(cli, "default_model", return_value="MiniMax-H3")
        self.replace(cli, "BASE_URL", new="https://api.minimaxi.com")
        self.replace(cli, "_board_inputs", return_value=self.routes)
        self.replace(cli.time, "sleep")

    def replace(self, target, name, **kwargs):
        p = patch.object(target, name, **kwargs)
        self.addCleanup(p.stop)
        return p.start()

    def command(self, *flags, kind="shots", code=0):
        other = ("segments" if kind == "shots" else "shots")
        rows = self.segments if kind == "shots" else [
            dict(shot_id=sid) for seg in self.episode["segments"] for sid in seg["shot_ids"]]
        (self.folder / f"EP01_{other}.yaml").write_text(json.dumps({"episode_id": "EP01", other: rows}))
        (self.folder / f"EP01_{kind}.yaml").write_text(json.dumps(self.episode))
        argv = ["cli", kind, "EP01", "--project-root", str(self.root), "--auto-boards", *flags]
        out, err = StringIO(), StringIO()
        with patch.object(sys, "argv", argv), redirect_stdout(out), redirect_stderr(err):
            self.assertEqual(cli.main(), code, out.getvalue() + err.getvalue())
        self.assertNotIn("base64", out.getvalue())
        self.assertNotIn("example.org", out.getvalue())
        return json.loads(out.getvalue())["results"][0]

    def test_payload_slots_and_dedup(self):
        original = cli._build_body(self.episode, self.item, self.root, None)
        preview = self.command("--dry-run")
        self.assertEqual(preview["boards"][0]["slot"], 2)
        self.assertEqual(self.command("--status")["fingerprint"], preview["fingerprint"])
        self.assertEqual(self.command("--check-only")["archive"], "new")
        self.http.assert_not_called()
        self.credentials.assert_not_called()
        self.assertEqual(self.command()["status"], "submitted")
        body = self.http.call_args.kwargs["body"]
        self.assertEqual(hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest(),
                         preview["fingerprint"].split(":")[0])
        self.assertIn("图2各为一人的四格", body["content"][0]["text"])
        self.assertNotIn("四格", original["content"][0]["text"])
        self.assertTrue(body["content"][2]["image_url"]["url"].startswith("data:image/jpeg;base64,"))
        for i in (1, 3, 4, 5):
            self.assertEqual(body["content"][i], original["content"][i])
        self.assertEqual(self.command()["status"], "already_submitted")
        legacy = cli._segment_fingerprint(self.item, self.episode, self.root)
        lookup = cli.dedup.local_lookup(self.root, kind=cli.KIND_MINIMAX, episode_id="EP01",
                                        fingerprint=legacy, identity_key="EP01-S01")
        self.assertTrue(lookup["matched"])
        self.item["duration_sec"] = 6
        self.assertEqual(self.command("--dry-run")["archive"], "conflict")
        self.command("--force", code=1)
        self.http.assert_called_once()

    def as_segment(self):
        self.item.update(self.segments[0])
        self.episode["segments"] = self.episode.pop("shots")
        self.routes["EP01-SEG01"] = self.routes.pop(self.item.pop("shot_id"))

    def test_segments_mesh_pinned(self):
        self.as_segment()
        self.item["assets"]["look_urls"][LOOK] = url(LOOK + "-mesh")
        self.command("--check-only", kind="segments", code=1)
        self.choice.clear()
        self.choice["pinned"] = True
        self.assertTrue(self.command("--dry-run", kind="segments")["boards"][0]["pinned"])
        self.http.assert_not_called()
        self.command(kind="segments")
        content = self.http.call_args.kwargs["body"]["content"]
        self.assertEqual(content[2]["image_url"]["url"], url(LOOK + "-mesh"))
        self.assertNotIn("四格", content[0]["text"])

    def test_explicit_direction_is_not_overridden(self):
        for folder, stem in (("looks", LOOK + "-v-left"), ("scenes", SCENE), ("props", PROP)):
            path = self.root / "assets" / folder / "cdn_urls.json"
            path.parent.mkdir()
            path.write_text(json.dumps({stem: {"tos_url": url(stem)}}))
        self.item["assets"]["view_refs"] = {LOOK: "left"}
        self.item["assets"]["look_urls"][LOOK] = url(LOOK + "-v-left")
        self.command("--force", code=1)
        self.choice.update(pinned=True, selected=None, src=None, sha256=None)
        self.assertEqual(self.command("--dry-run")["boards"][0]["view"], "left")
        self.http.assert_not_called()
        self.command()
        content = self.http.call_args.kwargs["body"]["content"]
        self.assertEqual(content[2]["image_url"]["url"], url(LOOK + "-v-left"))

    def test_h_and_i_distinct_input_and_fingerprint(self):
        fingerprints = set()
        for kind, directory, suffix in (("H", "整板实测", "direct"), ("I", "近景实测", "hybrid")):
            path = self.image.parent / directory / f"{LOOK}-{suffix}.png"
            path.parent.mkdir()
            path.write_bytes(kind.encode())
            self.choice.update(selected=kind, src=str(path.relative_to(self.root / "docs")),
                               sha256=hashlib.sha256(kind.encode()).hexdigest())
            preview = self.command("--dry-run")
            self.assertEqual(preview["boards"][0]["selected"], kind)
            fingerprints.add(preview["fingerprint"])
        self.assertEqual(len(fingerprints), 2)
        self.http.assert_not_called()

    def test_lost_response_stops_retries_even_with_force(self):
        self.http.side_effect = RuntimeError("HTTP 503 data:image/png;base64,private")
        self.command(code=1)
        self.assertEqual(self.command("--status")["archive"], "submitting")
        with patch.object(cli.dedup, "require_force_confirm", return_value=(True, "")):
            self.command("--force", code=1)
        self.http.assert_called_once()

    def test_missing_key_and_invalid_archive_never_create_placeholder(self):
        self.credentials.return_value = ""
        path = cli.archive_file(self.root, cli.KIND_MINIMAX, "EP01")
        self.command(code=1)
        self.assertFalse(path.exists())
        path.write_text("{}")
        self.credentials.return_value = "mock"
        self.command(code=1)
        self.assertEqual(path.read_text(), "{}")
        self.http.assert_not_called()

    def test_preflight_all_before_post(self):
        second = dict(deepcopy(self.item), shot_id="EP01-S02")
        self.episode["shots"].append(second)
        self.segments[0]["shot_ids"].append("EP01-S02")
        self.routes["EP01-S02"] = {LOOK: dict(self.choice, sha256="bad")}
        self.assertIn("摘要", self.command(code=1)["reason"])
        self.routes["EP01-S02"][LOOK] = self.choice
        second["api"]["content_roles"][1]["label"] = "图1"
        self.command("--force", code=1)
        self.http.assert_not_called()

    def archive(self, *tasks):
        path = cli.archive_file(self.root, cli.KIND_MINIMAX, "EP01")
        path.write_text(json.dumps({"tasks": [dict(task_id=str(i), status=status, params=params)
                                                for i, (status, params) in enumerate(tasks)]}))
        return path

    def test_previous_segment_blocks_even_one_filtered_shot(self):
        self.episode["shots"].append(dict(deepcopy(self.item), shot_id="EP01-S02"))
        self.segments[0]["shot_ids"].append("EP01-S02")
        self.archive(("succeeded", dict(segment_id="EP01-SEG01", episode="EP01")))
        for mode in ("--dry-run", "--status", "--check-only"):
            row = self.command("--shot", "EP01-S01", mode)
            self.assertEqual(row["archive"], "conflict")
            self.assertEqual(row["overlap"], ["EP01-SEG01"])
        self.command("--shot", "EP01-S01", "--force", code=1)
        self.credentials.assert_not_called()
        self.http.assert_not_called()

    def test_segment_blocks_on_any_member_even_pending(self):
        self.segments[0]["shot_ids"].append("EP01-S02")
        self.as_segment()
        for status in ("submitting", "succeeded", "submitted"):
            self.archive((status, dict(shot_id="EP01-S02")))
            row = self.command("--dry-run", kind="segments")
            self.assertEqual(row["archive"], "submitting" if status == "submitting" else "conflict")
            self.assertEqual(row["overlap"], ["EP01-S02"])
            self.command(kind="segments", code=1)
        self.http.assert_not_called()

    def test_nonoverlap_and_failed_do_not_block(self):
        self.episode["shots"].append(dict(deepcopy(self.item), shot_id="EP01-S02"))
        self.segments.append(dict(segment_id="EP01-SEG02", shot_ids=["EP01-S02"]))
        self.archive(("failed", dict(segment_id="EP01-SEG01")),
                     ("cancelled", dict(shot_id="EP01-S01")),
                     ("submitted", dict(segment_id="EP01-SEG02")),
                     ("succeeded", dict(segment_id="EP02-SEG01", episode="EP02")))
        self.assertEqual(self.command("--shot", "EP01-S01", "--dry-run")["archive"], "new")
        self.http.assert_not_called()

    def test_malformed_mapping_or_archive_never_ignored(self):
        self.segments[0]["shot_ids"].append("EP01-S01")
        self.command(code=1)
        self.segments[0]["shot_ids"].pop()
        for params in ({}, dict(segment_id="EP01-SEG99"), dict(shot_id="EP01-S01", episode="EP02"),
                       dict(segment_id="EP01-SEG01", shot_ids=["EP01-S01", "EP01-S02"])):
            self.archive(("submitted", params))
            self.command(code=1)
        self.http.assert_not_called()

    def test_new_segment_snapshot_through_lost_response_and_success(self):
        self.as_segment()
        self.http.side_effect = RuntimeError("timeout")
        self.command(kind="segments", code=1)
        path = cli.archive_file(self.root, cli.KIND_MINIMAX, "EP01")
        tasks = json.loads(path.read_text())["tasks"]
        self.assertEqual(tasks[0]["params"]["shot_ids"], ["EP01-S01"])
        self.archive(("failed", tasks[0]["params"]))
        self.http.side_effect = None
        self.command(kind="segments")
        tasks = json.loads(path.read_text())["tasks"]
        submitted, = [t for t in tasks if t["status"] == "submitted"]
        self.assertEqual(submitted["params"]["shot_ids"], ["EP01-S01"])

    def test_refuse_unsupported_engine_and_stale_or_missing_board(self):
        self.episode["defaults"]["model"] = "other"
        self.command("--status", code=1)
        self.episode["defaults"]["model"] = "MiniMax-H3"
        self.image.write_bytes(b"stale")
        self.command("--dry-run", code=1)
        self.choice["src"] = "../tmp/file.jpg"
        self.command("--check-only", code=1)
        self.http.assert_not_called()
