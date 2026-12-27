"""新题竖屏双采样；评委看相反顺序，固定配对，不重抽。"""
from pathlib import Path
import argparse
import hashlib
import random
import sys
import yaml

HERE = Path(__file__).resolve().parent
DIMS = ("台词自然", "遮名辨人", "戏剧变化", "竖屏表达", "可拍与连戏")


def read(name):
    return yaml.safe_load((HERE / (name + ".yaml")).read_text(encoding="utf-8"))


def pairs():
    cases = {x["id"]: x["brief"] for x in read("vertical")["scenes"]}
    if list(cases) != [f"N{i}" for i in range(1, 7)]:
        raise ValueError("题目变动")
    result = []
    for n in (1, 2):
        plain, plus = read(f"plain{n}"), read(f"plus{n}")
        for rows in (plain, plus):
            if [r["id"] for r in rows] != list(cases):
                raise ValueError("题号或顺序异常")
            for row in rows:
                lines = row["shots"]
                if (not isinstance(lines, list) or len(lines) != 3 or
                        not all(isinstance(s, str) and 0 < len(s.strip()) <= 60 for s in lines)):
                    raise ValueError(row)
        for a, b in zip(plain, plus):
            k = a["id"]
            result.append((k, cases[k], a["shots"], b["shots"], n))
    random.Random(8541).shuffle(result)
    if hashlib.sha256(repr(result).encode()).hexdigest() != "ba6630f23817a4c277b6f47d47197c8815ecc9c07594f699d4e08c49a3ba80e4":
        raise ValueError("匿名题面或配对已变化，旧评委票不可复用")
    return result


def plus_on_left(i, judge):
    return (i + judge) % 2 == 0


def blind(judge):
    print("竖屏。4 + 4 + 4 秒，不加人、旁白或镜头。每场至少两人开口。按以下五维投 A、B 或平手 =：")
    print("；".join(DIMS))
    rows = list(enumerate(pairs(), 1))
    for i, (_, brief, a, b, _) in rows[::1 if judge == 1 else -1]:
        if plus_on_left(i, judge):
            a, b = b, a
        print(f"\nQ{i:02} {brief}")
        print("A", *a, sep="\n")
        print("B", *b, sep="\n")


def report():
    rows = pairs()
    scores = {}
    for j in (1, 2):
        votes = read(f"votes{j}")
        expected = {f"Q{i:02}" for i in range(1, 13)}
        if len(votes) != 12 or {v["id"] for v in votes} != expected:
            raise ValueError("题号重复或缺票")
        for v in votes:
            i = int(v["id"][1:])
            code = v["votes"]
            if len(code) != 5 or set(code) - set("AB=") or not v["reason"].strip():
                raise ValueError(v)
            positive = "A" if plus_on_left(i, j) else "B"
            scores[j, i] = [0 if x == "=" else 1 if x == positive else -1 for x in code]
    totals = []
    print("| 题目 | 取样 1（配对 / 净票） | 取样 2 | 合计 |")
    print("|---|---|---|---|")
    for n in range(1, 7):
        match = [i for i, row in enumerate(rows, 1) if row[0] == f"N{n}"]
        match.sort(key=lambda i: rows[i-1][4])
        votes = [sum(scores[1, i] + scores[2, i]) for i in match]
        totals.extend(votes)
        cells = [f"Q{i:02} / {v:+}" for i, v in zip(match, votes)]
        print(f"| N{n} | {cells[0]} | {cells[1]} | {sum(votes):+} |")
    for name, values in [("按配对", totals), ("按题合并", [sum(totals[k:k+2]) for k in range(0, 12, 2)])]:
        print(name, "胜 / 平 / 负", sum(x > 0 for x in values), values.count(0), sum(x < 0 for x in values))
    for d, name in enumerate(DIMS):
        values = [s[d] for s in scores.values()]
        print(name, "胜 / 平 / 负", *(values.count(x) for x in (1, 0, -1)))


def recall():
    sys.path.insert(0, str(HERE.parents[2] / "script"))
    from knowledge import Library
    lib = Library()
    for r in read("vertical")["scenes"]:
        cards = lib.lookup("scene-writer", r["query"], "9:16", r["cast"])
        print(r["id"], *[c["id"] for c in cards])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("blind").add_argument("judge", type=int, choices=[1, 2])
    sub.add_parser("report")
    sub.add_parser("recall")
    args = parser.parse_args()
    if args.action == "blind":
        blind(args.judge)
    elif args.action == "report":
        report()
    else:
        recall()
