"""两位评委的镜像盲评。仅从本目录读 YAML，结果写到标准输出。"""

import argparse
import random
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parent
IDS = tuple(f"T{i:02d}" for i in range(1, 21))
JUDGES = (1, 2)
SEED = 20260804


def read(filename):
    return yaml.safe_load((ROOT / filename).read_text(encoding="utf-8"))


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def indexed(rows, source, fields):
    if not isinstance(rows, list):
        raise ValueError(f"{source}：应为列表")
    result = {}
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict) or set(row) != fields | {"id"}:
            raise ValueError(f"{source} 第 {i} 条：字段不符")
        key = row["id"]
        if key not in IDS or key in result:
            raise ValueError(f"{source} 第 {i} 条：题号无效或重复 {key!r}")
        result[key] = row
    missing = sorted(set(IDS) - result.keys())
    if missing:
        raise ValueError(f"{source} 缺题：{', '.join(missing)}")
    return result


def load_inputs():
    spec = read("scenes.yaml")
    dims = spec.get("dimensions") if isinstance(spec, dict) else None
    if not isinstance(dims, list) or len(dims) != 5 or not all(map(nonempty, dims)):
        raise ValueError("scenes.yaml：应有五个评审维度")
    scenes = indexed(spec.get("scenes"), "scenes.yaml", {"brief", "ratio", "budget"})
    for key, scene in scenes.items():
        budget = scene["budget"]
        if (scene["ratio"] not in ("9:16", "16:9") or not nonempty(scene["brief"])
                or not isinstance(budget, list) or not budget
                or not all(type(s) is int and s > 0 for s in budget)):
            raise ValueError(f"scenes.yaml {key}：画幅、题意或单镜秒数有误")

    versions = []
    for filename in ("baseline.yaml", "assisted.yaml"):
        rows = indexed(read(filename), filename, {"shots"})
        for key, row in rows.items():
            shots = row["shots"]
            if not isinstance(shots, list) or len(shots) != len(scenes[key]["budget"]):
                raise ValueError(f"{filename} {key}：镜数与预算不符")
            for i, shot in enumerate(shots, 1):
                if not nonempty(shot) or len(shot) > 65 or len(shot.splitlines()) != 1:
                    raise ValueError(f"{filename} {key} 第 {i} 镜：须为 1–65 字符的单行文本")
        versions.append(rows)
    return dims, scenes, versions


def left_sides():
    # 按固定题号分配；输入文件的行序不影响盲评和解盲。
    shuffled = list(IDS)
    random.Random(SEED).shuffle(shuffled)
    return {1: set(shuffled[:10]), 2: set(shuffled[10:])}


def blind(judge, dims, scenes, versions, left):
    print(f"评委 {judge}｜独立逐题评判，按以下顺序每维投一票：L 左优，R 右优，= 持平。")
    for i, dim in enumerate(dims, 1):
        print(f"{i}. {dim}")
    print("每题记录 id、五字符 votes 和具体理由 reason。每题两人都须开口，允许无台词镜；"
          "不加旁白、解说、场外设定或新角色。")
    for key in IDS if judge == 1 else reversed(IDS):
        scene = scenes[key]
        seconds = "、".join(f"{s}秒" for s in scene["budget"])
        print(f"\n{key}｜{scene['ratio']}｜依次 {seconds}｜{scene['brief']}")
        pair = reversed(versions) if key in left[judge] else versions
        for side, rows in zip(("L 左", "R 右"), pair):
            print(side)
            for i, shot in enumerate(rows[key]["shots"], 1):
                print(f"  {i}. {shot}")


def scores(judge, left):
    """统一为辅助版视角：+1 胜、0 平、-1 负。"""
    filename = f"judge{judge}.yaml"
    rows = indexed(read(filename), filename, {"votes", "reason"})
    decoded = {}
    for key, row in rows.items():
        votes = row["votes"]
        if not isinstance(votes, str) or len(votes) != 5 or set(votes) - set("LR="):
            raise ValueError(f"{filename} {key}：votes 须为五个 L、R 或 =")
        if not nonempty(row["reason"]):
            raise ValueError(f"{filename} {key}：reason 不能为空")
        sign = 1 if key in left[judge] else -1
        decoded[key] = [{"L": sign, "R": -sign, "=": 0}[v] for v in votes]
    return decoded


