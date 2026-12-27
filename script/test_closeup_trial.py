"""阿芥近景 G1/H1/I1：真实项目只预演；提交保护仅用临时样剧，阻断所有网络调用。"""
from argparse import Namespace
from contextlib import ExitStack, redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "mcps/minimax/scripts"))
import minimax_video as cli
import sheet_trials as trial


class CloseupTrial(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.root = Path(stack.enter_context(tempfile.TemporaryDirectory())).resolve() / "样剧"
        self.docs = self.root / "docs"
        self.base = self.docs / "EP01_角色设定板/近景实测"
        self.base.mkdir(parents=True)
        (self.root / "制片规范.md").touch()
        for parent in (self.docs / "EP01_拼版", self.base.parent):
            parent.mkdir(exist_ok=True)
            (parent / "manifest.json").touch()
        for obj, name in [(cli, "http_request"), (cli, "create_task"), (cli, "get_task"),
                          (cli, "cmd_download"), (cli.requests.Session, "request")]:
            stack.enter_context(patch.object(obj, name, side_effect=AssertionError(f"离线测试禁止 {name}")))
        stack.enter_context(patch.object(cli, "default_model", return_value=cli.DEFAULT_MODEL))
        stack.enter_context(patch.object(cli.engine_registry, "default_engine", return_value="minimax"))
        stack.enter_context(patch.object(cli, "BASE_URL", "https://metaso.cn/api/minimax"))
        stack.enter_context(patch.object(cli, "api_key", return_value="offline"))
        self.price = stack.enter_context(patch.object(cli, "sheet_trial_quote", return_value=(80, 40)))

    def run_cli(self, shot, sample, *, ep="EP01", root=None, submit=False, collect=False, quote=False):
        if root is not None:
            self.assertFalse(submit or collect or quote, "真实项目只读预演")
        args = Namespace(project_root=root or self.root, episode=ep, segment=shot, sample=sample,
                         submit=submit, collect=collect, quote=quote)
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cli.cmd_sheet_trial(args)
        return code, out.getvalue(), err.getvalue()

    def test_real_dry_runs_change_ajie_only(self):
        root = ROOT / "dramas/这间铺子只卖近路"
        portraits = root / "docs/EP01_角色设定板"
        if not (portraits / "整板实测/样板记录.json").is_file():
            self.skipTest("未安装整板实测样片")
        boards = {r["asset"]: r["src"] for r in json.loads((portraits / "manifest.json").read_text())["boards"]}
        for shot, sec, scene, props, dialogue in [
            ("S10", 4, "reverse", ["PROP-004"], "师傅，您这篮还给他垫了块干净布？"),
            ("S36", 5, "right", ["PROP-005-inner", "PROP-001"], "这一趟我能划。这十二个，你指给我，划谁？"),
        ]:
            with self.subTest(shot=shot), patch.object(Path, "mkdir", side_effect=AssertionError("不得写入")):
                plan = trial.prepare_closeup(root, "EP01", shot)
                self.assertEqual((plan["episode"], plan["segment"]), ("EP01", shot))
                self.assertEqual(plan["keys"], ["CHAR-001-L01", "CHAR-002-L01", "SCENE-001"] + props)
                self.assertEqual((plan["model"], plan["resolution"], plan["ratio"], plan["duration"]),
                                 ("MiniMax-H3", "768P", "9:16", sec))
                self.assertIs(plan["generate_audio"], True)
                self.assertIn(dialogue, plan["prompt"])
                g, h = plan["variants"]
                self.assertEqual((g["id"], h["id"]), ("G", "H"))
                self.assertEqual(g["refs"][0], boards["CHAR-001-L01"])
                self.assertEqual(h["refs"][0], "EP01_角色设定板/整板实测/CHAR-001-L01-direct.png")
                self.assertEqual(g["refs"][1], boards["CHAR-002-L01"])
                self.assertTrue(g["refs"][2].endswith(f"SCENE-001-v-{scene}.png"))
                self.assertEqual([Path(p).stem for p in g["refs"][3:]], props)
                self.assertEqual(g["refs"][1:], h["refs"][1:])
                self.assertEqual(g["hashes"][1:], h["hashes"][1:])
                bodies = [trial.body_for(root, plan, v) for v in ("G", "H")]
                self.assertEqual([i for i, (a, b) in enumerate(zip(*(b["content"] for b in bodies))) if a != b], [1])
                for label, body in zip(("G1", "H1"), bodies):
                    self.assertEqual([c["role"] for c in body["content"][1:]], ["reference_image"] * len(plan["keys"]))
                    # 每镜只重排一次所有角色大图，CLI 校验使用刚刚真实算出的同一份计划。
                    with patch.object(trial, "prepare_closeup", return_value=plan) as prepare:
                        code, out, err = self.run_cli(shot, label, root=root)
                        prepare.assert_called_once_with(root, "EP01", shot)
                    self.assertEqual(code, 0, err)
                    result = json.loads(out)
                    self.assertEqual((result["sample"], result["pictures"], result["duration"], result["dry_run"]),
                                     (label, len(plan["keys"]), sec, True))
                    self.assertEqual(result["fingerprint"], trial.digest(json.dumps(body, sort_keys=True).encode()))
        self.price.assert_not_called()

    def test_rejects_text_only_board_or_duplicate_asset_even_before_decoding(self):
        root = ROOT / "dramas/这间铺子只卖近路"
        if not (root / "剧本/EP01/EP01_shots.yaml").is_file():
            self.skipTest("未安装首集单镜稿")
        boards = []
        for n in (1, 2):
            key = f"CHAR-00{n}-L01"
            sha = str(n) * 64
            boards.append(dict(asset=key, kind="portrait4", views=["face", "front", "left", "back"],
                               src=f"EP01_角色设定板/{key}-sheet-portrait4-{sha[:12]}.jpg", sha256=sha))
        stock = {stem: dict(src=f"{stem}.png", digest=trial.digest(stem.encode()))
                 for stem in ("SCENE-001-v-reverse", "PROP-004")}
        key = boards[0]["asset"]
        anchor = dict(src=f"EP01_角色设定板/整板实测/{key}-direct.png", sha256="a"*64)
        for row, message in [
            (dict(text=anchor), "禁止纯卡"),
            (dict(anchor=anchor, text=anchor), "禁止纯卡"),
            (dict(anchor=dict(anchor, src="../other.png")), "禁止纯卡"),
            (dict(anchor=dict(anchor, sha256=boards[0]["sha256"])), "重复"),
        ]:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                trial.prepare_closeup(root, "EP01", "S10", boards=boards, stock=stock,
                                      strategy=[dict(asset=key, **row)])

    def fake_plan(self, shot="S10"):
        keys = ["CHAR-001-L01", "CHAR-002-L01", "SCENE-001"]
        keys.extend(["PROP-004"] if shot == "S10" else ["PROP-005-inner", "PROP-001"])
        variants = []
        for group in ("G", "H"):
            refs = [f"{group}-CHAR-001.jpg"] + [k + ".png" for k in keys[1:]]
            for ref in refs:
                (self.docs / ref).write_bytes(ref.encode())
            variants.append(dict(id=group, refs=refs, hashes=[trial.digest(x.encode()) for x in refs]))
        return dict(episode="EP01", segment=shot, keys=keys, variants=variants,
                    duration=4 if shot == "S10" else 5, model="MiniMax-H3", generate_audio=True,
                    resolution="768P", ratio="9:16", prompt="近景对照试片")

    def test_rejects_unknown_shot_sample_and_linked_folder(self):
        for ep, shot in (("EP01", "../S10"), ("EP01", "S10/.."), ("EP01", "S11"), ("EP02", "S36"),
                         ("EP01", "SEG02"), ("EP01", "S010")):
            with self.assertRaises(ValueError):
                trial.closeup_folder_for(self.root, ep, shot)
        for shot in ("S10", "S36"):
            self.assertEqual(trial.closeup_folder_for(self.root, "EP01", shot), self.base / shot)
            with patch.object(trial, "prepare_closeup", side_effect=AssertionError("非法请求不应读取图像")):
                for sample in ("A1", "F1", "G0", "G2", "H2", "H11", "../H1", "I2", "I0", "../I1"):
                    self.assertNotEqual(self.run_cli(shot, sample, quote=True)[0], 0)
                    self.assertNotEqual(self.run_cli(shot, sample, collect=True)[0], 0)
        (self.base / "S10").symlink_to(self.docs, target_is_directory=True)
        with self.assertRaises(ValueError):
            trial.closeup_folder_for(self.root, "EP01", "S10")
        self.price.assert_not_called()

    def test_hybrid_scope_and_frozen_plan_are_isolated(self):
        import character_boards
        self.assertNotEqual(self.run_cli("SEG02", "I1", quote=True)[0], 0)
        self.assertNotEqual(self.run_cli("S36", "I1", ep="EP02", quote=True)[0], 0)
        folder = self.base / "S10"
        folder.mkdir()
        old = self.fake_plan()
        raw = json.dumps(old).encode()
        (folder / "plan.json").write_bytes(raw)
        src = "I-CHAR-001.png"
        (self.docs / src).write_bytes(src.encode())
        hybrid = dict(asset=old["keys"][0], src=src, sha256=trial.digest(src.encode()),
                      sources=[dict(sha256=old["variants"][1]["hashes"][0])])
        with patch.object(trial, "prepare_closeup", return_value=old), \
                patch.object(character_boards, "hybrid", return_value=hybrid), \
                patch.object(character_boards, "load_boards", return_value=[]), \
                patch("board_strategy.load_strategy", return_value=[]):
            plan = trial.prepare_hybrid(self.root, "EP01", "S10")
            i = trial.body_for(self.root, plan, "I")
            h = trial.body_for(self.root, old, "H")
            self.assertNotEqual(i["content"][1], h["content"][1])
            i["content"][1] = h["content"][1]
            self.assertEqual(i, h)
            self.assertIn("余额", self.run_cli("S10", "I1", submit=True)[2])
            self.price.assert_called_once()
            self.assertEqual((folder / "plan.json").read_bytes(), raw)
            self.assertFalse((folder / "plan-I.json").exists())
            (folder / "plan-I.json").write_text("{}")
            self.assertIn("变更", self.run_cli("S10", "I1", submit=True)[2])
            self.assertEqual(self.run_cli("S10", "H1")[0], 0)
            old["prompt"] += "!"
            self.assertIn("基线变化", self.run_cli("S10", "I1")[2])

    def test_no_credit_duplicate_and_existing_file_stop_before_creation(self):
        folder = self.base / "S10"
        with patch.object(trial, "prepare_closeup", return_value=self.fake_plan()):
            code, out, err = self.run_cli("S10", "H1", quote=True)
            self.assertEqual(code, 0, err)
            self.assertIn("未建单", out)
            self.price.assert_called_once()
            self.assertFalse(folder.exists())
            self.price.reset_mock()
            with patch.object(cli.dedup, "find_local_by_identity", return_value=[{"status": "submitted"}]):
                self.assertIn("禁止重投", self.run_cli("S10", "G1", submit=True)[2])
                self.price.assert_not_called()
            self.assertIn("余额", self.run_cli("S10", "G1", submit=True)[2])
            self.price.assert_called_once()
            self.assertFalse((folder / "plan.json").exists())
            self.assertFalse((folder / "assets/tasks_minimax_video.json").exists())
            (folder / "G1.mp4").touch()
            self.assertIn("禁止重投", self.run_cli("S10", "G1", submit=True)[2])
            self.price.assert_called_once()

    def test_frozen_pair_rejects_changes_even_to_other_group(self):
        folder = self.base / "S36"
        folder.mkdir()
        plan = self.fake_plan("S36")
        frozen = folder / "plan.json"
        before = json.dumps(plan)
        frozen.write_text(before, encoding="utf-8")
        plan["variants"][1]["hashes"][0] = "0" * 64  # 仅改 H；G1 同样必须停。
        self.price.return_value = (80, 100)
        with patch.object(trial, "prepare_closeup", return_value=plan):
            self.assertIn("变更", self.run_cli("S36", "G1", submit=True)[2])
        self.assertEqual(frozen.read_text(encoding="utf-8"), before)

    def test_collection_never_searches_other_shot_or_segment_archive(self):
        with patch.object(cli.dedup, "find_local_by_identity", return_value=[]) as lookup:
            for shot in ("S10", "S36"):
                for sample in ("G1", "H1", "I1"):
                    self.assertIn("无唯一已建任务", self.run_cli(shot, sample, collect=True)[2])
                    lookup.assert_called_once_with(self.base / shot, kind=cli.KIND_MINIMAX, episode_id="EP01",
                                                   identity_key=f"EP01-{shot}-{sample}")
                    lookup.reset_mock()
        self.price.assert_not_called()
