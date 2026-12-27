#!/usr/bin/env python3
"""只排版本集已有图片，不补造角度、不上传、不改变素材的制作状态。

python3 script/reference_sheets.py EP01 --project-root dramas/这间铺子只卖近路
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import tempfile

from PIL import Image, ImageOps
import yaml

if __package__:
    from . import episode_views, plan_views as pv, review_views as rv
else:
    import episode_views
    import plan_views as pv
    import review_views as rv


def inventory(root, ep):
    """复用预案的镜表/图位校验与导演台的正式图优先、补角去重规则。"""
    report = episode_views.audit(root, ep)
    ids = sorted({stem.removesuffix("-mesh").partition("-v-")[0] for stem in report["usage"]})
    designs = pv.read_yaml(root / "资产/四视图.yaml")["assets"]
    rows = pv.build(root, designs, ids=ids, plan=True)["plan"]
    checks = rv.audit(root, rows)
    images = {}
    for row in rows:
        stem = row["id"]
        check = checks[stem]
        if check.state not in ("ready", "missing"):
            raise ValueError(f"{stem}：{rv.STATES[check.state]}，{check.issues}")
        images[stem] = {"digest": check.digest}
        if check.state == "ready":
            images[stem]["src"] = "../" + pv.relative(stem).as_posix()
    rv.attach_previews(root / "docs", dict(ep=ep, ratio=rows[0]["ratio"], images=images), checks)
    x, y = map(int, rows[0]["ratio"].split(":"))
    for stem, image in images.items():
        if image.get("local"):
            w, h = map(int, image["size"].split("×"))
            if abs(w * y - h * x) * 100 > h * x:
                raise ValueError(f"{stem} 偏离项目画幅超过 1%")
    return ids, images


def variants(key, available):
    """行优先：主/反机位在同一行；只把实际存在的角度计入 views。"""
    category, _ = pv.identify(key)
    order = ("main", "reverse", "left", "right") if category == "scenes" else pv.VIEWS[category]
    angles = [v for v in order if v in available]
    if len(angles) < 2:
        return
    if order[0] not in angles:
        raise ValueError(f"{key} 缺主图")
    yield "standard", angles
    if category == "looks":
        yield "pro", angles
    opposite = {"looks": "back", "scenes": "reverse"}.get(category)
    if opposite in angles and len(angles) > 2:
        yield "pair", [angles[0], opposite]


def compose(pictures, category, pro):
    """整图等比缩放；专业版右栏取定装正面原图的头肩、衣襟腰带两个局部。"""
    first = pictures[0]
    n = len(pictures)
    w = max(p.width for p in pictures)
    h = max(p.height for p in pictures)
    if n == 4 and (category != "looks" or w > h):
        cols, rows, layout = 2, 2, "2x2"
    elif w > h:
        cols, rows, layout = 1, n, "column"
    else:
        cols, rows, layout = n, 1, "row"
    gap = 8
    # 写入前统一缩放到 H3 像素上限，保持全景、门框与人物双足完整。
    max_w = (5760 - gap * cols) // (cols + int(pro))
    max_h = (5760 - gap * (rows - 1)) // rows
    scale = min(1, max_w / w, max_h / h)
    w, h = int(w * scale), int(h * scale)
    width, height = cols * w + (cols - 1) * gap, rows * h + (rows - 1) * gap
    panel = min(w, height // 2) if pro else 0
    final_w = width + (gap + panel if pro else 0)
    # 四张竖照并排再加细节会略超 2.5；居中留出上下衬底，不挤窄面部。
    margin = 0
    if pro and final_w > 2.5 * height:
        padded = (final_w * 2 + 4) // 5
        margin = (padded - height) // 2
        height = padded
    if min(final_w, height) < 256 or not 0.4 <= final_w / height <= 2.5:
        raise ValueError(f"拼版尺寸不适合 H3：{final_w} × {height}")
    canvas = Image.new("RGB", (final_w, height), "#dfddd9")
    for i, p in enumerate(pictures):
        tile = ImageOps.contain(p, (w, h), Image.Resampling.LANCZOS)
        x = (i % cols) * (w + gap) + (w - tile.width) // 2
        y = margin + (i // cols) * (h + gap) + (h - tile.height) // 2
        canvas.paste(tile, (x, y))
    if pro:
        layout += "+details"
        # 以定装全身照画高定位；只放大局部，不使用生成模型补细节。
        split = (height - gap) // 2
        for y, length, mid in [(0, split, .11), (split + gap, height - split - gap, .355)]:
            bh = round(first.height * (.22 if y == 0 else .38))
            bw = min(first.width, round(bh * panel / length))
            x0 = (first.width - bw) // 2
            y0 = max(0, round(mid * first.height - bh / 2))
            detail = first.crop((x0, y0, x0 + bw, y0 + bh))
            canvas.paste(ImageOps.fit(detail, (panel, length), Image.Resampling.LANCZOS), (width + gap, y))
    return canvas, layout


def save_sheet(folder, key, kind, canvas, check=False):
    buf = io.BytesIO()
    canvas.save(buf, "JPEG", quality=97, subsampling=0)
    raw = buf.getvalue()
    if len(raw) > 30 * 1024**2:
        raise ValueError(f"{key} 拼版超过 30 MiB")
    digest = hashlib.sha256(raw).hexdigest()
    path = folder / f"{key}-sheet-{kind}-{digest[:12]}.jpg"
    if path.is_symlink():
        raise ValueError(f"拒绝写入符号链接：{path.name}")
    if not check and not path.exists():
        with path.open("xb") as f:
            f.write(raw)
    if path.read_bytes() != raw:
        raise ValueError(f"同名拼版内容异常，不覆盖：{path.name}")
    with Image.open(path) as im:
        im.load()
        if im.size != canvas.size or im.format != "JPEG":
            raise ValueError(f"拼版回读异常：{path.name}")
    return dict(src=path.relative_to(folder.parent).as_posix(), sha256=digest, size=list(canvas.size))


def build(root, ep, *, check=False):
    root = pv.assert_valid_drama_project_root(root)
    if not re.fullmatch(r"EP[0-9]{2,}", ep):
        raise ValueError("请指定一集，例如 EP01")
    folder = root / "docs" / f"{ep}_拼版"
    target = folder / "manifest.json"
    if target.resolve() != target or target.is_symlink():
        raise ValueError("拒绝含符号链接的拼版路径")
    ids, images = inventory(root, ep)
    if not check:
        folder.mkdir(exist_ok=True)
        if target.exists():
            previous = json.loads(target.read_text(encoding="utf-8"))
            if not isinstance(previous, dict) or previous.get("episode") != ep or "sheets" not in previous:
                raise ValueError(f"非本集拼版清单，拒绝覆盖：{target}")
    sheets, singles = [], []
    for key in ids:
        category, _ = pv.identify(key)
        pictures, missing = {}, []
        for angle in pv.VIEWS[category]:
            stem = pv.view_stem(key, angle)
            entry = images[stem]
            if not entry.get("src"):
                missing.append(angle)
                continue
            raw = (root / "docs" / entry["src"]).read_bytes()
            if hashlib.sha256(raw).hexdigest() != entry["digest"]:
                raise ValueError(f"验图后源文件变动：{stem}")
            with Image.open(io.BytesIO(raw)) as im:
                if min(im.size) < 256 or im.width * im.height > 32_000_000:
                    raise ValueError(f"{stem} 尺寸异常")
                pictures[angle] = im.convert("RGB")
        if not pictures or pv.VIEWS[category][0] not in pictures:
            raise ValueError(f"{key} 缺主图")
        if len(pictures) == 1:
            singles.append(dict(asset=key, missing=missing))
        for kind, views in variants(key, pictures):
            sources = [pv.view_stem(key, v) for v in views]
            canvas, layout = compose([pictures[v] for v in views], category, kind == "pro")
            result = save_sheet(folder, key, kind, canvas, check)
            sheets.append(dict(asset=key, kind=kind, views=views, sources=sources,
                               source_sha256={s: images[s]["digest"] for s in sources},
                               missing=missing, details=["face", "costume"] if kind == "pro" else [],
                               layout=layout, **result))
    manifest = dict(episode=ep, sheets=sheets, singles=singles)
    data = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode()
    if not check and (not target.exists() or target.read_bytes() != data):
        with tempfile.NamedTemporaryFile(dir=folder, delete=False) as temp:
            temp.write(data)
        Path(temp.name).replace(target)
    if target.read_bytes() != data:
        raise ValueError("拼版清单回读不一致")
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episode")
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--check", action="store_true", help="只读重算并逐字节核对清单及拼版")
    args = parser.parse_args(argv)
    try:
        result = build(args.project_root, args.episode, check=args.check)
    except (ValueError, OSError, yaml.YAMLError) as exc:
        parser.error(str(exc))
    print(f"{args.episode}：{len(result['sheets'])} 张拼版，"
          f"{len(result['singles'])} 项仅保留主图。清单：docs/{args.episode}_拼版/manifest.json")


if __name__ == "__main__":
    main()
