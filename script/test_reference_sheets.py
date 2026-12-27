"""参考图拼版：真实首集只读，异常与写入测试仅使用隔离的临时目录。"""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

from script import reference_sheets as rs


class ReferenceSheetsTests(unittest.TestCase):
    def test_first_episode_reproduces_all_outputs_without_writing(self):
        root = Path(__file__).resolve().parents[1] / "dramas/这间铺子只卖近路"
        with patch.object(Path, "mkdir", side_effect=AssertionError("只读校验不得创建目录")):
            result = rs.build(root, "EP01", check=True)
        self.assertEqual(len(result["singles"]), 7)
        sheets = {(item["asset"], item["kind"]): item for item in result["sheets"]}
        self.assertEqual(len(sheets), 22)
        self.assertEqual(sheets["CHAR-003-L01", "pair"]["views"], ["front", "back"])
        self.assertEqual(sheets["CHAR-003-L01", "pro"]["details"], ["face", "costume"])
        self.assertEqual(sheets["CHAR-003-L01", "pro"]["missing"], ["left"])
        self.assertEqual(sheets["SCENE-001", "pair"]["views"], ["main", "reverse"])
        self.assertEqual(sheets["SCENE-001", "standard"]["views"], ["main", "reverse", "left", "right"])
        self.assertEqual(sheets["SCENE-001", "standard"]["layout"], "2x2")
        self.assertNotIn(("PROP-005", "standard"), sheets)
        self.assertEqual(sheets["PROP-005-inner", "standard"]["sources"],
                         ["PROP-005-inner", "PROP-005-inner-v-detail"])
        for (asset, _), item in sheets.items():
            self.assertEqual(item["sources"], [rs.pv.view_stem(asset, v) for v in item["views"]])
            self.assertEqual(set(item["sources"]), set(item["source_sha256"]))
            w, h = item["size"]
            self.assertTrue(256 <= min(w, h) <= max(w, h) <= 5760)
            self.assertTrue(.4 <= w / h <= 2.5)
            self.assertLessEqual((root / "docs" / item["src"]).stat().st_size, 30 * 1024**2)

    def test_no_duplication_to_fill_unavailable_angles(self):
        self.assertEqual(list(rs.variants("PROP-004", ["front"])), [])
        self.assertEqual(list(rs.variants("SCENE-001", ["reverse", "main"])),
                         [("standard", ["main", "reverse"])])
        with self.assertRaisesRegex(ValueError, "缺主图"):
            list(rs.variants("CHAR-001-L01", ["left", "back"]))

    def test_landscape_and_portrait_character_sheets_keep_whole_frames(self):
        for size in ((360, 640), (640, 360)):
            first = Image.new("RGB", size, "#405461")
            first.putpixel((0, 0), (255, 255, 255))
            first.putpixel((size[0] - 1, size[1] - 1), (0, 0, 0))
            pictures = [first] * 4
            for pro in (False, True):
                sheet, _ = rs.compose(pictures, "looks", pro)
                self.assertTrue(.4 <= sheet.width / sheet.height <= 2.5)
                margin = (sheet.height - size[1]) // 2 if size[0] < size[1] else 0
                self.assertEqual(sheet.getpixel((0, margin)), (255, 255, 255))
                self.assertEqual(sheet.getpixel((size[0] - 1, size[1] - 1 + margin)), (0, 0, 0))

    def test_read_only_mode_does_not_repair_missing_or_tampered_output(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            args = (folder, "SCENE-001", "pair", Image.new("RGB", (400, 256)))
            with self.assertRaises(FileNotFoundError):
                rs.save_sheet(*args, check=True)
            result = rs.save_sheet(*args)
            self.assertEqual(result, rs.save_sheet(*args))
            path = folder.parent / result["src"]
            path.write_bytes(b"bad")
            for check in (False, True):
                with self.assertRaisesRegex(ValueError, "不覆盖"):
                    rs.save_sheet(*args, check=check)
            self.assertEqual(path.read_bytes(), b"bad")

    def test_path_guards_before_inventory_read(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            (root / "制片规范.md").touch()
            (root / "docs").mkdir()
            (root / "docs/EP01_拼版").symlink_to(root, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "符号链接"):
                rs.build(root, "EP01")
            with self.assertRaisesRegex(ValueError, "请指定一集"):
                rs.build(root, "../EP01")


if __name__ == "__main__":
    unittest.main()
