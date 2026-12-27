#!/usr/bin/env python3
"""短剧创作知识卡：默认 v2，离线只读；v1 可重放首轮检索。"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
RATIOS = ("any", "9:16", "16:9")
FIELDS = set("id title tags ratio when do avoid example check source locator".split())
V1_ROLES = {"story-architect": ["S"], "scene-writer": ["SL", "DE"],
            "script-reviewer": ["F", "SLDE"]}
ROLES = {"story-architect": ["S"], "scene-writer": ["SLPM", "DEV"],
         "script-reviewer": ["F", "SLPMDEV"]}

# 只处理紧邻触发词的常见否定，不能替代作者对主语、知情范围和真实意图的判断。
NEGATION = re.compile(
    r"(?:并非|不是|不|别|未|没|无需|避免|禁止|拒不)"
    r"(?:想要|打算|想|能|愿|该|应|要|再|会|有|准|许)?"
    r"(?:直接|当场|立刻|马上|提前|公开|主动|明确|正面|急着|急于|让|对方|他|她)*\s*$"
)


class Loader(yaml.SafeLoader):
    """不要让重复的键静默覆盖原始出处或字段。"""

    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep)
        if len(result) != len(node.value):
            raise ValueError(f"重复的 YAML 键：{node.start_mark}")
        return result


def read(path):
    with path.open(encoding="utf-8") as stream:
        return yaml.load(stream, Loader=Loader)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


class Library:
    def __init__(self, root=ROOT, version=2):
        require(version in (1, 2), "知识库版本只支持 1 或 2")
        self.version = version
        base = root / "knowledge"
        index = read(base / "index.yaml")
        self.sources = {}
        self.categories = dict(index["categories"])
        self.aliases = dict(index["aliases"])
        self.roles = index["roles"]
        self.policy = {}
        self.cards = {}
        require(index["version"] == 1 and self.roles == V1_ROLES, "v1 版本或角色配额不一致")
        require({k: v["count"] for k, v in self.categories.items()}
                == dict(S=20, L=25, D=30, E=15, F=10), "v1 分类或数量与约定不符")
        if version == 2:
            self.policy = read(base / "index-v2.yaml")
            self.roles = self.policy["roles"]
            require(self.policy["version"] == 2 and self.roles == ROLES, "v2 版本或角色配额不一致")
            extra = self.policy["categories"]
            require({k: v["count"] for k, v in extra.items()} == dict(V=6, P=6, M=6),
                    "v2 分类或数量与约定不符")
            self.categories.update(extra)
            self.aliases.update(self.policy["aliases"])
        for code, ref in read(base / "sources.yaml").items():
            require(ref.get("since", 1) in (1, 2), f"{code} 来源版本无效")
            if ref.get("since", 1) > version:
                continue
            self.sources[code] = ref
            require(nonempty(ref["title"]) and nonempty(ref["use"]), f"{code} 缺少来源说明")
            if "path" in ref:
                path = (root / ref["path"]).resolve()
                require(root.resolve() in path.parents and path.is_file(), f"{code} 本地来源不存在")
            else:
                require(ref["url"].startswith("https://"), f"{code} 缺少来源网址")

        tags = set()
        for prefix, info in self.categories.items():
            path = (base / info["path"]).resolve()
            require(path.parent.parent == base.resolve() and path.name == "cards.yaml"
                    and path.parent.name != "evaluation", f"非法卡片路径：{path}")
            rows = read(path)
            require(isinstance(rows, list) and len(rows) == info["count"], f"{prefix} 数量不符")
            for n, card in enumerate(rows, 1):
                cid = f"{prefix}{n:02d}"
                require(set(card) == FIELDS and card["id"] == cid, f"{cid} 编号或字段错误")
                require(all(nonempty(card[k]) for k in FIELDS - {"tags"}), f"{cid} 空字段")
                terms = card["tags"]
                require(isinstance(terms, list) and 4 <= len(terms) <= 7
                        and all(nonempty(t) and 2 <= len(t) <= 10 for t in terms)
                        and len(set(terms)) == len(terms), f"{cid} 标签无效")
                require(card["ratio"] in RATIOS, f"{cid} 非法画幅")
                if prefix in "VPM":
                    require(card["ratio"] == ("9:16" if prefix == "V" else "any"),
                            f"{cid} 专项卡画幅错误")
                require(card["source"] in self.sources, f"{cid} 未登记来源")
                self.cards[cid] = card
                tags.update(terms)
        for field in ("title", "do", "example"):
            counts = Counter(c[field] for c in self.cards.values())
            require(max(counts.values()) == 1, f"{field} 重复：{counts.most_common(1)}")
        for tag, terms in self.aliases.items():
            require(tag in tags and isinstance(terms, list) and terms and all(map(nonempty, terms)),
                    f"近义词无效：{tag}")
        self.words = tags.union(*self.aliases.values())
        self.min_cast = {}
        if version == 2:
            for n, ids in self.policy["min_cast"].items():
                require(n in (2, 3) and isinstance(ids, list) and ids, "人数下限无效")
                for cid in ids:
                    require(cid in self.cards and cid not in self.min_cast, f"{cid} 人数约束无效")
                    self.min_cast[cid] = n
            require(set(self.policy["context_only"]) <= self.words, "上下文词未登记")
            require(set(self.policy["voice_focus"]) <= tags, "口吻提示词未登记")
            for cid, cues in self.policy["requires"].items():
                require(cid in self.cards and cues and set(cues) <= set(self.cards[cid]["tags"]),
                        f"{cid} 意图条件无效")
            for rule in self.policy["conflicts"]:
                require(rule["cues"] and set(rule["cues"]) <= tags
                        and rule["exclude"] and set(rule["exclude"]) <= self.cards.keys(),
                        "意图冲突规则无效")

    def lookup(self, role, query, ratio="any", cast_size=None):
        """每个槽独立竞选；不从示例、反例或来源反推关键词。"""
        if cast_size is not None:
            require(self.version == 2, "--cast-size 仅适用于 v2")
            require(type(cast_size) is int and cast_size > 0, "--cast-size 必须是正整数")
        words = {w for w in self.words if w in query}
        if self.version == 2:
            words.difference_update(self.policy["context_only"])
            words = {w for w in words if any(not NEGATION.search(query[:m.start()])
                                            for m in re.finditer(re.escape(w), query))}
        expanded = {t for t, synonyms in self.aliases.items() if words.intersection(synonyms)}
        expanded.difference_update(self.policy.get("context_only", ()))
        cues = words | expanded
        excluded = {cid for rule in self.policy.get("conflicts", ())
                    if cues.intersection(rule["cues"]) for cid in rule["exclude"]}
        hits = []
        for slot in self.roles[role]:
            candidates = []
            for cid, card in self.cards.items():
                if cid[0] not in slot or card["ratio"] not in ("any", ratio):
                    continue
                if cid in excluded or self.min_cast.get(cid, 1) > (cast_size or 2):
                    continue
                required = self.policy.get("requires", {}).get(cid)
                if required and not cues.intersection(required):
                    continue
                direct = [t for t in card["tags"] if t in words]
                indirect = [t for t in card["tags"] if t in expanded and t not in direct]
                if not direct and not indirect:
                    continue
                score = sum(2 + len(t) for t in direct) + 2 * len(indirect)
                voice = cid[0] == "P" and not cues.isdisjoint(self.policy["voice_focus"])
                # 明确要求口吻时先选画像卡；其余同分优先对应画幅，再按稳定编号。
                candidates.append((not voice, -score, card["ratio"] == "any", cid, direct, indirect))
            if candidates:
                _, _, _, cid, direct, indirect = min(candidates)
                hits.append(dict(self.cards[cid], matched=direct, expanded=indirect))
        return hits


def render(cards):
    if not cards:
        return "没有匹配的知识卡；按原流程继续。"
    lines = []
    for c in cards:
        matched = c.get("matched", []) + ["≈" + t for t in c.get("expanded", [])]
        lines.append(f"{c['id']} {c['title']} [{c['ratio']}] {' / '.join(matched)}")
        for key, name in (("when", "适用"), ("do", "做法"), ("avoid", "边界"),
                          ("example", "另拟示例"), ("check", "验证")):
            lines.append(f"  {name}：{c[key]}")
        lines.append(f"  来源：{c['source']} · {c['locator']}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true", help="校验全库及本地来源")
    action.add_argument("--id", help="按编号查阅原卡")
    action.add_argument("--role", choices=ROLES)
    parser.add_argument("--version", type=int, choices=(1, 2), default=2, help="默认 2；1 重放旧库与旧算法")
    parser.add_argument("--ratio", choices=RATIOS, default="any", help="未知画幅仅召回通用卡")
    parser.add_argument("--cast-size", type=int, metavar="N",
                        help="v2 检索：本场实际参与人数（正整数，含沉默者，非单段说话人数）；未知不推三人卡")
    parser.add_argument("--query", help="当前场景的目标、冲突、动作、创作难点")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if bool(args.role) != nonempty(args.query):
        parser.error("--role 和非空 --query 必须一起提供")
    if args.cast_size is not None and (not args.role or args.version != 2 or args.cast_size < 1):
        parser.error("--cast-size 只用于 v2 的 --role 检索，须为正整数")
    try:
        lib = Library(version=args.version)
        if args.check:
            counts = Counter(c[0] for c in lib.cards)
            result = {"cards": len(lib.cards), "sources": len(lib.sources), "categories": counts}
        elif args.id:
            if args.id not in lib.cards:
                parser.error(f"没有知识卡 {args.id}")
            result = [lib.cards[args.id]]
        else:
            result = lib.lookup(args.role, args.query, args.ratio, args.cast_size)
        print(json.dumps(result, ensure_ascii=False) if args.json or args.check else render(result))
    except (OSError, ValueError, yaml.YAMLError, KeyError, TypeError, AttributeError) as exc:
        print(f"知识库校验失败：{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
