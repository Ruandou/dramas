"""离线验证：不读凭证、不实例化网络客户端。"""
from contextlib import redirect_stdout, redirect_stderr
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest
from unittest.mock import patch
from types import SimpleNamespace

from mcps.shared.cdn_registry import update_cdn_urls_json

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mcps/volc-ark/scripts"))
import tos_upload as tos

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mcps/gpt-image/scripts"))
import gpt_image


class RegistryTests(unittest.TestCase):
    def setUp(self):
        td = TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root = Path(td.name).resolve() / "样剧"
        self.folder = self.root / "assets/props"
        self.folder.mkdir(parents=True)
        self.reg = self.folder / "cdn_urls.json"

    def sync(self, error=None):
        class NotFound(Exception):
            status_code = 404

        def head(_bucket, key):
            if error:
                raise error
            if key.endswith("-back.png"):
                return SimpleNamespace(etag=tos.hashlib.md5(b"fixture", usedforsecurity=False).hexdigest())
            raise NotFound()

        def upload(_client, _cfg, f, _key):
            if "detail" in f.name:
                raise OSError("simulated upload failure")
            return {"size": f.stat().st_size}

        with patch.multiple(tos, get_config=lambda: {"bucket": "test", "endpoint": "test.invalid"},
                            check_credentials=lambda _: True, get_client=lambda _: SimpleNamespace(head_object=head),
                            ensure_bucket=lambda *_: True,
                            object_exists=lambda c, b, k: k.endswith("-back.png"),
                            upload_file=upload), redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return tos.cmd_sync(SimpleNamespace(project_root=self.root, bucket=None, key_prefix=None))

    def test_sync_success_skip_and_failure(self):
        for angle in ("side", "back", "detail"):
            file = self.folder / ("PROP-001-v-" + angle + ".png")
            file.write_bytes(b"fixture")
        update_cdn_urls_json(file, "https://tmp.invalid", "job", None, None, self.root)
        self.assertEqual(self.sync(), 1)
        registry = json.loads(self.reg.read_text())
        for angle in ("back", "side"):
            stem = "PROP-001-v-" + angle
            self.assertTrue(registry[stem]["tos_url"].endswith("/props/样剧/" + stem + ".png"))
        self.assertNotIn("tos_url", registry["PROP-001-v-detail"])
        self.assertEqual(registry["PROP-001-v-detail"]["task_id"], "job")

    def test_sync_without_temp_url(self):
        (self.folder / "PROP-002-v-side.png").write_bytes(b"fixture")
        self.assertEqual(self.sync(), 0)
        data = self.reg.read_bytes()
        self.assertEqual(self.sync(), 0)
        self.assertEqual(self.reg.read_bytes(), data)

    def test_no_upload_on_unknown_or_stale_remote_view(self):
        (self.folder / "PROP-001-v-back.png").write_bytes(b"changed")
        self.assertEqual(self.sync(), 1)
        self.assertFalse(self.reg.exists())
        self.assertEqual(self.sync(PermissionError("denied")), 1)
        self.assertFalse(self.reg.exists())

    def test_update_alone_cannot_repoint_or_register_unconfirmed_images(self):
        (self.root / "资产").mkdir()
        (self.root / "资产/四视图.yaml").touch()
        for stem in ["PROP-001", "PROP-001-v-side"]:
            (self.folder / (stem + ".png")).write_bytes(b"fixture")
        self.assertEqual(self.sync(), 0)
        data = self.reg.read_bytes()
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertFalse(tos._update_registry_for_project({"bucket": "different", "endpoint": "test.invalid"}, self.root))
        self.assertEqual(self.reg.read_bytes(), data)
        self.assertEqual(self.sync(PermissionError("denied")), 1)

    def test_reference_download_encodes_path_only_once(self):
        with patch.object(gpt_image.urllib.request, "urlopen") as get:
            for title in ("样", "%E6%A0%B7"):
                gpt_image._download_to_bytes("https://example.invalid/" + title + "/a%20b.png")
                self.assertEqual(get.call_args[0][0].full_url, "https://example.invalid/%E6%A0%B7/a%20b.png")

    def test_corrupt_registry_is_never_reset(self):
        self.reg.write_text("{bad")
        with self.assertRaises(ValueError):
            update_cdn_urls_json(self.folder / "PROP-001.png", "tmp", None, None, None, self.root)
        self.assertEqual(self.sync(), 1)
        self.assertEqual(self.reg.read_text(), "{bad")
