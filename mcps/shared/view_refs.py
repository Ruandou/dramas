#!/usr/bin/env python3
"""单镜 / 单段选图。view_refs 只选方向，不改变形象、场景状态或引用顺序。

python3 mcps/shared/view_refs.py --project-root dramas/剧名 --input EP01_segments.draft.yaml
只读本地 registry，输出新 YAML；不访问网络、不改输入、不推断 URL。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit


# 每组第一个方向复用原文件名。-v- 只表示视角，不是时段、造型或新资产 ID。
VIEWS = {
    "looks": ("front", "left", "right", "back"),
    "scenes": ("main", "left", "right", "reverse"),
    "props": ("front", "side", "back", "detail"),
}
_FIELDS = {"looks": "look_urls", "scenes": "scene_urls", "props": "prop_urls"}
_ROLES = {"looks": "character", "scenes": "scene", "props": "prop"}
_IDS = {
    "looks": re.compile(r"CHAR-(?:[0-9]{3}|GRP-[0-9]{2,})-L(?!00)[0-9]{2}"),
    "scenes": re.compile(r"SCENE-[0-9]{3}(?:-[a-zA-Z0-9_]+)*"),
    "props": re.compile(r"PROP-[0-9]{3}(?:-[a-zA-Z0-9_]+)*"),
}
_SHEET = re.compile(
    r"sheet|gallery|board|grid|contact|collage|montage|(?:4|four|multi)[-_ ]?views?|2x2|四视图|四宫格|拼图",
    re.I,
)


def _category(asset_id: str) -> str:
    if isinstance(asset_id, str) and not _SHEET.search(asset_id):
        for category, pattern in _IDS.items():
            if pattern.fullmatch(asset_id):
                if category in ("scenes", "props") and any(
                    part.lower() in (*VIEWS[category], "mesh", "v") for part in asset_id.split("-")[2:]
                ):
                    break
                return category
    raise ValueError(f"非法逻辑 ID {asset_id!r}（不要附加视角、mesh 或拼图后缀）")


def view_stem(asset_id: str, view: str) -> str:
    """从形象 / 场景（可带状态）/ 道具 ID 得到单视图 stem，不含 mesh 后缀。"""
    allowed = VIEWS[_category(asset_id)]
    if view not in allowed:
        raise ValueError(f"{asset_id} 视角 {view!r} 非法，应为 {'/'.join(allowed)}")
    return asset_id if view == allowed[0] else f"{asset_id}-v-{view}"


def _filename(value: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError("素材路径或 URL 必须是非空字符串")
    if value.startswith("data:"):
        return ""  # 旧项目的内嵌图没有文件名，不能用于显式选图
    return unquote(urlsplit(value).path.rsplit("/", 1)[-1])


def _target_stem(key: str, view: str, name: str, scene_id: str | None) -> str:
    """从原文件名保留状态和已有后缀；显式带状态的 key 必须逐字相符。"""
    category = _category(key)
    if not name.endswith(".png"):
        raise ValueError(f"{key} 需要单视图 .png")
    stem = name[:-4]
    suffix = "-mesh" if category == "looks" and stem.endswith("-mesh") else ""
    source, sep, angle = stem.removesuffix(suffix).partition("-v-")
    if category == "scenes":
        base = source[:9]  # SCENE-###
        if key not in (base, source) or scene_id not in (None, base, source):
            raise ValueError(f"{key} / refs.scene_id 与 {name} 的地点或状态不符")
    if _category(source) != category or (category != "scenes" and source != key):
        raise ValueError(f"{key} 与 {name} 的 ID 不符")
    if sep and angle not in VIEWS[category][1:]:
        raise ValueError(f"{name} 视角后缀非法")
    return view_stem(source, view) + suffix


def _registered_url(root: Path, cache: dict, category: str, stem: str) -> str:
    path = root / "assets" / category / "cdn_urls.json"
    if category not in cache:
        try:
            cache[category] = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise ValueError(f"无法读取 {path}: {exc}") from exc
    registry = cache[category]
    entry = registry.get(stem) if isinstance(registry, dict) else None
    url = entry.get("tos_url") if isinstance(entry, dict) else None
    if not isinstance(url, str) or not url:
        raise ValueError(f"{path} 缺 {stem}.tos_url，禁止回退基准图")
    parts = urlsplit(url)
    if (not url.startswith("https://") or not parts.hostname or parts.username is not None
            or re.search(r"[?#\\\s]", url) or ".." in unquote(parts.path).split("/")
            or _filename(url) != stem + ".png"):
        raise ValueError(f"{path} 的 {stem}.tos_url 不是对应的永久 HTTPS 单图 URL")
    # TOS 可以带 key_prefix，但末三级固定为类别、剧名、文件名。自定义 CDN 无此路径约定。
    if (re.search(r"(?:^|\.)tos[-.][a-z0-9.-]+\.volces\.com$", parts.hostname.rstrip("."))
            and unquote(parts.path).split("/")[-3:] != [category, root.resolve().name, stem + ".png"]):
        raise ValueError(f"{path} 的 {stem}.tos_url 指向错误的项目或素材类别")
    if entry.get("local") and _filename(entry["local"]) != stem + ".png":
        raise ValueError(f"{path} 的 {stem}.local 与 tos_url 文件名不符")
    return url


def _check_roles(api: dict, assets: dict, bindings: dict) -> None:
    roles = api.get("content_roles")
    subjects = api.get("subjects")
    if not isinstance(roles, list) or not roles:
        raise ValueError("选图需要 api.content_roles 列表")
    if subjects is not None and (not isinstance(subjects, list) or len(subjects) != len(roles)):
        raise ValueError("api.subjects 与 content_roles 数量不一致")
    used = set()
    for i, role in enumerate(roles):
        key = role.get("file") if isinstance(role, dict) else None
        frame = key in ("first_frame", "last_frame") and assets.get(key)
        if not isinstance(key, str) or (not frame and key not in bindings) or key in used:
            raise ValueError(f"content_roles[{i}].file {key!r} 重复或未映射到素材")
        valid_roles = ("reference_image", key) if frame else ("reference_image",)
        if role.get("role") not in valid_roles or role.get("label") != f"图{i+1}":
            raise ValueError(f"{key} 必须绑定 reference_image，label 应为图{i+1}")
        if subjects is not None:
            s = subjects[i]
            if (not isinstance(s, dict) or s.get("id") != key or s.get("file", key) != key
                    or (not frame and s.get("role") != _ROLES[bindings[key]])):
                raise ValueError(f"api.subjects[{i}] 与 content_roles 的 {key} 顺序、ID 或类型不符")
        used.add(key)
    if bindings.keys() - used:
        raise ValueError(f"素材未绑定到 content_roles: {sorted(bindings.keys() - used)}")


def requires_views(root: Path | None, cache: dict | None = None) -> bool:
    """新项目必须明确选角。旧剧即使在做迁移设计，也不改变已交付稿语义。"""
    if cache is None:
        cache = {}
    if root is None:
        return False
    if "required" not in cache:
        spec = root / "制片规范.md"
        try:
            text = spec.read_text(encoding="utf-8") if spec.is_file() else ""
        except OSError as exc:
            raise ValueError(f"无法核对 {spec}: {exc}") from exc
        entries = re.findall(r"(?m)^[ \t]*asset_views[ \t]*:[ \t]*([^#\n]*)", text)
        if entries and (len(entries) != 1 or entries[0].strip().strip("\"'") != "four"):
            raise ValueError("制片规范的 asset_views 只允许唯一声明 four")
        cache["required"] = bool(entries)
    return cache["required"]


def _process(item: dict, root: Path | None, cache: dict, *, resolve: bool) -> dict:
    if not isinstance(item, dict):
        raise ValueError("镜头或段落必须是字典")
    assets = item.get("assets") or {}
    api = item.get("api") or {}
    if not isinstance(assets, dict) or not isinstance(api, dict):
        raise ValueError("assets / api 必须是字典")
    if "view_refs" in item or "view_refs" in api:
        raise ValueError("view_refs 必须写在 assets 下")
    if isinstance(api.get("content_roles"), list) and len(api["content_roles"]) > 6:
        raise ValueError("每镜 / 段 api.content_roles 最多 6 张参考图")
    views = assets.get("view_refs", {})
    if not isinstance(views, dict):
        raise ValueError("assets.view_refs 必须是逻辑 ID → 单个视角的映射")
    required = requires_views(root, cache)

    # 即便漏写 sidecar 也要挡住展示图和未声明的 -v- 引用。其他旧写法原样保留。
    bindings = {}
    result = dict(assets)
    for frame in ("first_frame", "last_frame"):
        if assets.get(frame):
            name = _filename(assets[frame])
            if _SHEET.search(name) or "-v-" in name:
                raise ValueError(f"{frame} 不可使用多格展示图或视角素材替代关键帧")
    for category, field in _FIELDS.items():
        urls = assets.get(field) or {}
        if not isinstance(urls, dict):
            raise ValueError(f"assets.{field} 必须是映射")
        if views and category == "scenes" and len(urls) > 1:
            raise ValueError("每镜 / 段只能选一个场景、一个状态和一个角度")
        for key, value in urls.items():
            name = _filename(value)
            if _SHEET.search(name):
                raise ValueError(f"{key} 禁止传入多格展示图 {name}")
            if (required or "-v-" in name or "-v-" in str(key)) and key not in views:
                raise ValueError(f"{key} 的 {name} 缺少 assets.view_refs 选图声明")
            if views:
                if _category(key) != category:
                    raise ValueError(f"{key} 放错素材表 assets.{field}")
                bindings[key] = category
        if resolve and urls:
            result[field] = dict(urls)  # YAML 锚点可能让不同段共享同一张 URL 表
    if not views:
        if required and api.get("content_roles"):
            _check_roles(api, assets, {})
        return item
    _check_roles(api, assets, bindings)
    refs = item.get("refs") or {}
    if not isinstance(refs, dict):
        raise ValueError("refs 必须是字典")
    for key in views:
        if key not in bindings:
            raise ValueError(f"assets.view_refs 的 {key} 在 *_urls 中无对应项")
    for key, category in bindings.items():
        # 一个键选图后同镜全部 URL 都会传给引擎；未选的基准图也要查登记，但不替换。
        view = views.get(key, VIEWS[category][0])
        replace = resolve and key in views
        field = _FIELDS[category]
        value = assets[field][key]
        name = _filename(value)
        stem = _target_stem(key, view, name, refs.get("scene_id"))
        if not replace and name != stem + ".png":
            raise ValueError(f"{key} 视角 {view} 应对应 {stem}.png，实际为 {name}")
        if root is not None:
            url = _registered_url(root, cache, category, stem)
            if replace:
                result[field][key] = url
            elif value != url:
                raise ValueError(f"{key} URL 与登记的 {stem}.tos_url 不一致")
    return dict(item, assets=result)


def check_view_refs(items: list, project_root: Path | str | None = None) -> list[str]:
    """G5 和提交共用。传入项目根时还会全量核验本地 registry，不联网。"""
    if not isinstance(items, list):
        return ["shots / segments 必须是列表"]
    cache = {}
    errors = []
    for i, item in enumerate(items):
        try:
            _process(item, Path(project_root) if project_root is not None else None, cache, resolve=False)
        except ValueError as exc:
            label = (item.get("shot_id") or item.get("segment_id")) if isinstance(item, dict) else None
            errors.append(f"{label or f'[{i}]'}: {exc}")
    return errors


def check_scene_states(shots: list, segments: list) -> list[str]:
    """G5 对照两份稿：同段允许转机位，不能丢掉夜景等只在文件名里出现的状态。"""
    def selected(item):
        return (item.get("assets") or {}).get("view_refs")

    if not any(map(selected, shots)) and not any(map(selected, segments)):
        return []

    def state(item):
        assets = item.get("assets") or {}
        urls = assets.get("scene_urls") or {}
        if not urls:
            return None
        name = _filename(next(iter(urls.values())))
        return name.removesuffix(".png").partition("-v-")[0] if name.startswith("SCENE-") else None

    errors = []
    index = {shot["shot_id"]: shot for shot in shots if isinstance(shot.get("shot_id"), str)}
    for seg in segments:
        ids = seg.get("shot_ids")
        if not isinstance(ids, list) or not ids or not all(isinstance(s, str) and s in index for s in ids):
            errors.append(f"{seg.get('segment_id')} 无法按 shot_ids 对照镜头: {ids!r}")
            continue
        members = [seg] + [index[sid] for sid in ids]
        if not any(map(selected, members)):
            continue
        seg_state = state(seg)
        shot_states = {s for shot in members[1:] if (s := state(shot))}
        # 特写等可以不传场景图；但只要有一镜实际绑定过场景，合段就不能把它丢掉。
        if shot_states and not seg_state:
            errors.append(f"{seg.get('segment_id')} 缺 scene_urls，无法保留镜头场景状态: {sorted(shot_states)}")
            continue
        states = shot_states | ({seg_state} if seg_state else set())
        if len(states) > 1:
            errors.append(f"{seg.get('segment_id')} 与所含镜头的场景或状态不一致: {sorted(states)}")
    return errors


def pinned_urls(item: dict) -> dict:
    """显式选图后的 URL 不再按逻辑 ID 从旧 image_cdn_registry 覆盖。

    CLI 在整批提交前先校验项目 registry。单独构建请求体时仍核验文件名和图序。
    """
    _process(item, None, {}, resolve=False)
    assets = item.get("assets") or {}
    if not assets.get("view_refs"):
        return {}
    return {key: url for field in _FIELDS.values() for key, url in (assets.get(field) or {}).items()}


def resolve_view_refs(data: dict, project_root: Path | str) -> dict:
    """解析一集，返回新文档；失败不返回部分结果。未选择的项不变。"""
    if not isinstance(data, dict) or not ("shots" in data or "segments" in data):
        raise ValueError("需要包含 shots 或 segments 的单集文档")
    cache = {}
    result = dict(data)
    for field in ("shots", "segments"):
        if field not in data:
            continue
        if not isinstance(data[field], list):
            raise ValueError(f"{field} 必须是列表")
        result[field] = []
        for i, item in enumerate(data[field]):
            try:
                result[field].append(_process(item, Path(project_root), cache, resolve=True))
            except ValueError as exc:
                raise ValueError(f"{field}[{i}]: {exc}") from exc
    return result


def load_episode_yaml(text: str) -> dict:
    """启用选图时拒绝重复键，避免 YAML 默认的后值覆盖前值。"""
    import yaml

    if "view_refs" not in text:
        return yaml.safe_load(text)

    class Loader(yaml.SafeLoader):
        def construct_mapping(self, node, deep=False):
            seen = set()
            for key, _ in node.value:
                if isinstance(key, yaml.ScalarNode):
                    if key.value in seen:
                        raise yaml.YAMLError(f"第 {key.start_mark.line+1} 行重复键 {key.value!r}")
                    seen.add(key.value)
            return super().construct_mapping(node, deep=deep)

    return yaml.load(text, Loader=Loader)


def resolve_yaml(text: str, project_root: Path | str) -> str:
    """只在 YAML 的标量位置替换 URL，保留忠实度证明、警告注释和对白的原始排版。"""
    import yaml

    data = load_episode_yaml(text)
    result = resolve_view_refs(data, project_root)
    if data == result:
        return text
    root = yaml.compose(text, Loader=yaml.SafeLoader)
    edits = {}

    def child(node, name):
        for k, v in node.value:
            if k.value == name:
                return v
        raise ValueError(f"请显式填写 {name}，不要从 YAML 合并键继承待选图的 URL")

    for field in ("shots", "segments"):
        for i, item in enumerate(result.get(field, [])):
            if item == data[field][i]:
                continue
            assets = child(child(root, field).value[i], "assets")
            for key in item["assets"]["view_refs"]:
                table = _FIELDS[_category(key)]
                node = child(child(assets, table), key)
                span = node.start_mark.index, node.end_mark.index
                edits[span] = json.dumps(item["assets"][table][key], ensure_ascii=False)
    for (start, end), url in sorted(edits.items(), reverse=True):
        text = text[:start] + url + text[end:]
    if load_episode_yaml(text) != result:
        raise ValueError("URL 替换校验失败，请勿在不同镜头 / 段间复用待选图的 YAML 锚点")
    return text


def main() -> int:
    import yaml
    from project_task_archive import assert_valid_drama_project_root

    parser = argparse.ArgumentParser(description="按 assets.view_refs 只读解析单集单视图 URL，不上传或提交")
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--input", required=True, type=Path, help="shots 或 segments YAML 草稿")
    parser.add_argument("--output", type=Path, help="新 YAML 文件（拒绝覆盖）；默认写到 stdout")
    args = parser.parse_args()
    try:
        root = assert_valid_drama_project_root(args.project_root)
        output = resolve_yaml(args.input.read_text(encoding="utf-8"), root)
        if args.output:
            with args.output.open("x", encoding="utf-8") as out:
                out.write(output)
        else:
            sys.stdout.write(output)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        print(f"选图失败: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
