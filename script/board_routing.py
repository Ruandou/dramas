#!/usr/bin/env python3
"""从本集正式分镜和已核验库存编排角色板。不写 YAML，不上传，不触发生成。"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import subprocess

import yaml

if __package__:
    from . import board_strategy as bs
else:
    import board_strategy as bs
import view_refs as vr

pv, boards, require = bs.pv, bs.boards, bs.require
ORDER, choose = bs.ORDER, bs.choose
CLOSE = {"近景", "近特写", "特写", "大特写", "面部特写"}
NAMES = {"G": "独立分图", "H": "有锚整板", "I": "混合板"}
MISSING = {"G": "核对独立特写、正面、指定侧面和背面", "H": "核对定装与有锚整板",
           "I": "核对有锚整板、独立特写和混合板拼版"}


def select(asset, target, reason, available):
    """同一形象只用目标或更高规格。没有任何路径可用时显式阻断。"""
    selected = next((g for g in ORDER[ORDER.index(target):] if available.get(g)), None)
    state = "blocked" if not selected else "ready" if selected == target else "reuse"
    detail = (f"缺 {target}，{MISSING[target]}" if not selected else
              f"缺 {target}，复用现有 {selected}" if state == "reuse" else f"{target} · {NAMES[target]}")
    item = available.get(selected, {})
    return dict(asset=asset, target=target, selected=selected, state=state, reason=reason,
                detail=detail, src=item.get("src"), sha256=item.get("sha256"))


def inventory(root, ep, rows, portraits):
    stock = {row["asset"]: {} for row in rows}
    for row in rows:
        if row.get("anchor"):
            stock[row["asset"]]["H"] = row["anchor"]
    by_id = {r["asset"]: r for r in rows}
    for card in portraits:
        k = card["asset"]
        require(k in stock and card["views"] == ["face", "front", by_id[k]["side"], "back"]
                and "G" not in stock[k], f"{k} G 形象重复或侧别不符")
        stock[k]["G"] = card
    for key, mixed in boards.load_hybrids(root, ep, rows).items():
        require(key in stock and "H" in stock[key], f"{key} 混合板未绑定有锚整板")
        stock[key]["I"] = mixed
    # 样板验收说明不是授权清单。仅放入本集按文件摘要逐板登记的版本。
    for k, available in stock.items():
        approved = by_id[k].get("accepted", {})
        for g, sha in approved.items():
            require(g in available and available[g]["sha256"] == sha,
                    f"{k} {g} 验收板缺失或摘要变化，请重新验收")
        stock[k] = {g: available[g] for g in approved}
    return stock


def _keys(item):
    looks = pv.mapping(item["assets"].get("look_urls", {}), "角色引用")
    roles = item["api"]["content_roles"]
    require(len(roles) <= 6, "超出六张参考图上限")
    keys = [r["file"] for r in roles if r.get("file") in looks]
    subjects = [s["id"] for s in item["api"]["subjects"] if s["role"] == "character"]
    if "shot_id" in item or "look_ids" in item["refs"]:
        declared = item["refs"].get("look_ids") or []
        require(set(declared) == set(keys) and len(declared) == len(keys), "本镜段 look_ids 与角色引用不一致")
    for key, url in looks.items():
        view = item["assets"].get("view_refs", {}).get(key, "front")
        stem = pv.view_stem(key, view)
        require(vr._filename(url) in (stem + ".png", stem + "-mesh.png"),
                f"{key} 角色 URL 的形象或角度错配")
    require(set(looks) == set(keys) == set(subjects) and len(looks) == len(keys) == len(subjects),
            "角色图位、形象、subjects 不一致")
    return keys


def _pick(item, key, target, reason, stock):
    assets = item["assets"]
    view = assets.get("view_refs", {}).get(key, "front")
    mesh = vr._filename(assets["look_urls"][key]).lower().endswith("-mesh.png")
    if mesh or view != "front":
        label = f"{view} / mesh" if mesh else view
        return dict(asset=key, target=target, selected=None, state="pinned", reason=reason,
                    detail=f"保留正式单图（{label}），不替换为板", src=None, sha256=None)
    return select(key, target, reason, stock[key])


def _facts(shot, people, views):
    sid = shot["shot_id"].split("-")[1]
    frame, = shot["api"]["shots"]
    speakers = {s["subject"] for s in frame.get("speakers", [])}
    visual = frame["visual"].split(" 本镜")[0]
    facts = {}
    keys = _keys(shot)
    for k in keys:
        actor = people[k]
        signals = {n for n, shots in actor["needs"].items() if sid in shots}
        # 仅识别带本人 ID 的动作片段；不把后景人物、另一个演员或整句旁白的反应归给此人。
        actions = [chunk.split(k, 1)[1] for chunk in re.split(r"[。；]|(?=CHAR-)", visual) if k in chunk]
        face = any(re.search(r"回过脸|转过脸|抬眼|对视|眼神|泪光|眉梢|眉尾|皱眉|眼眶|脸部|面部|嘴唇|嘴角|眼角|瞳孔|睫毛|眨眼|眼睛|咬唇", a)
                   for a in actions)
        view = shot["assets"].get("view_refs", {}).get(k, views.get(k))
        require(view is None or view in ("front", "left", "right", "back"), f"{sid}/{k} 选角无效")
        shows_back = any(re.search(r"背对|背着镜头|背身|^的?背影|背朝|转身露出后背|转身背向", a)
                         for a in actions)
        back = view == "back" or (not view and any(re.match(r"背对|背着镜头|背身", a) for a in actions))
        if actor["anchor_no_back"] and shows_back:
            back = True
        if len(keys) == 1 and frame["shot_type"] == "面部特写":
            face = True
        if "detail" in signals:
            face = False
        close = frame["shot_type"] in CLOSE
        # 只在近景用说话作为辅助信号，特写/大特写还须有本人的面部证据。
        speaker = k in speakers and frame["shot_type"] in ("近景", "近特写")
        facts[k] = dict(tier=actor["tier"], signals=signals, close=close, visible=face,
                        speaker=speaker, back=back, derived=actor["identity"] != k,
                        anchor_no_back=actor["anchor_no_back"])
    return facts


def _reverse(left, right):
    """连续越肩反打：同一对演员在相邻近景交换前景背位，不靠换背景猜表演。"""
    common = left.keys() & right.keys()
    for k in common:
        if (left[k]["back"] or not right[k]["back"] or not left[k]["close"]
                or "detail" in left[k]["signals"]):
            continue
        if any(left[j]["back"] and not right[j]["back"] and right[j]["close"]
               and "detail" not in right[j]["signals"] for j in common - {k}):
            left[k]["paired"] = True


def _counts(rows, field):
    c = Counter(v[field] for takes in rows.values() for v in takes)
    return {g: c[g] for g in "GHI"}


def route(ep, shots, segments, rows, stock, views=None):
    people = {row["asset"]: row for row in rows}
    require(len(people) == len(rows), "形象登记重复")
    require(shots and segments, "需要完整双镜表")
    for items, field, prefix in ((shots, "shot_id", "S"), (segments, "segment_id", "SEG")):
        ids = [s[field] for s in items]
        require(len(set(ids)) == len(ids) and all(re.fullmatch(ep + "-" + prefix + r"[0-9]{2,}", i)
                                                   for i in ids), f"{prefix} 集号错误或重复")
    ids = [s["shot_id"] for s in shots]
    require([k for s in segments for k in s["shot_ids"]] == ids, "段未按顺序完整覆盖镜头")
    require(set(people) == {k for s in shots for k in _keys(s)}, "单镜演员与分级不符")
    contexts = [_facts(s, people, (views or {}).get(s["shot_id"], {})) for s in shots]
    for i in range(1, len(shots)):
        scene = shots[i]["refs"].get("scene_id")
        if scene and scene == shots[i-1]["refs"].get("scene_id"):
            _reverse(contexts[i-1], contexts[i])
            _reverse(contexts[i], contexts[i-1])
    by_shot, by_segment = {}, {}
    raw = dict(zip(ids, shots))
    for sid, facts in zip(ids, contexts):
        by_shot[sid.split("-")[1]] = [_pick(raw[sid], k, *choose(**f), stock) for k, f in facts.items()]
    for seg in segments:
        gid = seg["segment_id"].split("-")[1]
        members = seg["shot_ids"]
        frames = seg["api"]["shots"]
        require(members and len(members) == len(frames), f"{gid} 镜头拆分不符")
        uses = {}
        for key, frame in zip(members, frames):
            first, = raw[key]["api"]["shots"]
            require(all(first.get(f) == frame.get(f) for f in
                        ("shot_type", "visual", "speakers", "camera", "duration_sec")),
                    f"{gid}/{key} 镜段不同步")
            sid = key.split("-")[1]
            for v in by_shot[sid]:
                uses.setdefault(v["asset"], []).append((sid, v))
        keys = _keys(seg)
        require(set(uses) == set(keys), f"{gid} 合段遗漏或增加形象")
        by_segment[gid] = []
        for k in keys:
            first, best = max(uses[k], key=lambda pair: ORDER.index(pair[1]["target"]))
            decision = _pick(seg, k, best["target"], f"{first} · {best['reason']}", stock)
            # 合段单图不能替代其他镜的板，板也不能覆盖某一镜指定的方向/mesh。
            if any((v["state"] == "pinned") != (decision["state"] == "pinned")
                   or (v["state"] == "pinned" and v["detail"] != decision["detail"])
                   for _, v in uses[k]):
                decision.update(state="blocked", selected=None, src=None, sha256=None,
                                detail="镜段锁定单图不一致，请复核机位或按单镜交付")
            by_segment[gid].append(decision)
    counts = Counter(v["state"] for a in by_shot.values() for v in a)
    merged = Counter(v["state"] for a in by_segment.values() for v in a)
    summary = dict(shots=_counts(by_shot, "target"), segments=_counts(by_segment, "target"),
                   shotSelections=_counts(by_shot, "selected"), segmentSelections=_counts(by_segment, "selected"),
                   reuse=counts["reuse"], blocked=counts["blocked"], pinned=counts["pinned"],
                   segmentBlocked=merged["blocked"], segmentPinned=merged["pinned"])
    return dict(shots=by_shot, segments=by_segment, summary=summary)


def documents(root, ep):
    boards.folder_for(root, ep)
    result = {}
    for field in ("shots", "segments"):
        path = root / "剧本" / ep / f"{ep}_{field}.yaml"
        require(path.resolve() == path, "镜表不得为链接")
        result[field] = pv.read_yaml(path)
        require(result[field]["episode_id"] == ep, f"{field} 集号不符")
    return result


def build(root, ep, *, rows=None, portraits=None, docs=None):
    root = pv.assert_valid_drama_project_root(root)
    if rows is None:
        rows = bs.load_strategy(root, ep)
    require(rows, "本集未配置 资产/角色制板.yaml")
    if docs is None:
        docs = documents(root, ep)
    if portraits is None:
        portraits = boards.load_boards(root, ep)
    shots, segments = docs["shots"]["shots"], docs["segments"]["segments"]
    errors = vr.check_view_refs(shots + segments, root) + vr.check_scene_states(shots, segments)
    require(not errors, "；".join(errors))
    stock = inventory(root, ep, rows, portraits)
    path = root / "docs" / f"{ep}_选图预案.yaml"
    require(path.resolve() == path, "选图预案不得为链接")
    views = pv.read_yaml(path)["shots"] if path.exists() else {}
    return route(ep, shots, segments, rows, stock, views)


def resolve_inputs(root, ep, episode, items, id_field):
    """H3 显式模式才调用；只交接实际图位，绝不从 HTML 或外部 JSON 反读。"""
    root = pv.assert_valid_drama_project_root(root)
    field = {"shot_id": "shots", "segment_id": "segments"}[id_field]
    docs = documents(root, ep)
    require(episode == docs[field], "自动选板只支持当前正式镜表")
    index = {s[id_field]: s for s in episode[field]}
    full = build(root, ep, docs=docs)
    result = {}
    for item in items:
        sid = item[id_field]
        require(sid not in result and index.get(sid) == item, f"{sid} 非当前唯一镜段")
        result[sid] = {}
        for v in full[field][sid.split("-")[1]]:
            key = v["asset"]
            pinned = v["state"] == "pinned"
            if not pinned:
                require(v["selected"], f"{sid} {key}：{v['detail']}")
            result[sid][key] = {k: None if pinned else v[k] for k in ("src", "selected", "sha256")}
            result[sid][key]["pinned"] = pinned
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("episode")
    cli.add_argument("--project-root", type=Path, required=True)
    cli.add_argument("--strict", action="store_true", help="任一镜缺板返回非零")
    cli.add_argument("--summary", action="store_true", help="只显示统计")
    args = cli.parse_args()
    try:
        plan = build(args.project_root, args.episode)
        print(json.dumps(plan["summary"] if args.summary else plan, ensure_ascii=False, indent=2))
        return int(args.strict and bool(plan["summary"]["blocked"] or plan["summary"]["segmentBlocked"]))
    except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError, subprocess.CalledProcessError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
