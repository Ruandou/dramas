#!/usr/bin/env python3
"""首集角色设定板：独立面部照片 + 正面、选定侧面、背面全身照。只离线排版。"""
from __future__ import annotations

import argparse
import io
import json
from pathlib import Path
import re
import subprocess

from PIL import Image
import yaml

if __package__:
    from . import blocking_refs as blocking, reference_sheets as sheets
else:
    import blocking_refs as blocking
    import reference_sheets as sheets

pv = sheets.pv
require, read, digest = blocking.require, blocking.read, blocking.digest


def folder_for(root, ep):
    require(re.fullmatch(r"EP[0-9]{2,}", ep), "集号错误")
    folder = root / "docs" / f"{ep}_角色设定板"
    require(folder.resolve() == folder, "拒绝链接目录")
    return folder


def _input(folder, stock, asset, view, spec):
    """只读验收原图/本地补角。新生成文件限定在设定板目录内，不覆盖任何已登记镜位。"""
    generated = view == "face" or (view == "back" and "back" in spec)
    if generated:
        require(isinstance(spec.get(view), str) and spec[view].strip(), f"{asset} 缺 {view} 独立生图说明")
        path = folder / f"{asset}-{view}.png"
        src = f"{folder.name}/{path.name}"
        sha = None
    else:
        stem = pv.view_stem(asset, view)
        item = stock[stem]
        src, sha = item.get("src"), item["digest"]
        require(src, f"{asset} 缺 {view}，不能复制或镜像补位")
        path = folder.parent / src
        require(path.stem == stem, f"{asset} 角度或角色错配")
        if view == "front":
            require(src == spec["front"] and sha == spec["front_sha256"], f"{asset} 定装已变化，请复核")
    require(path.resolve().is_relative_to(folder.parent.parent), "原图越界")
    return _portrait(path, src, asset, view, sha)


def _portrait(path, src, asset, view, sha):
    raw = read(path)
    actual = digest(raw)
    require(sha is None or sha == actual, f"{asset} {view} 来源变化")
    with Image.open(io.BytesIO(raw)) as im:
        require(im.format == "PNG" and not getattr(im, "is_animated", False) and
                im.width >= 920 and im.height >= 1640 and im.width * im.height <= 32_000_000 and
                abs(im.width * 16 / (im.height * 9) - 1) < 0.03, f"{asset} {view} 需要独立 9:16 PNG")
        picture = im.convert("RGB")
    return dict(view=view, src=src, sha256=actual, size=list(picture.size)), picture


