#!/usr/bin/env python3
"""单集导演台：组合本地定稿、机位预案、走位与验图结果，向 stdout 输出离线 HTML。"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile
from urllib.parse import urlsplit, unquote

import yaml
from PIL import Image

if __package__:
    from . import board_routing, board_strategy, episode_views as ev, review_views as rv, plan_views as pv
    from .character_boards import load_boards, trial_clips
else:
    import board_routing
    import board_strategy
    import episode_views as ev
    import review_views as rv
    import plan_views as pv
    from character_boards import load_boards, trial_clips

from engine_registry import storage_url

HERE = Path(__file__).resolve().parent


def registered_cut(root, ep):
    """只信任归档中与本项目存储配置逐项相符的成片；不联网，不暴露签名。"""
    path = root / "assets/generated/cdn_urls.json"
    if not path.is_file() or path.is_symlink():
        return None
    registry = json.loads(path.read_text(encoding="utf-8"))
    for suffix in ("成片_字幕", "成片"):
        key = f"{ep}/{ep}_{suffix}.mp4"
        row = registry.get(key)
        if not isinstance(row, dict):
            continue
        url = row.get("tos_url")
        if not isinstance(url, str):
            continue
        parsed = urlsplit(url)
        expected = storage_url(f"generated/{root.name}/{key}")
        if (parsed.scheme == "https" and not parsed.username and not parsed.password and
                not parsed.query and not parsed.fragment and unquote(url) == expected):
            return url
    return None


def ensure(condition, message):
    if not condition:
        raise ValueError(message)


def compare_segments(shots, segments):
    """检查逐段合稿是否漏镜或改动单镜动作、人物、台词与时长。"""
    by_id = {shot["shot_id"]: shot for shot in shots}
    owners = {}
    for seg in segments:
        sid = seg["segment_id"]
        members = seg["shot_ids"]
        rows = seg["api"]["shots"]
        ensure(len(rows) == len(members), f"{sid} 分段结构化镜表不全")
        seconds = 0
        for key, row in zip(members, rows):
            s = by_id[key]
            seconds += s["duration_sec"]
            ensure(row["duration_sec"] == s["duration_sec"], f"{key} 时长不一致")
            original = s["api"]["shots"]
            ensure(len(original) == 1, f"{key} 仅支持单镜结构化 api.shots")
            for field in ("visual", "speakers", "camera", "shot_type"):
                ensure(original[0].get(field) == row.get(field), f"{sid} / {key} {field} 与单镜稿不符")
            owners[key] = sid
        ensure(seconds == seg["duration_sec"], f"{sid} 时长与单镜合计不符")
    ensure(list(owners) == list(by_id), "段内镜头不完整或顺序不符")
    return owners


def name_for(key, subject, aliases):
    return aliases.get(key) or subject.get("name") or key


def load_revision(root, ep):
    """试点使用冻结的已评稿；更换原稿时先停用试读对照，不混用别集。"""
    experiment = HERE.parent / "knowledge/evaluation/v2"
    if ep != "EP01" or root != HERE.parent / "dramas/这间铺子只卖近路":
        return {}
    from importlib.util import spec_from_file_location, module_from_spec
    spec = spec_from_file_location("ep01_comparison", experiment / "compare.py")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    try:
        original, revised = module.versions(1)
    except ValueError as exc:
        print(f"本轮不展示旧稿对照：{exc}", file=sys.stderr)
        return {}
    return {a[0][0]: {"base": a[1], "new": b[1]} for a, b in zip(original, revised)}


def ordered_refs(item, selection):
    """只按原稿图序展示；首尾帧不是四视图素材，跳过但不重新编号。"""
    stems = []
    for role in item["api"].get("content_roles", []):
        key = role["file"]
        if key in ("first_frame", "last_frame"):
            continue
        field = ev.vr._FIELDS[ev.vr._category(key)]
        name = ev.vr._filename(item["assets"][field][key])
        stem = ev.vr._target_stem(key, selection[key], name, item.get("refs", {}).get("scene_id"))
        stems.append(stem.removesuffix("-mesh"))
    return stems


attach_previews = rv.attach_previews


def _manifest(path):
    """可不装审片包；一旦挂载，不能静默忽略损坏的清单或目录链接。"""
    ensure(path.resolve() == path, f"拼版路径含符号链接：{path.name}")
    if not path.exists():
        return None
    ensure(path.is_file() and path.stat().st_size <= 2 * 1024**2, f"无效清单：{path.name}")
    return pv.mapping(json.loads(path.read_text(encoding="utf-8")), path.name)


def _review_text(obj, key):
    text = obj.get(key, "")
    ensure(isinstance(text, str) and not re.search(r"(?i)https?://|X-Tos-Signature|file:/", text),
           f"评语 {key} 必须为本地纯文本")
    return text


def _comparison(docs, folder, group, ownership, images, raw):
    """重新构造公开字段，任务凭据、外链、提示词等都不注入离线页面。"""
    sid = group["id"]
    rounds = raw["rounds"]
    ensure(raw["segment"] == sid and type(rounds) is int and 1 <= rounds <= 100,
           f"{sid} 段号或轮次非法")
    expected = [images[k]["asset"] for k in group["refs"]]
    seen = set()
    samples = set()

    def clip_path(src, sha=None):
        ensure(isinstance(src, str) and re.fullmatch(re.escape(f"{folder}/{sid}/") +
               r"[\w.-]+\.mp4", src) and src not in seen, f"{sid} 视频路径非法或重复")
        path = docs / src
        ensure(path.resolve() == path, f"{sid} 视频路径含链接：{path.name}")
        seen.add(src)
        if sha is not None:
            ensure(isinstance(sha, str) and re.fullmatch("[a-f0-9]{64}", sha) and sha not in samples,
                   f"{sid} 视频摘要非法或重复：{path.name}")
            samples.add(sha)
        if not path.exists():
            return None  # MP4 不随仓库分发，保留评语，不能冒充待生成。
        ensure(path.is_file() and path.stat().st_size, f"{sid} 视频缺失或损坏：{path.name}")
        if sha is not None:
            digest = hashlib.sha256()
            with path.open("rb") as fp:
                for block in iter(lambda: fp.read(512 * 1024), b""):
                    digest.update(block)
            ensure(sha == digest.hexdigest(), f"{sid} 视频摘要不符：{path.name}")
        return src

    original = clip_path(raw["original"], raw.get("original_sha256")) if raw.get("original") else None
    variants = {}
    for variant in raw["variants"]:
        name = variant["id"]
        ensure(isinstance(name, str) and re.fullmatch("[A-Z]", name) and name not in variants,
               f"{sid} 组别非法或重复")
        refs = variant["refs"]
        ensure(isinstance(refs, list) and [ownership.get(p) for p in refs] == expected,
               f"{sid} {name} 参考图与原段图位不符")
        clips = []
        for clip in variant["clips"]:
            n = clip["round"]
            ensure(type(n) is int and 1 <= n <= rounds and all(c["round"] != n for c in clips),
                   f"{sid} {name} 轮次非法或重复")
            ensure(clip.get("sha256"), f"{sid} {name} 缺少视频摘要")
            clips.append(dict(round=n, src=clip_path(clip["src"], clip["sha256"]),
                              note=_review_text(clip, "note")))
        variants[name] = dict(id=name, title=_review_text(variant, "title"), refs=refs,
                              clips=clips, note=_review_text(variant, "note"))
    ensure(variants, f"{sid} 缺少对照方案")
    preferred = raw.get("preferred", [])
    ensure(isinstance(preferred, list) and len(preferred) in (0, 2)
           and all(k in variants for k in preferred), f"{sid} 默认对照组非法")
    return dict(segment=sid, rounds=rounds, summary=_review_text(raw, "summary"),
                preferred=preferred, original=original, variants=list(variants.values()))


def _trial_data(docs, folder, group, data, ownership, hashes):
    sid = group["id"]
    ensure(re.fullmatch(r"SEG[0-9]{2,}", sid), "段号非法")
    directory = docs / folder / sid
    raw = _manifest(directory / "results.json")
    if raw is None:
        return None
    plan = _manifest(directory / "plan.json")
    if plan is not None:
        ensure(plan["episode"] == data["ep"] and plan["segment"] == sid and
               plan["duration"] == group["seconds"], f"{sid} 试片计划集、段或时长不符")
        refs = {}
        for row in plan["variants"]:
            ensure(row["id"] not in refs and row["hashes"] == [hashes.get(p) for p in row["refs"]],
                   f"{sid} 试片计划重复或原图已变更")
            refs[row["id"]] = row["refs"]
        ensure(all(refs.get(v["id"]) == v["refs"] for v in raw["variants"]),
               f"{sid} 试片结果与计划图位不符")
    return _comparison(docs, folder, group, ownership, data["images"], raw)


def attach_sheets(docs, data, checks):
    """为已知资产追加拼版及对照，不改变镜表、选图、登记状态或批注版本。"""
    ep = data["ep"]
    ensure(re.fullmatch(r"EP[0-9]{2,}", ep), "集号非法")
    folder = f"{ep}_拼版"
    manifest = _manifest(docs / folder / "manifest.json")
    if manifest is None:
        return
    ensure(manifest.get("episode", ep) == ep, "拼版清单集号不符")
    images = data["images"]
    ownership = {v["src"]: v["asset"] for v in images.values() if v["src"]}
    hashes = {v["src"]: v.get("digest") or checks[k].digest for k, v in images.items() if v["src"]}
    sheets = []
    for row in manifest["sheets"]:
        key, kind, src = row["asset"], row["kind"], row["src"]
        ensure(kind in ("standard", "pair", "pro") and key in images and
               not any(s["asset"] == key and s["kind"] == kind for s in sheets),
               f"{key} 拼版类型非法或重复")
        ensure(isinstance(src, str) and re.fullmatch(re.escape(folder + "/") +
               r"[\w.-]+\.(?:jpe?g|png)", src) and src not in ownership, f"{key} 拼版路径非法或重复")
        path = docs / src
        views = row["views"]
        ensure(isinstance(views, list) and 2 <= len(set(views)) == len(views) <= 4 and
               row["sources"] == [ev.vr.view_stem(key, angle) for angle in views],
               f"{key} 拼版来源与视角不符")
        for source in row["sources"]:
            ensure(source in images and images[source]["src"], f"{key} 拼版来源缺失：{source}")
            if "source_sha256" in row:
                digest = hashes[images[source]["src"]]
                ensure(row["source_sha256"][source] == digest, f"{key} 原图已变更，请重建拼版")
        ensure(path.resolve() == path and path.is_file() and path.stat().st_size <= 32 * 1024**2 and
               hashlib.sha256(path.read_bytes()).hexdigest() == row["sha256"], f"{key} 拼版文件校验失败")
        with Image.open(path) as img:
            ensure(img.format in ("JPEG", "PNG") and not getattr(img, "is_animated", False) and
                   list(img.size) == row["size"],
                   f"{key} 拼版尺寸或格式异常")
            img.verify()
        sheets.append({k: row[k] for k in ("asset", "kind", "src", "size", "sources")})
        ownership[src] = key
        hashes[src] = row["sha256"]
    data["sheets"] = sheets
    data["trials"] = {}
    for group in data["groups"]:
        trial = _trial_data(docs, folder, group, data, ownership, hashes)
        if trial is not None:
            data["trials"][group["id"]] = trial


def load_blocking(root, ep, segment):
    """构图清单及其素材由专用读取器校验；未安装构图包时兼容原导演台。"""
    if not (root / "docs" / f"{ep}_构图").exists():
        return None
    if __package__:
        from .blocking_refs import load_blocking as read
    else:
        from blocking_refs import load_blocking as read
    return read(root, ep, segment)


def attach_strategy(root, data):
    """只选取制板判断与离线预览，原始提示词及验收记录不进入 HTML。"""
    rows = board_strategy.load_strategy(root, data["ep"])
    if not rows:
        return []
    strategy = {}
    for row in rows:
        key = row["asset"]
        image = data["images"].get(key, {})
        ensure(image.get("type") == "looks" and image.get("asset") == key and key not in strategy,
               f"{key} 制板分级对应的形象缺失或重复")
        item = {k: row[k] for k in ("tier", "supplements")}
        if row.get("needs"):
            item["needs"] = {view: row["needs"][view] for view in row["supplements"]}
        for text in ("reason", "method"):
            item[text] = _review_text(row, text)
        for mode in ("anchor", "text"):
            if row.get(mode):
                item[mode] = {k: row[mode][k] for k in ("src", "size", "sha256")}
                item[mode]["status"] = _review_text(row[mode], "status")
        strategy[key] = item
    data["strategy"] = strategy
    return rows


def attach_blocking(root, data, boards=(), strategy=()):
    """串联实测 C 组与本段带人构图；只投影显示字段，不回写原实验。"""
    for group in data["groups"]:
        sid = group["id"]
        if sid not in data.get("trials", {}):
            continue
        raw = load_blocking(root, data["ep"], sid)
        if raw is None:
            continue
        trial = data["trials"][sid]
        baseline = next((v for v in trial["variants"] if v["id"] == "C"), None)
        ensure(baseline, f"{sid} 构图缺少对照组 C")
        fields = ("shot", "scene", "people", "props", "src", "note")
        frames = [{k: row[k] for k in fields} for row in raw["frames"]]
        data.setdefault("blocking", {})[sid] = dict(frames=frames, board=raw["board"], summary=raw["summary"])
        if not raw["clips"] and not boards:
            continue
        refs = list(baseline["refs"])
        ensure(len(refs) == 6 and data["images"][group["refs"][4]]["type"] == "scenes",
               f"{sid} 对照组图 5 不是场景")
        refs[4] = raw["board"]

        def add_variant(name, title, paths, rows, previous, note):
            ensure(all(v["id"] != name for v in trial["variants"]), f"{sid} 构图实验 {name} 已存在")
            clips = [{k: row[k] for k in ("round", "src", "note")} for row in rows]
            trial["variants"].append(dict(id=name, title=title, refs=paths, clips=clips, note=note))
            trial["preferred"] = [previous, name]
            trial["rounds"] = max(trial["rounds"], max(c["round"] for c in clips))

        if raw["clips"]:
            add_variant("F", "人物多视图＋带人构图", refs, raw["clips"], "C",
                        "与 C 组相比，图 5 换为带人构图板，读图说明随之调整。")
        if not boards:
            continue
        by_id = {b["asset"]: b["src"] for b in boards}
        ids = [data["images"][k]["asset"] for k in group["refs"][:4]]
        if not all(key in by_id for key in ids):
            continue
        paths = [by_id[key] for key in ids] + refs[4:]
        data["blocking"][sid]["boardRefs"] = paths
        videos = trial_clips(root, data["ep"], sid, boards)
        if videos:
            add_variant("G", "四格角色板＋带人构图", paths, videos, "F" if raw["clips"] else "C",
                        "图 1–4 各为一人四格板，图 5 为带人构图板，图 6 沿用 C 组道具。")
        if (not strategy or data["ep"] != "EP01" or sid != "SEG02"
                or (ids[0], ids[3]) != ("CHAR-001-L01", "CHAR-002-L01")):
            continue
        anchors = {x["asset"]: x["anchor"]["src"] for x in strategy if x.get("anchor")}
        # 仅有锚实测可用于 H；纯卡试选永远不作为定妆参考。
        if ids[0] not in anchors or ids[3] not in anchors:
            continue
        direct = paths.copy()
        direct[0], direct[3] = anchors[ids[0]], anchors[ids[3]]
        data["blocking"][sid]["anchorRefs"] = direct
        takes = board_strategy.trial_clips(root, data["ep"], sid, boards, strategy)
        if takes:
            previous = "G" if videos else ("F" if raw["clips"] else "C")
            add_variant("H", "有锚直出混合板 · 试验", direct, takes, previous,
                        "仅将 G 方案图 1、4 换成有锚直出板。试验片不替换正式素材。")


def attach_closeups(root, data, boards, strategy):
    """单镜独立审片：不并入整段试验，也不把原始任务信息写进快照。"""
    if data["ep"] != "EP01" or not boards or not strategy:
        return
    trials = board_strategy.load_closeups(root, data["ep"], boards, strategy)
    for shot in data["items"]:
        sid = shot["id"]
        if sid not in trials:
            continue
        trial = trials[sid]
        groups = {v["id"]: v for v in trial["variants"]}
        ensure(len(groups) == len(trial["variants"]), f"{sid} 近景组别重复")
        if set(groups) not in ({"G", "H"}, {"G", "H", "I"}) or not all(
                len(v["clips"]) == 1 and v["clips"][0].get("src") and v["clips"][0]["round"] == 1
                for v in groups.values()):
            continue
        ensure(trial["duration"] == shot["sec"] and shot["refs"] and
               all(len(v["refs"]) == len(shot["refs"]) for v in groups.values()),
               f"{sid} 近景对照时长或图位与镜表不符")
        ensure(len({v["refs"][0] for v in groups.values()}) == len(groups) and
               all(v["refs"][1:] == groups["G"]["refs"][1:] for v in groups.values()),
               f"{sid} 近景对照须且仅须更换图 1")
        if "I" in groups:
            # 只从已验片的图 1 挂载混合板；尺寸沿用 H，禁止混挂到其他角色。
            key = shot["refs"][0]
            plan = data["strategy"].get(key, {})
            ensure(key == "CHAR-001-L01" and plan.get("anchor", {}).get("src") == groups["H"]["refs"][0],
                   f"{sid} 混合板与有锚板不匹配")
            hybrid = dict(src=groups["I"]["refs"][0], size=plan["anchor"]["size"])
            ensure(plan.setdefault("hybrid", hybrid) == hybrid, f"{sid} 混合板与其他镜头不一致")
        variants = []
        for key in sorted(groups):
            row = groups[key]
            clip = row["clips"][0]
            variants.append(dict(id=key, title=_review_text(row, "title"), refs=row["refs"],
                                 clips=[dict(round=1, src=clip["src"], note=_review_text(clip, "note"))]))
        data.setdefault("closeups", {})[sid] = dict(duration=shot["sec"], variants=variants)


def attach_boards(root, data):
    """四格板独立投影；专用读取器核对的全部字段只在内部传给实片校验。"""
    rows = load_boards(root, data["ep"])
    if not rows:
        return []
    boards = []
    for row in rows:
        key = row["asset"]
        ensure(data["images"].get(key, {}).get("type") == "looks", f"{key} 角色设定板未绑定本集形象")
        board = {k: row[k] for k in ("asset", "kind", "src", "size", "views", "sha256")}
        board["sources"] = [dict(src=source["src"], view=source["view"]) for source in row["sources"]]
        boards.append(board)
    data["boards"] = boards
    return rows


def build(root, ep):
    root = pv.assert_valid_drama_project_root(root)
    docs = root / "docs"
    ensure(not docs.is_symlink(), "拒绝 docs 目录符号链接")
    report = ev.audit(root, ep)
    draft = pv.read_yaml(docs / f"{ep}_选图预案.yaml")
    staging = pv.read_yaml(docs / f"{ep}_走位.yaml")
    design = pv.read_yaml(root / "资产/四视图.yaml")["assets"]
    folder = root / "剧本" / ep
    shots, segments = [pv.read_yaml(folder / f"{ep}_{f}.yaml")[f] for f in ("shots", "segments")]
    owners = compare_segments(shots, segments)
    check_list = pv.build(root, design, plan=True)["plan"]
    checks = rv.audit(root, check_list)
    aliases = staging.get("aliases", {})
    versions = load_revision(root, ep)
    ep_data = {"title": root.name, "ep": ep, "meta": report["summary"], "items": [], "groups": [],
               "images": {}, "beats": staging["beats"], "map": staging.get("map"), "usage": report["usage"],
               "ratio": check_list[0]["ratio"]}
    for row in check_list:
        stem = row["id"]
        check = checks[stem]
        key = stem.partition("-v-")[0]
        category, base = pv.identify(key)
        ep_data["images"][stem] = {
            "src": "../" + pv.relative(stem).as_posix() if check.size else None,
            "asset": key, "type": category, "angle": rv.LABELS[category][row["view"]],
            "state": rv.STATES[check.state], "name": aliases.get(key, design[key].get("name", key)),
            "size": check.size, "issues": check.issues,
            "hint": design[base if category == "scenes" else key]["views"][row["view"]]
        }
    for seg in segments:
        sid = seg["segment_id"]
        ep_data["groups"].append({"id": sid.split("-")[1], "seconds": seg["duration_sec"],
                                  "refs": ordered_refs(seg, draft["segments"][sid])})
    start = 0
    for shot in shots:
        key = shot["shot_id"]
        sid = key.split("-")[1]
        gid = owners[key].split("-")[1]
        plan = staging["shots"][sid]
        raw = shot["api"]["shots"][0]
        ensure(shot["duration_sec"] == raw["duration_sec"] > 0, f"{key} 时长不符")
        subjects = {x["id"]: x for x in shot["api"]["subjects"]}
        people = {k: name_for(k, v, aliases) for k, v in subjects.items() if v["role"] == "character"}
        marks = plan["marks"]
        ensure(set(people.values()) == set(marks), f"{key} 走位人物与出场者不同")
        for point in marks.values():
            ensure(len(point) == 2 and all(type(v) in (int, float) and 0 <= v <= 100 for v in point),
                   f"{key} 坐标越界")
        text = raw["visual"].split(" 本镜说话的语气和动作：")[0]
        for k in sorted(subjects, key=len, reverse=True):
            text = text.replace(k, name_for(k, subjects[k], aliases))
        lines = [{"who": people.get(x["subject"], x["subject"]), "line": x["dialogue"]}
                 for x in raw.get("speakers", [])]
        snapshot = (shot["assets"] or {}).get("first_frame", "")
        if snapshot:
            allowed = Path("assets/keyframes") / ep / (key + "_first.png")
            snapshot = "../" + str(allowed) if snapshot == str(allowed) and (root / allowed).is_file() else ""
        placed = ordered_refs(shot, draft["shots"][key])
        ensure(all(plan.get(k) for k in ("focus", "cue", "keep")), f"{key} 缺调度说明")
        ep_data["items"].append({
            "id": sid, "seg": gid, "sec": shot["duration_sec"], "start": start, "size": raw["shot_type"],
            "move": raw["camera"], "text": text, "lines": lines, "focus": plan["focus"], "cue": plan["cue"],
            "keep": plan["keep"], "risk": plan.get("risk"), "people": people, "marks": marks, "refs": placed,
            "frame": snapshot, "variation": versions.get(key),
        })
        start += shot["duration_sec"]
    ensure(set(staging["beats"]) == {g["id"] for g in ep_data["groups"]}, "节拍与分段不一致")
    ensure(set(staging["shots"]) == {s["id"] for s in ep_data["items"]}, "走位与单镜不一致")
    ep_data["duration"] = start
    ep_data["cut"] = registered_cut(root, ep)
    # 单纯补图不会重置批注；走位、镜表、台词或正式选图变更仍按原规则隔离。
    ep_data["notesVersion"] = hashlib.sha256(json.dumps(ep_data, sort_keys=True).encode()).hexdigest()[:12]
    attach_previews(docs, ep_data, checks)
    attach_sheets(docs, ep_data, checks)
    boards = attach_boards(root, ep_data)
    strategy = attach_strategy(root, ep_data)
    attach_blocking(root, ep_data, boards, strategy)
    attach_closeups(root, ep_data, boards, strategy)
    if strategy and all("side" in r and "identity" in r for r in strategy):
        routing = board_routing.build(root, ep, rows=strategy, portraits=boards,
                                      docs={"shots": {"shots": shots}, "segments": {"segments": segments}})
        for section in ("shots", "segments"):
            for decisions in routing[section].values():
                for decision in decisions:
                    decision.pop("sha256", None)
                    if decision["selected"] == "I":
                        policy = ep_data["strategy"][decision["asset"]]
                        policy["hybrid"] = dict(src=decision["src"], size=policy["anchor"]["size"])
        ep_data["routing"] = routing
    ep_data["version"] = hashlib.sha256(json.dumps(ep_data, sort_keys=True).encode()).hexdigest()[:12]
    return ep_data


def render(data):
    template = (HERE / "director_desk.html").read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return template.replace("__EPISODE_DATA__", payload.replace("<", r"\u003c"))


def write_page(path, page):
    ensure(not path.is_symlink() and not path.parent.is_symlink(), "拒绝写入符号链接")
    with tempfile.NamedTemporaryFile("w", dir=path.parent, encoding="utf-8", delete=False) as stream:
        tmp = Path(stream.name)
        try:
            stream.write(page)
            stream.close()
            tmp.chmod(path.stat().st_mode & 0o777 if path.exists() else 0o644)
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--ep", required=True)
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--check", action="store_true", help="验证已生成的导演台快照")
    output.add_argument("--write", action="store_true", help="原子更新项目 docs 下的导演台")
    args = parser.parse_args()
    try:
        data = build(args.project_root, args.ep)
        page = render(data)
        current = args.project_root / "docs" / (args.ep + "_导演台.html")
        if args.write:
            write_page(current, page)
        if args.check or args.write:
            ensure(current.read_text(encoding="utf-8").strip() == page.strip(), "本地快照已变化，请重建导演台")
            print(f'{args.ep} · {len(data["items"])} 镜 · {data["duration"]} 秒 · {data["version"]} · 快照一致')
        else:
            print(page.rstrip())
    except (KeyError, TypeError, OSError, ValueError, yaml.YAMLError) as exc:
        sys.exit(f"导演台校验失败：{exc}")


if __name__ == "__main__":
    main()
