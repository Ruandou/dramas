#!/usr/bin/env python3
"""Stage 3 四视图离线规划。只读设计、主图批次和本地登记；不出图、不上传、不写文件。

--plan 允许尚无主图，只预览依赖、缺口和角度设计。默认模式要求已验收的主图，
向 stdout 输出单独的增量 image_batch YAML；不得将 stdout 重定向到源批次。
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mcps/shared"))
from engine_registry import default_engine, normalize_ratio, video_defaults
from project_task_archive import assert_valid_drama_project_root
from view_refs import VIEWS, view_stem


TURN = {
    "looks": {
        "left": "True 90-degree profile: subject's anatomical LEFT side visible, facing frame left.",
        "right": "True 90-degree profile: subject's anatomical RIGHT side visible, facing frame right.",
        "back": "Direct 180-degree back view, facing away; no face visible, no head turn.",
    },
    "scenes": {
        "left": "pan 90 degrees left from main",
        "right": "pan 90 degrees right from main",
        "reverse": "pan 180 degrees from main to the space behind the original camera",
    },
    "props": {
        "side": "Orbit the camera 90 degrees towards frame right from the original camera, full object.",
        "back": "Orbit the camera 180 degrees from the original camera, full rear surface.",
        "detail": "Macro close-up only of the specified identifying detail, retaining context at its edges.",
    },
}
NO_FACES = ("No people, hands, body parts, silhouettes or human faces anywhere, including "
            "photos, portraits, posters, stickers, screens and reflections.")


class Loader(yaml.SafeLoader):
    """不允许重复键悄悄覆盖背面设计、ID 或目标路径。"""

    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep=deep)
        if len(result) != len(node.value):
            raise ValueError(f"YAML 第 {node.start_mark.line + 1} 行附近有重复键")
        return result


def mapping(value, label):
    if not isinstance(value, dict) or not all(isinstance(k, str) for k in value):
        raise ValueError(f"{label} 必须是以字符串为键的映射")
    return value


def read_yaml(path):
    return mapping(yaml.load(path.read_text(encoding="utf-8"), Loader=Loader), path)


def required(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} 缺失或为空")
    return value.strip()


def identify(key):
    """只接受主图 ID；绝不把视角或其他处理后的图片再次当作主图。"""
    key = required(key, "id")
    if re.fullmatch(r"CHAR-(?:[0-9]{3}|GRP-[0-9]{2,})-L(?!00)[0-9]{2}", key):
        return "looks", key[:-2] + "01"
    match = re.fullmatch(r"((SCENE|PROP)-[0-9]{3})(?:-[A-Za-z0-9_]+)*", key)
    if match and "-v-" not in key and not key.endswith("-mesh"):
        return ("scenes", match[1]) if match[2] == "SCENE" else ("props", key)
    raise ValueError(f"非法主图 ID（不能是角度、处理图或路径）：{key}")


def relative(key):
    folder, _ = identify(key.removesuffix("-mesh").split("-v-", 1)[0])
    if key.endswith("-mesh") and folder != "looks":
        raise ValueError(f"{key}：非法处理图")
    return Path("assets", folder, key + ".png")


class Inventory:
    """本地与登记双端一致才算就绪；仅两端均无记录时可安排生成。"""

    def __init__(self, root):
        self.root = root
        self.registries = {}

    def lookup(self, key):
        rel = relative(key)
        path = self.root / rel
        registry = path.parent / "cdn_urls.json"
        if path.resolve() != path or registry.resolve() != registry:
            raise ValueError(f"{key}：资产路径或登记表含符号链接")
        if registry not in self.registries:
            data = json.loads(registry.read_text(encoding="utf-8")) if registry.exists() else {}
            self.registries[registry] = mapping(data, registry)
        entries = self.registries[registry]
        if not path.exists() and key not in entries:
            return None
        if not path.is_file() or not path.stat().st_size:
            raise ValueError(f"{key}：登记与本地不符，缺图或空文件 {rel}")
        if key not in entries:
            raise ValueError(f"{key}：本地已有图但未登记，请先验收、上传并补齐 {registry}")
        entry = mapping(entries[key], key)
        if entry.get("local") not in (path.name, str(rel), str(path)):
            raise ValueError(f"{key}：登记 local 应对应 {rel}")
        url = required(entry.get("tos_url"), f"{key}.tos_url")
        parsed = urlsplit(url)
        parts = unquote(parsed.path).split("/")
        if (not url.startswith("https://") or not parsed.hostname or parsed.username is not None
                or re.search(r"[?#\\\s]", url) or ".." in parts
                or parts[-3:] != [rel.parent.name, self.root.name, path.name]):
            raise ValueError(f"{key}：tos_url 须为本项目本图的永久 HTTPS URL（无签名参数）")
        return url

    def require(self, key):
        url = self.lookup(key)
        if not url:
            raise ValueError(f"{key}：缺图且未登记，请先完成并验收 {relative(key)}，再上传登记")
        return url


def design_for(assets, key, folder, base):
    entry = mapping(assets.get(key), f"{key} 设计")
    delta = ""
    if folder == "scenes" and key != base:
        if set(entry) != {"delta"}:
            raise ValueError(f"{key} 仅填写 delta，机位、方位与陈设复用 {base}")
        delta = required(entry["delta"], f"{key}.delta")
        entry = mapping(assets.get(base), f"{base} 基准场景设计")
    anchor = required(entry.get("anchor"), f"{key}.anchor")
    views = mapping(entry.get("views"), f"{key}.views")
    angles = VIEWS[folder]
    if set(views) != set(angles):
        raise ValueError(f"{key}.views 必须完整设计四面：{', '.join(angles)}")
    views = {v: required(views[v], f"{key}.{v}") for v in angles}
    props = mapping(entry.get("props", {}), f"{key}.props")
    for prop, info in props.items():
        if folder == "props" or identify(prop)[0] != "props":
            raise ValueError(f"{key} 不得引用 {prop}")
        info = mapping(info, prop)
        required(info.get("contact"), f"{key}.{prop}.contact（物理接触面）")
        visible = info.get("visible")
        if not isinstance(visible, list) or not visible or not all(v in angles for v in visible):
            raise ValueError(f"{key}.{prop}.visible 需明确列出可见角度")
    # A reverse cut from the far door is not a pan from the first door.
    stations = mapping(entry.get("stations", {}), f"{key}.stations")
    if stations and (folder != "scenes" or not set(stations) <= set(angles[1:])):
        raise ValueError(f"{key} 仅场景补角可指定 stations.left/right/reverse")
    for angle, station in stations.items():
        required(station, f"{key}.stations.{angle}")
    return anchor, views, props, delta, stations


def references(key, folder, base, view):
    primary = view == VIEWS[folder][0]
    if key == base:
        return [] if primary else [key]
    if primary:
        return [base]
    same = f"{base}-v-{view}"
    return [base, key, same] if folder == "looks" else [same, key, base]


def edit_prompt(folder, view, ratio, anchor, views, delta, contacts, variant, station=None):
    # 不拼接主图原 prompt，避免将“正面看镜头”等指令带进侧/背面。
    frame = "Horizontal 16:9" if ratio == "16:9" else "Vertical 9:16"
    turn = TURN[folder][view]
    if folder == "scenes":
        anchor = f"Original MAIN camera and set (map only, not the requested viewpoint): {anchor}"
    parts = [anchor, "Target surface only: " + views[view], *contacts]
    parts.append("One image, one viewpoint. No collage, mirror flip or extra copies. "
                 "Keep physical handedness and occlusion. Show only specified visible lettering "
                 "verbatim, Chinese in Simplified Chinese; otherwise no text.")
    body = " ".join(parts)
    if folder == "looks":
        source = ("Use image 1 for identity, image 2 for the approved current outfit and state, "
                  "image 3 for same-angle identity only." if variant else "Match the approved outfit.")
        return (f"SAME person as the reference image. Keep the SAME face wherever visible. {source} "
                f"{turn} Single full body from head to toe including shoes, clean white studio background. "
                f"Keep build, proportions, hairstyle and garment construction. {body} "
                f"{frame}, photorealistic studio lighting, natural textures, NOT anime.")
    if folder == "props":
        return ("Prop reference photograph, single object isolated on warm neutral silk background, "
                "dramatic product lighting with soft shadows. ONE single identical object at rest "
                f"on the silk. Preserve material, geometry, wear and scale. {turn} {body} {NO_FACES} "
                f"{frame}, detailed single product photograph.")
    compass = "; ".join(f"{v}: {desc}" for v, desc in views.items())
    action = (f"Keep image 1's exact {view} framing; do not rotate again. Apply ONLY this change from image 2: {delta}. "
              "Image 3 is the original main view for orientation, not framing."
              if variant else "Change only camera heading, not the set or lighting.")
    position = f"Fixed optical center, height, lens and horizon. Target heading relative to MAIN: {turn}."
    if station:
        position = f"Camera station and heading: {station}. Preserve lens, height and horizon."
        if not variant:
            action = "Move only the camera as specified; keep all world positions and lighting."
    return ("Same scene as the reference image, keep the layout, architecture, signage and structures "
            f"exactly. World map for orientation only (no extra panels): {compass}. {body} "
            f"Only render this target camera: {action} {position} "
            f"Only permanent fixtures, no story props. {NO_FACES} {frame}. "
            "Empty environment, no people, no human figures, architectural and environmental reference only.")


def spec_ratio(root):
    spec = root / "制片规范.md"
    if not spec.exists():
        return None
    text = spec.read_text(encoding="utf-8")
    ratios = set(re.findall(r"""^\s*(?:[>|]\s*)?(?:aspect_ratio|画幅(?:比例)?)[\s:：|"'*]+(16:9|9:16)""",
                            text.replace(chr(96), "").replace("*", ""), re.M))
    if len(ratios) > 1:
        raise ValueError("制片规范.md 画幅冲突")
    return next(iter(ratios), None)