def _compose(pictures):
    """四栏无标注横排；采用固定尺寸，只缩小，不拉伸、不裁去发髻和鞋。"""
    require(len(pictures) == 4, "四格缺图")
    # 以固定的竖幅单格保证各人的视频参考板同宽同高。
    width, height, gap = 936, 1664, 8
    canvas = Image.new("RGB", (width*4 + gap*3, height), "#e0ded9")
    for i, im in enumerate(pictures):
        tile = im.copy()
        tile.thumbnail((width, height), Image.Resampling.LANCZOS)
        slot = Image.new("RGB", (width, height), "white")
        slot.paste(tile, ((width-tile.width)//2, (height-tile.height)//2))
        canvas.paste(slot, ((width+gap)*i, 0))
    return canvas


def build(root, ep, *, check=False):
    root = pv.assert_valid_drama_project_root(root)
    folder = folder_for(root, ep)
    spec_bytes = read(folder / "directions.json")
    spec = json.loads(spec_bytes)
    ids, stock = sheets.inventory(root, ep)
    cast = [key for key in ids if pv.identify(key)[0] == "looks"]
    # 未指定范围的历史整包仍必须覆盖全员。分级项目可显式只为需要 G 的角色排版。
    selected = spec.get("portrait_assets", cast)
    require(spec["episode"] == ep and isinstance(selected, list) and selected
            and len(selected) == len(set(selected)) and set(selected) <= set(cast)
            and sorted(spec["looks"]) == sorted(selected), "G 设定板须覆盖声明的本集形象，不能漏人或混入其他角色")
    rows, seen = [], set()
    for key in sorted(selected):
        direction = spec["looks"][key]
        side = direction["side"]
        require(side in ("left", "right"), f"{key} 须指定本人左/右侧")
        views = ["face", "front", side, "back"]
        sources, pictures = zip(*(_input(folder, stock, key, view, direction) for view in views))
        for source in sources:
            require(source["sha256"] not in seen, f"{key} {source['view']} 重复使用图片")
            seen.add(source["sha256"])
        canvas = _compose(pictures)
        result = sheets.save_sheet(folder, key, "portrait4", canvas, check)
        rows.append(dict(asset=key, kind="portrait4", views=views, sources=list(sources), **result))
    manifest = dict(episode=ep, directions_sha256=digest(spec_bytes), boards=rows)
    raw = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode()
    blocking.save(folder / "manifest.json", raw, check)
    return rows


def load_boards(root, ep):
    target = folder_for(root, ep) / "manifest.json"
    if not target.exists() and not target.is_symlink():
        return []
    return build(root, ep, check=True)


def hybrid(root, ep, *, check=True, portraits=None, strategy=None, asset=None):
    """I：按已验收板的分隔线排版；首格来自独立原图，其他列逐像素复核。"""
    if __package__:
        from . import board_strategy
    else:
        import board_strategy
    root = pv.assert_valid_drama_project_root(root)
    folder = folder_for(root, ep) / "近景实测"
    require(folder.resolve() == folder, "拒绝链接目录")
    if asset is not None:
        require(pv.identify(asset) == ("looks", asset), "混合板须为已定装 L01")
    spec = json.loads(read(folder / (f"{asset}-hybrid.json" if asset else "hybrid.json")))
    key, cut = spec["asset"], spec["first_width"]
    require(asset is None or asset == key, "混合板配置与角色不符")
    require(spec["episode"] == ep and pv.identify(key) == ("looks", key)
            and type(cut) is int and spec["side"] in ("left", "right"), "混合板设计与集号或形象不符")
    front = root / pv.relative(key)
    require(front.resolve() == front and digest(read(front)) == spec["front_sha256"], "定装来源变化")
    if strategy is None:
        strategy = board_strategy.load_strategy(root, ep)
    actor, = [v for v in strategy if v["asset"] == key]
    # 单独制板不读取 G 的侧背素材；只有对照片需要再校对 G 的来源。
    face_path = folder.parent / f"{key}-face.png"
    face, _ = _portrait(face_path, face_path.relative_to(root / "docs").as_posix(),
                        key, "face", spec["face_sha256"])
    if portraits is not None:
        original, = [v for v in portraits if v["asset"] == key]
        require(original["sources"][0] == face and original["views"][2] == actor["side"],
                "混合板与独立特写基线不符")
    anchor = actor.get("anchor")
    require(face["sha256"] == spec["face_sha256"] and actor["side"] == spec["side"]
            and actor["identity"] == key
            and anchor and anchor["src"] == f"{ep}_角色设定板/整板实测/{key}-direct.png"
            and anchor["sha256"] == spec["anchor_sha256"],
            "混合板来源、朝向或尺寸未核定")
    w, h = anchor["size"]
    require(abs(w/4 - cut) <= 5 and abs(cut/h - 9/16) < 0.025 and
            face["size"][0] >= cut and face["size"][1] >= h, "混合板首格比例或分割线异常")
    sources = [anchor, face]
    paths = [root / "docs" / s["src"] for s in sources]
    for path, s in zip(paths, sources):
        require(path.resolve() == path and digest(read(path)) == s["sha256"], "混合板来源变化")
    path = folder / f"{key}-hybrid.png"
    if not check:
        folder.mkdir(exist_ok=True)
    # 只做无损 PNG 排版，不重新生成或修饰五官。分隔线按验收记录，不猜边界。
    raw = subprocess.run([
        "ffmpeg", "-v", "error", "-nostdin", "-i", str(paths[0]), "-i", str(paths[1]),
        "-filter_complex", f"[0:v]format=rgb24,crop={w-cut}:{h}:{cut}:0[r];"
        f"[1:v]format=rgb24,scale={cut}:{h}:flags=lanczos[l];[l][r]hstack=inputs=2[out]",
        "-map", "[out]", "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"
    ], stdout=subprocess.PIPE, check=True).stdout
    with Image.open(paths[0]) as direct, Image.open(io.BytesIO(raw)) as mixed:
        require(mixed.size == direct.size and mixed.mode == direct.mode == "RGB", "混合板格式变化")
        right = (cut, 0, *direct.size)
        require(mixed.crop(right).tobytes() == direct.crop(right).tobytes(), "后三格像素发生变化")
        require(mixed.crop((0, 0, cut, h)).tobytes() != direct.crop((0, 0, cut, h)).tobytes(),
                "未换面部格")
    blocking.save(path, raw, check)
    return dict(asset=key, src=path.relative_to(root/"docs").as_posix(), size=anchor["size"],
                sha256=digest(raw), first_width=cut, sources=sources)


def load_hybrids(root, ep, strategy):
    """旧首集单配置和后续按形象的配置均支持，未拼出的板只算缺口。"""
    folder = folder_for(root, ep) / "近景实测"
    require(folder.resolve() == folder, "拒绝链接目录")
    result, seen = {}, set()
    for path in sorted(folder.glob("*hybrid.json")):
        if path.name != "hybrid.json" and not path.name.endswith("-hybrid.json"):
            continue
        key = json.loads(read(path))["asset"]
        require(pv.identify(key) == ("looks", key) and key not in seen and
                path.name in ("hybrid.json", f"{key}-hybrid.json"), "混合板登记重复或形象不符")
        seen.add(key)
        target = folder / f"{key}-hybrid.png"
        if target.exists() or target.is_symlink():
            result[key] = hybrid(root, ep, strategy=strategy,
                                 asset=key if path.name != "hybrid.json" else None)
    return result


def trial_clips(root, ep, segment, boards):
    require(re.fullmatch(r"SEG[0-9]{2,}", segment), "段号错误")
    folder = folder_for(root, ep) / segment
    require(folder.resolve() == folder, "拒绝链接目录")
    if not folder.exists():
        return []
    manifest = blocking.build(root, ep, segment, check=True)
    return blocking.verified_clips(folder, manifest, portraits=boards)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("episode")
    cli.add_argument("--project-root", type=Path, required=True)
    cli.add_argument("--check", action="store_true", help="只读重算所有来源、拼版和摘要")
    cli.add_argument("--hybrid", action="store_true", help="按近景实测/hybrid.json 用独立特写替换 H 首格")
    cli.add_argument("--id", help="配合 --hybrid 读取近景实测/<形象ID>-hybrid.json")
    args = cli.parse_args()
    try:
        require(not args.id or args.hybrid, "--id 仅用于 --hybrid")
        if args.hybrid:
            print(json.dumps(hybrid(args.project_root, args.episode, check=args.check, asset=args.id), ensure_ascii=False))
            return
        rows = build(args.project_root, args.episode, check=args.check)
        for row in rows:
            print(row["asset"], *row["views"], row["size"], row["src"])
    except (OSError, ValueError, TypeError, KeyError, yaml.YAMLError, subprocess.CalledProcessError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
