#!/usr/bin/env python3
"""把三镜带人构图与定装、空景及冻结的 C 组绑定。纯本地，不生成视频或覆盖已有素材。"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import sys

from PIL import Image

if __package__:
    from . import reference_sheets as sheets
else:
    import reference_sheets as sheets

pv = sheets.pv


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def folder_for(root, ep, segment):
    require(re.fullmatch(r"EP[0-9]{2,}", ep) and re.fullmatch(r"SEG[0-9]{2,}", segment), "集号或段号错误")
    folder = root / "docs" / f"{ep}_构图" / segment
    require(folder.resolve() == folder, "拒绝链接目录")
    return folder


def read(path):
    require(not path.is_symlink() and path.is_file(), f"文件缺失或为链接：{path.name}")
    return path.read_bytes()


def save(path, raw, check):
    if not check and not path.exists() and not path.is_symlink():
        with path.open("xb") as f:
            f.write(raw)
    require(read(path) == raw, f"{path.name} 不符，拒绝覆盖已冻结素材")


def source_rows(root, ep, segment, directions):
    docs = root / "docs"
    script = root / "剧本" / ep
    sid = ep + "-" + segment
    seg, = [s for s in pv.read_yaml(script / f"{ep}_segments.yaml")["segments"] if s["segment_id"] == sid]
    ids = seg["shot_ids"]
    require(len(ids) == len(set(ids)) == 3 and [x.split("-")[1] for x in ids] == list(directions["shots"]),
            "带人构图须与本段三镜按序一一对应")
    shots = {s["shot_id"]: s for s in pv.read_yaml(script / f"{ep}_shots.yaml")["shots"]}
    selection = pv.read_yaml(docs / f"{ep}_选图预案.yaml")["shots"]
    marks = pv.read_yaml(docs / f"{ep}_走位.yaml")["shots"]
    plan_path = docs / f"{ep}_拼版" / segment / "plan.json"
    require(plan_path.resolve() == plan_path, "基线目录异常")
    control = read(plan_path)
    plan = json.loads(control)
    base, = [v for v in plan["variants"] if v["id"] == "C"]
    keys = plan["keys"]
    require(plan["episode"] == ep and plan["segment"] == segment and len(keys) == 6
            and [pv.identify(k)[0] for k in keys] == ["looks"] * 4 + ["scenes", "props"]
            and keys == [s["file"] for s in seg["api"]["subjects"]], "C 组图位与镜段不符")
    _, stock = sheets.inventory(root, ep)
    standard = {row["asset"]: row for row in json.loads(read(plan_path.parent.parent / "manifest.json"))["sheets"]
                if row["kind"] == "standard"}
    for key, src, sha in zip(keys[:4], base["refs"], base["hashes"]):
        row = standard[key]
        require(row["src"] == src == f"{ep}_拼版/{key}-sheet-standard-{sha[:12]}.jpg"
                and row["sha256"] == sha == digest(read(docs / src))
                and row["source_sha256"] == {s: stock[s]["digest"] for s in row["sources"]},
                f"人物定装已变化：{key}")
        stock[key] = dict(src=src, digest=sha)
    frames = []
    for ident in ids:
        shot = ident.split("-")[1]
        info = directions["shots"][shot]
        record = shots[ident]
        refs = record["refs"]
        people, props = refs["look_ids"], refs["prop_ids"]
        scene = refs["scene_id"]
        angles = selection[ident]
        stem = pv.view_stem(scene, angles[scene])
        require(scene == keys[4] and set(people) <= set(keys[:4]) and keys[5] in props
                and set(angles) == set([scene] + people + props), f"{shot} 场景、人物或道具不符")
        inputs, text_only = info["inputs"], info["text_only"]
        require(inputs[:1] == [stem] and set(text_only) <= set(props) and
                sorted(inputs + text_only) == sorted([stem] + people + props), f"{shot} 生图输入或机位不符")
        require(info["note"].strip() and info["prompt"].strip(), f"{shot} 缺少站位说明")
        sources = {k: dict(src=stock[k]["src"], sha256=stock[k]["digest"]) for k in inputs}
        frames.append(dict(shot=shot, scene=stem, people=people, props=props, note=info["note"],
                           duration=record["duration_sec"], sources=sources, text_only=text_only,
                           angles=angles, staging=marks[shot]))
    require([f["duration"] for f in frames] == [s["duration_sec"] for s in seg["api"]["shots"]]
            and sum(f["duration"] for f in frames) == plan["duration"], "镜段时长不符")
    require([f["scene"] for f in frames] == [keys[4], keys[4], pv.view_stem(keys[4], "reverse")],
            "须为同向两镜＋反打")
    return frames, digest(control)


def build(root, ep, segment, *, check=False):
    folder = folder_for(root, ep, segment)
    directions = read(folder / "directions.json")
    design = json.loads(directions)
    frames, control_hash = source_rows(root, ep, segment, design)
    pictures = []
    prefix = folder.relative_to(root / "docs").as_posix()
    for row in frames:
        name = row["shot"] + ".png"
        raw = read(folder / name)
        with Image.open(io.BytesIO(raw)) as im:
            require(im.format == "PNG" and im.width >= 512 and abs(im.width * 16 / (9 * im.height) - 1) < .03,
                    f"{name} 不是合格的 9:16 构图")
            pictures.append(im.convert("RGB"))
        row.update(src=f"{prefix}/{name}", sha256=digest(raw))
    require(len({row["sha256"] for row in frames}) == 3, "三镜不可复用相同构图")
    canvas, layout = sheets.compose(pictures, "scenes", False)
    buf = io.BytesIO()
    canvas.save(buf, "JPEG", quality=97, subsampling=0)
    board = buf.getvalue()
    require(layout == "row" and len(board) <= 30 * 1024 ** 2, "板式或体积异常")
    manifest = dict(episode=ep, segment=segment, summary=design["summary"], frames=frames,
                    board=f"{prefix}/coverage.jpg", sha256=digest(board), size=list(canvas.size),
                    directions_sha256=digest(directions), control_sha256=control_hash)
    target = folder / "manifest.json"
    if target.exists() or target.is_symlink():
        require(json.loads(read(target)) == manifest, "构图、走位或上游基线已变化，请复审")
    save(folder / "coverage.jpg", board, check)
    save(target, (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode(), check)
    return manifest


def verified_clips(folder, manifest, *, portraits=None, strategy=None):
    ep, seg = manifest["episode"], manifest["segment"]
    require(strategy is None or portraits is not None, "直出试片须先有分图基线")
    group = "H" if strategy is not None else ("F" if portraits is None else "G")
    archive = folder / "assets/tasks_minimax_video.json"
    require(archive.resolve() == archive, "拒绝链接归档")
    videos = [folder / f"{group}{n}.mp4" for n in (1, 2)]
    if not archive.exists() and not any(v.exists() or v.is_symlink() for v in videos):
        return []
    tasks = json.loads(read(archive))["tasks"]
    plan = json.loads(read(folder / "plan.json"))
    # 有回片才引入引擎适配器。只核对本地请求，不读取连接配置或访问网络。
    adapter = str(Path(__file__).resolve().parents[1] / "mcps/minimax/scripts")
    if adapter not in sys.path:
        sys.path.insert(0, adapter)
    import sheet_trials

    docs = folder.parents[2] if group == "H" else folder.parent.parent
    control = read(docs / f"{ep}_拼版" / seg / "plan.json")
    require(digest(control) == manifest["control_sha256"], "构图原始试拍基线不符")
    projected = sheet_trials.with_blocking(json.loads(control), manifest)
    if portraits is not None:
        projected = sheet_trials.with_portraits(projected, portraits)
    if strategy is not None:
        projected = sheet_trials.with_anchors(projected, strategy)
    require(plan == projected, f"{group} 试片的构图、提示词或基线不符")
    body = sheet_trials.body_for(docs.parent, plan, group)
    expected = digest(json.dumps(body, sort_keys=True).encode())
    clips = []
    for n, path in enumerate(videos, 1):
        sid = f"{ep}-{seg}-{group}{n}"
        hits = [t for t in tasks if t["params"]["segment_id"] == sid]
        require(not path.is_symlink() and len(hits) <= 1, f"{group}{n} 文件链接或归档重复")
        if not path.exists() and not any(t["status"] == "succeeded" for t in hits):
            continue
        require(len(clips) == n-1 and len(hits) == 1 and hits[0]["status"] == "succeeded"
                and hits[0]["params"]["fingerprint"] == expected
                and hits[0]["local_mp4"] == path.name, f"{group}{n} 未通过归档校验")
        raw = read(path)
        require(raw[4:8] == b"ftyp" and digest(raw) == hits[0]["sha256"], f"{group}{n} 成片摘要不符")
        label = {"F": "带人物站位构图", "G": "四格设定板＋带人构图", "H": "阿芥、鲁七有锚直出＋带人构图"}[group]
        clips.append(dict(round=n, src=path.relative_to(docs).as_posix(), note=f"{group}{n} · {label}"))
    return clips


def load_blocking(root, ep, segment):
    folder = folder_for(root, ep, segment)
    target = folder / "manifest.json"
    if not target.exists() and not target.is_symlink():
        return None
    manifest = build(root, ep, segment, check=True)
    return dict(manifest, clips=verified_clips(folder, manifest))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episode")
    parser.add_argument("segment")
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--check", action="store_true", help="仅复核，禁止落盘")
    args = parser.parse_args()
    try:
        root = pv.assert_valid_drama_project_root(args.project_root)
        result = build(root, args.episode, args.segment, check=args.check)
        clips = verified_clips(folder_for(root, args.episode, args.segment), result)
        print(result["board"], result["size"], result["sha256"], f"实片 {len(clips)} 条")
    except (ValueError, KeyError, OSError, TypeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