def base_items(root, batch):
    declared = batch.get("project_root")
    if declared is not None and Path(required(declared, "project_root")).expanduser().resolve() != root:
        raise ValueError("批次 project_root 与 --project-root 不一致")
    if not isinstance(batch.get("items"), list) or not batch["items"]:
        raise ValueError("主图批次必须含非空 items 列表")
    result = {}
    for item in batch["items"]:
        key = required(mapping(item, "items[]").get("id"), "items[].id")
        identify(key)
        if key in result:
            raise ValueError(f"重复的主图 ID：{key}")
        result[key] = item
    return result


def image_settings(key, config, ratio):
    """补角只带明确的像素值。档位在不同引擎的实际尺寸不同，不能猜测或自动升档。"""
    settings = {k: config[k] for k in ("model", "size", "tier", "quality") if config.get(k)}
    minimum = video_defaults(aspect_ratio=ratio)["image_resolution"].replace("×", "x")
    value = settings.get("size", "" if "tier" in settings else minimum)
    size = str(value).lower().replace("×", "x").strip()
    if not re.fullmatch(r"[1-9][0-9]{2,4}x[1-9][0-9]{2,4}", size):
        raise ValueError(f"{key}.size 必须确认明确像素（例如 {minimum}），不能仅靠档位推断或自动升档")
    w, h = map(int, size.split("x"))
    min_w, min_h = map(int, minimum.split("x"))
    x, y = map(int, ratio.split(":"))
    if (w < min_w or h < min_h or w % 16 or h % 16 or abs(w*y - h*x)*100 > h*x):
        raise ValueError(f"{key}.size {size} 应为 16 倍数、至少 {minimum} 且符合 {ratio}（误差 ≤1%）")
    return dict(settings, size=size)


