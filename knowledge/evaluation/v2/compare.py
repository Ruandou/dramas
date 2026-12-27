"""真实单集试稿：按整版匿名阅读两次，评委互换顺序；不改原片。"""
import argparse
import hashlib
from pathlib import Path
import re

import yaml


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / "dramas/这间铺子只卖近路/剧本/EP01/EP01_还烫嘴！.md"
DIMENSIONS = ("台词自然", "遮名辨人", "多人博弈与悬念", "竖屏视觉信息", "动作连戏与可拍性")
NAMES = {"CHAR-001": "阿芥", "CHAR-002": "鲁七", "CHAR-003": "田酥", "CHAR-004": "石榴",
         "CHAR-GRP-01": "茶客", "CHAR-GRP-02": "收茶人"}


def parse(path):
    seg, shots = None, []
    for line in path.read_text(encoding="utf-8").splitlines():
        if m := re.match(r"^## (SEG\d\d)\b", line):
            seg = m[1]
        if not re.match(r"^\|\s*\d+\s*\|\s*[\x60]?EP01-S\d+", line):
            continue
        cols = [c.replace(chr(96), "").strip() for c in line.strip().strip("|").split("|")]
        if len(cols) != 11 or not seg:
            raise ValueError(f"镜表不全：{line}")
        _, sid, scene, cast, looks, size, sec, mode, motion, visual, sound = cols
        sound = sound.partition("⚠")[0].strip()
        speech = re.sub(r"\*\*(CHAR-(?:GRP-)?\d+)\*\*", lambda m: NAMES[m[1]], sound)
        visual = re.sub(r"[（(]PROP-[0-9-]+[）)]", "", visual)
        shots.append(((sid, seg, scene, cast, looks, int(sec), mode), f"{size} · {motion}｜{visual} {speech}"))
    if ([s[0][0] for s in shots] != [f"EP01-S{i:02d}" for i in range(1, 37)]
            or sum(s[0][5] for s in shots) != 120 or len({s[0][1] for s in shots}) != 12):
        raise ValueError("仅适用于固定的 36 镜、120 秒、12 段对照稿")
    return shots


def versions(judge):
    pair = [parse(SOURCE), parse(HERE / "revision.md")]
    # 原稿可能在生产中继续迭代，旧票只能对应本次实际匿名阅读的两份镜表。
    expected = ("abe1d88d36041e51fa25780480e172a51421ac88d5f16f3e477bb7a17ed4f5fd",
                "f1a6897c0b641a7689ca13461ea010e8158e55d5230164058844f9731b79e42f")
    if tuple(hashlib.sha256(repr(v).encode()).hexdigest() for v in pair) != expected:
        raise ValueError("匿名镜表已改变。请使用本轮原稿与试稿复核，或另开评测。")
    for a, b in zip(*pair):
        if a[0] != b[0]:
            raise ValueError(f"镜号、分段、场景、人物、形象、秒数或模式改变：{a[0]} ≠ {b[0]}")
    return pair if judge == 1 else pair[::-1]


def blind(judge):
    print("竖屏 9:16 · 120 秒，通读两份完整镜表，再按下列顺序每维独立投 A、B 或 =。")
    print("；".join(DIMENSIONS))
    print("前提：阿芥跟师傅鲁七跑腿十年，试开双门铺。田酥送饼给茶客；石榴挑茶，另有收茶人。"
          "西棚在西、炉在东，铁钩在北柱。别把描写多当作成片一定看得到。")
    for tag, ver in zip("AB", versions(judge)):
        print("\n版本 " + tag)
        for (sid, seg, _, _, _, sec, _), text in ver:
            print(f"{sid} {seg} {sec}秒｜{text}")


def report():
    versions(1)
    results = []
    for j in (1, 2):
        table = yaml.safe_load((HERE / f"judge{j}.yaml").read_text(encoding="utf-8"))
        votes = table["votes"]
        if (len(votes) != len(DIMENSIONS) or set(votes) - set("AB=")
                or len(table["reasons"]) != len(DIMENSIONS)
                or not all(isinstance(x, str) and x.strip() for x in table["reasons"])):
            raise ValueError(f"评委{j}票表或理由不完整")
        results.append([0 if v == "=" else (1 if v == ("B" if j == 1 else "A") else -1)
                        for v in votes])
    print("| 维度 | 评委 1 | 评委 2 |")
    print("|---|---|---|")
    names = {1: "试稿", -1: "原稿", 0: "平"}
    for i, dim in enumerate(DIMENSIONS):
        print(f"| {dim} | {names[results[0][i]]} | {names[results[1][i]]} |")
    flat = sum(results, [])
    print(f"\n试稿相对原稿：{flat.count(1)} 票优、{flat.count(0)} 票平、{flat.count(-1)} 票劣。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_subparsers(dest="cmd", required=True)
    cmd.add_parser("blind").add_argument("judge", type=int, choices=[1, 2])
    cmd.add_parser("report")
    args = parser.parse_args()
    if args.cmd == "blind":
        blind(args.judge)
    else:
        report()
