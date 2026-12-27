#!/usr/bin/env python3
"""Offline verification for the EP01 reverse-shot trial; emits a review page on stdout."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

from PIL import Image

if __package__:
    from . import director_desk as desk
else:
    import director_desk as desk

check = desk.ensure
ARMS = {"S04": "AB", "S05": "A", "S06": "ABC", "S13": "AB", "S19": "AB"}


def score(shots, field, arm="B"):
    rows = [row for shot in shots.values() if arm in shot["refs"] for row in shot["checks"][field]]
    both = [r for r in rows if None not in (r["A"], r[arm])]
    a = sum(r["A"] for r in both)
    b = sum(r[arm] for r in both)
    return {"total": len(rows), "paired": len(both), "A": a, arm: b,
            "points": round((b-a)*100 / len(both), 1) if both else None,
            "all_hits": {k: sum(r[k] == 1 for r in rows) for k in ("A", arm)}}


def combine(plan, results, refs):
    shots = plan["shots"]
    check(set(ARMS) == set(shots) == set(results["ratings"]), "镜号与方案不符")
    for sid, arms in ARMS.items():
        shot = shots[sid]
        check(set(shot["refs"]) == set(arms), f"{sid} 组别不符")
        rating = results["ratings"][sid]
        check(set(rating) == set(arms) | {"notes"}, f"{sid} 缺评语或分组有误")
        shot["notes"] = rating["notes"]
        for arm in arms:
            check(shot["refs"][arm] == refs[sid][arm], f"{sid}-{arm} 参考图路径或顺序变化")
            for name in ("people", "scene"):
                rows = shot["checks"][name]
                values = rating[arm][name]
                check(len(values) == len(rows), f"{sid}-{arm} {name} 缺打分")
                for row, value in zip(rows, values):
                    check(value is None or (type(value) is int and value in (0, 1)), f"{sid} 非法分值")
                    row[arm] = value
    return dict(shots=shots, **{k: results[k] for k in ("summary", "people", "scene")})


def build(project):
    data = desk.build(project, "EP01")
    docs = project / "docs"
    folder = docs / "EP01_正反打"
    check(not folder.is_symlink(), "对比目录不能是链接")
    refs = {}
    images = data["images"]
    for shot in data["items"]:
        sid = shot["id"]
        if sid not in ARMS:
            continue
        ids = shot["refs"]
        if sid == "S06":
            # 内置静帧工具最多 5 图，三组都把远景空篮改为同一句文字，正式稿仍保留图 6。
            check(len(ids) == 6 and ids[-1] == "PROP-004", "S06 原镜图序已变")
            ids = ids[:5]
        refs[sid] = {arm: [images[k if arm == "B" or (arm == "C" and images[k]["type"] == "scenes")
                                    else images[k]["asset"]]["src"] for k in ids] for arm in ARMS[sid]}
    plan = json.loads((folder / "方案.json").read_text(encoding="utf-8"))
    results = json.loads((folder / "复核.json").read_text(encoding="utf-8"))
    payload = combine(plan, results, refs)
    fingerprints = {}
    for sid, by_arm in refs.items():
        for arm, inputs in by_arm.items():
            output = folder / f"{sid}-{arm}.png"
            paths = [docs / src for src in inputs] + [output]
            for p in paths:
                check(p.is_file() and not p.is_symlink() and project in p.resolve().parents, f"无效的图：{p}")
                key = p.resolve().relative_to(project).as_posix()
                if key not in fingerprints:
                    with Image.open(p) as im:
                        check(im.format == "PNG" and not im.is_animated, f"非静态 PNG：{key}")
                        im.verify()
                    fingerprints[key] = hashlib.sha256(p.read_bytes()).hexdigest()
    check(len(set(fingerprints.values())) == len(fingerprints), "发现重复输入或输出图")
    check(fingerprints == results["sha256"], "样片或参考图有变化，须重新评审")
    return payload


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    root = desk.pv.assert_valid_drama_project_root(args.project_root)
    payload = build(root)
    template = Path(__file__).with_suffix(".html").read_text(encoding="utf-8")
    page = template.replace("__REVERSE_DATA__", json.dumps(payload, ensure_ascii=False,
                                                          separators=(",", ":")).replace("<", r"\u003c"))
    if args.check:
        saved = (root / "docs/EP01_正反打对比.html").read_text(encoding="utf-8")
        check(page.strip() == saved.strip(), "请重建对比页")
        for arm in "BC":
            for field in ("people", "scene"):
                print("A /", arm, field, score(payload["shots"], field, arm))
    else:
        print(page.rstrip())


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, OSError, KeyError) as exc:
        sys.exit(f"静帧复核失败：{exc}")