def build(root, assets, batch=None, ids=None, plan=False):
    root = assert_valid_drama_project_root(root)
    assets = mapping(assets, "设计清单 assets")
    if batch is None and not plan:
        raise ValueError("输出增量批次须提供 --yaml；无图设计审核请用 --plan")
    sources = base_items(root, batch) if batch is not None else {k: {} for k in assets}
    keys = ids if ids is not None else list(sources)
    if not keys or len(set(keys)) != len(keys):
        raise ValueError("资产列表为空或 --ids 重复")
    inventory = Inventory(root)
    project_ratio = spec_ratio(root)
    items, rows = [], []
    for key in keys:
        folder, base = identify(key)
        if key not in sources:
            raise ValueError(f"输入中没有指定主图：{key}")
        item = sources[key]
        if batch is not None:
            required(item.get("prompt_en") or item.get("prompt"), f"{key}.prompt")
            if item.get("output") not in (str(relative(key)), str(root / relative(key))):
                raise ValueError(f"{key}.output 必须指向 {relative(key)}")
        config = {**(batch or {}), **item}
        raw_ratio = config.get("ratio", project_ratio or "9:16")
        # 与 gpt_image._norm_ratio 一致：无引号 16:9 会被 PyYAML 读作 16*60+9=969。
        if isinstance(raw_ratio, int) and not isinstance(raw_ratio, bool):
            raw_ratio = f"{raw_ratio // 60}:{raw_ratio % 60}"
        ratio = normalize_ratio(raw_ratio, default="")
        if ratio not in ("9:16", "16:9") or (project_ratio and project_ratio != ratio):
            raise ValueError(f"{key}.ratio 必须为制片规范指定的 9:16 或 16:9")
        settings = image_settings(key, config, ratio)
        anchor, views, props, delta, stations = design_for(assets, key, folder, base)
        for view in VIEWS[folder]:
            primary = view == VIEWS[folder][0]
            target = view_stem(key, view)
            refs = references(key, folder, base, view)
            contacts = []
            for prop, info in props.items():
                if view in info["visible"]:
                    refs.append(prop)
                    contacts.append(f"Image {len(refs)}: {info['contact']}.")
            engine = default_engine("image_gen")
            limit = {"gpt-image": 16, "seedream": 10}.get(engine)
            if not limit or len(refs) > limit:
                raise ValueError(f"{target} 不支持 {engine} 或超过其 {limit} 张参考图限制，不得截断")
            prompt = views[view] if primary else edit_prompt(
                folder, view, ratio, anchor, views, delta, contacts, key != base, stations.get(view))
            output = str(relative(target))
            if plan:
                row = dict(id=target, view=view, output=output, ratio=ratio, requires=refs, prompt=prompt)
                if not primary:
                    row.update(settings)
                try:
                    row["status"] = "ready" if inventory.lookup(target) else "missing"
                except ValueError as exc:
                    row.update(status="blocked", reason=str(exc))
                rows.append(row)
                continue
            if primary:
                inventory.require(key)
                # 旧批次可以未写引用；如有，必须与登记及本角度允许的资产匹配。
                source_refs = item.get("image_urls") or item.get("image_url") or []
                if isinstance(source_refs, str):
                    source_refs = [source_refs]
                allowed = [inventory.require(k) for k in refs]
                if not isinstance(source_refs, list) or any(u not in allowed for u in source_refs):
                    raise ValueError(f"{key}.image_urls 有错基准或未声明可见/接触面的道具")
            elif not inventory.lookup(target):
                items.append(dict(id=target, output=output, ratio=ratio, **settings,
                                  image_urls=[inventory.require(k) for k in refs], prompt=prompt))
    if plan:
        counts = {s: sum(r["status"] == s for r in rows) for s in ("ready", "missing", "blocked")}
        main = sum(r["status"] == "missing" and r["view"] in ("main", "front") for r in rows)
        return dict(project_root=str(root), summary=dict(assets=len(keys), total=len(rows), **counts,
                    missing_main=main, missing_views=counts["missing"] - main), plan=rows)
    return dict(project_root=str(root), items=items)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, type=Path, help="dramas/<剧名>")
    parser.add_argument("--yaml", type=Path, help="主图 image_batch_*.yaml（仅 --plan 可省略）")
    parser.add_argument("--design", type=Path, help="默认 <项目>/资产/四视图.yaml")
    parser.add_argument("--ids", help="逗号分隔的主图 ID；先选基准，验收登记后再选衍生")
    parser.add_argument("--plan", action="store_true", help="仅审核设计和缺口，无需图片，不输出 items")
    args = parser.parse_args()
    try:
        design = read_yaml(args.design or args.project_root / "资产/四视图.yaml")
        ids = [k.strip() for k in args.ids.split(",")] if args.ids is not None else None
        result = build(args.project_root, design.get("assets"),
                       read_yaml(args.yaml) if args.yaml else None, ids, args.plan)
        print(yaml.safe_dump(result, allow_unicode=True, sort_keys=False, width=110), end="")
    except (ValueError, RuntimeError, OSError, yaml.YAMLError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