def tally(values):
    return "/".join(str(values.count(v)) for v in (1, 0, -1))


def direction(net):
    return (net > 0) - (net < 0)


def report(dims, left):
    first, second = (scores(j, left) for j in JUDGES)
    nets = {k: (sum(first[k]), sum(second[k])) for k in IDS}
    directions = [direction(a + b) for a, b in nets.values()]
    agree = sum(direction(a) == direction(b) for a, b in nets.values())
    print("# 独立场景盲评结果\n")
    print(f"辅助版相对基线版，20 题胜/平/负：**{tally(directions)}**。"
          f"两评委题级胜平负方向一致：**{agree}/20**（含同判平）。\n")
    print("每题两人各投五维，胜 +1、平 0、负 −1，十票等权相加，按净分正、零、负判胜、平、负。"
          "每题权重相同；各维投票仅作描述，不是独立样本。\n")
    print("## 分维度票数（胜/平/负）\n")
    print("| 维度 | 评委 1 | 评委 2 | 合并 |")
    print("|---|---:|---:|---:|")
    for i, dim in enumerate(dims):
        a, b = ([rows[k][i] for k in IDS] for rows in (first, second))
        print(f"| {dim.partition('：')[0]} | {tally(a)} | {tally(b)} | {tally(a + b)} |")

    print("\n## 逐题解盲（均按辅助版视角）\n")
    print("| 题号 | 评委 1 左侧 | 评委 1 净分 | 评委 2 左侧 | 评委 2 净分 | 胜/平/负票数 | 合计净分 | 题判 |")
    print("|---|---|---:|---|---:|---:|---:|---|")
    for k, verdict in zip(IDS, directions):
        a, b = nets[k]
        l1, l2 = ("辅助" if k in left[j] else "基线" for j in JUDGES)
        outcome = {1: "胜", 0: "平", -1: "负"}[verdict]
        print(f"| {k} | {l1} | {a:+d} | {l2} | {b:+d} | {tally(first[k] + second[k])} | {a+b:+d} | {outcome} |")


def details(scenes, versions, left):
    """把两版作品和逐题原始票放在一起，保留每位评委自己的左右标注。"""
    print("# 逐场对读｜原版与知识卡辅助版\n")
    print("先读文本，再展开票表。每位评委的左右顺序不同；票码依次对应台词自然、"
          "人声区分、戏剧张力、镜头表达、制作可行。L 左优，R 右优，= 平。\n")
    votes = {j: indexed(read(f"judge{j}.yaml"), f"评委 {j}", {"votes", "reason"})
             for j in JUDGES}
    ids = read("retrieved.yaml")["ids"]
    scores_by_judge = [scores(j, left) for j in JUDGES]
    for k in IDS:
        scene = scenes[k]
        print(f"## {k} · {scene['ratio']} · {scene['brief']}\n")
        for label, version in zip(("原版", "辅助版"), versions):
            print(f"**{label}**\n")
            for seconds, shot in zip(scene["budget"], version[k]["shots"]):
                print(f"- {seconds} 秒｜{shot}")
            print()
        net = sum(sum(r[k]) for r in scores_by_judge)
        print(f"<details><summary>查看投票、净分与候选卡</summary>\n")
        print(f"辅助版净分 {net:+d}；候选卡：{'、'.join(ids[k]) or '未命中'}（不代表全部采纳）。\n")
        for j in JUDGES:
            side = "左" if k in left[j] else "右"
            row = votes[j][k]
            print(f"- 评委 {j}（辅助在{side}，`{row['votes']}`）：{row['reason']}")
        print("\n</details>\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("blind").add_argument("judge", type=int, choices=JUDGES)
    commands.add_parser("report")
    commands.add_parser("details")
    args = parser.parse_args()
    try:
        dims, scenes, versions = load_inputs()
        left = left_sides()
        if args.command == "blind":
            blind(args.judge, dims, scenes, versions, left)
        elif args.command == "details":
            details(scenes, versions, left)
        else:
            report(dims, left)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        if args.command == "blind":
            parser.error("盲评材料缺失或格式错误，请由组织者运行 report 核对。")
        parser.error(str(exc))


if __name__ == "__main__":
    main()
