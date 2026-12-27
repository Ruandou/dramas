#!/usr/bin/env python3
"""默认只读预检。--drafts 新目录名：全部绑定就绪才在项目 docs 下另存双稿，不提交或放行。"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re

import yaml

if __package__:
    from . import plan_views as pv
else:
    import plan_views as pv
import view_refs as vr  # plan_views 已引入 mcps/shared


def coverage(actual, expected, label):
    missing, extra = sorted(expected - actual), sorted(actual - expected)
    if missing or extra:
        raise ValueError(f"{label} 预案不匹配：缺 {missing}，多 {extra}")


def collect(root, ep, field, selection, designs, usage, source=None):
    """沿用原稿图序和文件名中的状态；仅在内存中标注视角。"""
    if source is None:
        source = pv.read_yaml(root / "剧本" / ep / f"{ep}_{field}.yaml")
    items = source.get(field)
    if source.get("episode_id") != ep or not isinstance(items, list) or not items:
        raise ValueError(f"{field} 集号错误、格式错误或为空")
    index, uses = {}, Counter()
    for item in items:
        ident = pv.mapping(item, field).get(field[:-1] + "_id")
        prefix = "S" if field == "shots" else "SEG"
        if not isinstance(ident, str) or not re.fullmatch(ep + "-" + prefix + "[0-9]{2,}", ident) or ident in index:
            raise ValueError(f"{field} 编号非法或重复：{ident}")
        index[ident] = item
    coverage(selection.keys(), index.keys(), field)
    marked = []
    for ident, item in index.items():
        views = pv.mapping(selection[ident], ident)
        assets = pv.mapping(item.get("assets", {}), ident)
        urls = {key: val for name in vr._FIELDS.values()
                for key, val in pv.mapping(assets.get(name, {}), f"{ident}.{name}").items()}
        coverage(views.keys(), urls.keys(), ident)
        refs = pv.mapping(item.get("refs", {}), ident)
        proposed = dict(item, assets=dict(assets, view_refs=views)) if views else item
        try:
            # 复用与提交端相同的图序、上限、ID / 状态和视角校验。无 root 时绝不合成 URL。
            vr._process(proposed, None, {}, resolve=True)
            for key, view in views.items():
                stem = vr._target_stem(key, view, vr._filename(urls[key]), refs.get("scene_id"))
                base = stem.removesuffix("-mesh").partition("-v-")[0]
                pv.design_for(designs, base, *pv.identify(base))
                uses[stem] += 1
                usage.setdefault(stem, {"shots": [], "segments": []})[field].append(ident)
        except ValueError as exc:
            raise ValueError(f"{ident}: {exc}") from exc
        marked.append(proposed)
    errors = vr.check_view_refs(items, root)
    if errors:
        raise ValueError("原稿选图异常：" + "；".join(errors))
    return marked, uses


def _mark(text, field, marked):
    """只插入选角或更新旧角度对应的标量。保留原始注释、换行、对白及块/行内样式。"""
    def child(node, name):
        return next((v for k, v in node.value if k.value == name), None)

    def prepend(node, values):
        if node.value:
            at = node.value[0][0].start_mark
            join = ", " if node.flow_style else newline + " " * at.column
            changes.append((at.index, at.index, join.join(values) + join))
        else:
            at = node.end_mark.index - 1  # 空映射 {}
            changes.append((at, at, ", ".join(values)))

    newline = "\r\n" if "\r\n" in text else "\n"
    changes = []
    nodes = child(yaml.compose(text, Loader=yaml.SafeLoader), field)
    if not isinstance(nodes, yaml.SequenceNode):
        raise ValueError(f"{field} 必须显式声明，不能从合并键继承")
    for item, target in zip(nodes.value, marked):
        views = target.get("assets", {}).get("view_refs")
        if not views:
            continue
        assets = child(item, "assets")
        if not isinstance(assets, yaml.MappingNode):
            raise ValueError("不能从合并键继承 assets")
        old = child(assets, "view_refs")
        if old is None:
            prepend(assets, ["view_refs: " + json.dumps(views, ensure_ascii=False)])
            continue
        missing = []
        for key, angle in views.items():
            node = child(old, key)
            if node is None:
                missing.append(f"{key}: {angle}")
            elif node.value != angle:
                changes.append((node.start_mark.index, node.end_mark.index, angle))
        if missing:
            prepend(old, missing)
    for start, end, value in sorted(changes, reverse=True):
        text = text[:start] + value + text[end:]
    return text


def _check_frames(root, rows):
    """首尾帧不占选角名额，但不能向草稿复制缺失的本地依赖。"""
    for row in rows:
        for kind in ("first_frame", "last_frame"):
            value = row.get("assets", {}).get(kind)
            if not value or value.startswith(("https://", "http://", "data:")):
                continue
            path = root / value
            if (path.resolve() != path or root not in path.parents
                    or not path.is_file() or path.stat().st_size == 0):
                raise ValueError(f"{kind} 必须是项目内已就绪的本地关键帧：{value}")


def _save(root, name, drafts):
    """独占新目录和文件。拒绝路径、链接及重名；I/O 故障仅撤回本次新文件。"""
    if not re.fullmatch(r"[\w-][\w.-]*", name):
        raise ValueError("--drafts 只接受项目 docs 下的新目录名，不接受路径")
    docs = root / "docs"
    if docs.is_symlink() or not docs.is_dir() or docs.resolve() != docs:
        raise ValueError("缺少项目 docs 目录或目录为符号链接")
    output = docs / name
    output.mkdir(mode=0o700)
    created = []
    try:
        for filename, text in drafts.items():
            path = output / filename
            with path.open("xb") as f:
                created.append(path)
                f.write(text.encode("utf-8"))
            if path.read_bytes() != text.encode("utf-8"):
                raise OSError(f"草稿回读不一致：{filename}")
    except BaseException:
        for path in created:
            path.unlink(missing_ok=True)
        output.rmdir()
        raise
    return [str(p.relative_to(root)) for p in created]


def audit(root, ep, selection=None):
    return _run(root, ep, selection)


def _run(root, ep, selection=None, drafts=None):
    root = pv.assert_valid_drama_project_root(root)
    if not re.fullmatch(r"EP[0-9]{2,}", ep):
        raise ValueError("请指定一集，例如 EP01")
    plan = pv.read_yaml(selection or root / "docs" / f"{ep}_选图预案.yaml")
    coverage(plan.keys(), {"shots", "segments"}, ep)
    designs = pv.mapping(pv.read_yaml(root / "资产/四视图.yaml").get("assets"), "四视图设计")
    usage, texts, originals = {}, {}, {}
    for field in ("shots", "segments"):
        path = root / "剧本" / ep / f"{ep}_{field}.yaml"
        texts[field] = path.read_bytes().decode("utf-8")
        originals[field] = pv.mapping(yaml.load(texts[field], Loader=pv.Loader), path)
    shots, per_shot = collect(root, ep, "shots", pv.mapping(plan["shots"], "shots"),
                              designs, usage, originals["shots"])
    segments, per_seg = collect(root, ep, "segments", pv.mapping(plan["segments"], "segments"),
                                designs, usage, originals["segments"])
    errors = vr.check_scene_states(shots, segments)
    if errors:
        raise ValueError("；".join(errors))
    if (not all(isinstance(seg.get("shot_ids"), list) and seg["shot_ids"] for seg in segments)
            or [sid for seg in segments for sid in seg["shot_ids"]] != [s["shot_id"] for s in shots]):
        raise ValueError("segments.shot_ids 必须按原顺序覆盖全部镜头一次")

    inventory = pv.Inventory(root)
    images, states = [], {}
    for key in per_shot.keys() | per_seg.keys():
        row = dict(id=key, shots=per_shot[key], segments=per_seg[key])
        try:
            row["status"] = "ready" if inventory.lookup(key) else "missing"
        except ValueError as exc:
            row.update(status="blocked", reason=str(exc))
        states[key] = row["status"]
        images.append(row)
    images.sort(key=lambda r: (r["status"] == "ready", -r["segments"], -r["shots"], r["id"]))

    def summary(counts):
        tally = Counter(states[k] for k in counts)
        return dict(references=sum(counts.values()), distinct=len(counts),
                    ready=tally["ready"], missing=tally["missing"], blocked=tally["blocked"])

    totals = summary(per_shot + per_seg)
    report = dict(episode_id=ep, summary=dict(shots=dict(count=len(shots), **summary(per_shot)),
                segments=dict(count=len(segments), **summary(per_seg)), total=totals), images=images, usage=usage)
    if totals["ready"] != totals["distinct"]:
        return report
    marked = dict(shots=shots, segments=segments)
    resolved = vr.resolve_view_refs(marked, root)
    if drafts is not None:
        # 双稿均在内存中完成登记解析与回读，一处异常则连目录都不创建。
        if not totals["references"]:
            raise ValueError("预案没有任何选图绑定，不生成空草稿")
        outputs = {}
        for field, rows in marked.items():
            _check_frames(root, rows)
            text = _mark(texts[field], field, rows)
            expected = dict(originals[field], **{field: rows})
            if vr.load_episode_yaml(text) != expected:
                raise ValueError(f"{field} 选角插入不一致，请检查跨镜复用的 YAML 锚点")
            result = vr.resolve_yaml(text, root)
            expected[field] = resolved[field]
            if vr.load_episode_yaml(result) != expected:
                raise ValueError(f"{field} 地址或原稿内容变动，禁止输出")
            errors = vr.check_view_refs(resolved[field], root)
            if errors:
                raise ValueError("；".join(errors))
            outputs[f"{ep}_{field}.draft.yaml"] = result
        errors = vr.check_scene_states(**resolved)
        if errors:
            raise ValueError("；".join(errors))
        report["drafts"] = _save(root, drafts, outputs)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--ep", required=True, help="如 EP01")
    parser.add_argument("--selection", type=Path, help="默认 <项目>/docs/EP01_选图预案.yaml")
    parser.add_argument("--strict", action="store_true", help="缺图或登记异常时仍输出报告，返回 1")
    parser.add_argument("--drafts", metavar="NEW_DIR", help="仅在项目 docs 下新建此目录并导出两份草稿，隐含 --strict")
    args = parser.parse_args(argv)
    try:
        report = _run(args.project_root, args.ep, args.selection, args.drafts)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        parser.error(str(exc))
    print(yaml.safe_dump(report, allow_unicode=True, sort_keys=False), end="")
    totals = report["summary"]["total"]
    return int((args.strict or args.drafts is not None) and totals["distinct"] != totals["ready"])


if __name__ == "__main__":
    raise SystemExit(main())
