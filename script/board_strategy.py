#!/usr/bin/env python3
"""按形象和镜头规划角色板，校验一次出图样板。只读；不替换正式定装或发起生成。"""
from __future__ import annotations

import argparse
import io
import json
from pathlib import Path
import re

from PIL import Image
import yaml

if __package__:
    from . import character_boards as boards, extract_prompt
else:
    import character_boards as boards
    import extract_prompt

pv, blocking = boards.pv, boards.blocking
require, read, digest = blocking.require, blocking.read, blocking.digest
METHODS = {
    "lead": "主角近景 G，常规露脸 I",
    "supporting": "重要配角优先 I，关键反应 G",
    "complex": "G 独立分图，复核侧别",
    "standard": "常规 H，按镜升级",
    "extra": "群演优先 H，不默认补特写",
}
NEEDS = ("face", "back", "left", "right", "emotion", "reverse", "detail")
LAYOUT = "Produce ONE wide horizontal 2.26:1 professional casting turnaround sheet, FOUR equal-width columns of the SAME fictional adult, no other people. Left to right: (1) tightly framed front face close-up including complete hair, bun, ears and chin, cut below collar; (2) full figure straight FRONT; (3) full figure strict 90-degree SIDE profile, nose and feet pointing toward screen {direction}; (4) full figure straight BACK, no face or head turn. Three full figures upright at identical scale and stance from crown to soles, occupying 94% of canvas height, complete shoes, common ground line with a slim margin. Fine light-grey vertical hairline separators at 25%, 50%, 75%. No titles, labels, letters, numerals or border. The same hairline, bun, body proportions, footwear, fabric, seams, hems and folds in all views."
VERTICAL = "Vertical 9:16, single person, solo, standing upright facing the camera, entire figure from head to toe with full shoes shown and clear white margin above and below."
STUDIO = ("Photorealistic costume reference, wide shot showing entire figure from head to toe "
          "with feet and shoes clearly visible at the bottom edge of the frame, single person "
          "standing upright facing the camera, plain white background, clean flat studio lighting. "
          "Full body fully visible, not cropped.")


ORDER = "HIG"


def choose(tier, signals, *, close=False, back=False, speaker=False, visible=False,
           paired=False, derived=False, anchor_no_back=False):
    """只使用本人的信号。没有角色证据的手、物特写不触发补脸。"""
    if derived:
        return "G", "衍生造型使用本造型分图，不借用其他定装"
    if tier == "complex":
        return "G", "复杂衣装，锁定非对称细节"
    if signals & {"left", "right", "back"}:
        return "G", "指定侧背细节需独立原图"
    if "emotion" in signals:
        return "G", "关键情绪反应"
    if "reverse" in signals or paired:
        return "G", "连续正反打，保持跨镜身份"
    if back and anchor_no_back:
        return "G", "有锚板背面未通过验收，I 共用背面，改用独立分图"
    if "detail" in signals:
        return "H", "只拍手或物件，不按脸部特写处理"
    if "face" in signals:
        return ("G", "主角明确要求锁脸") if tier == "lead" else ("I", "指定面部辨识")
    if back:
        return "H", "仅背影，未指定服装细节"
    if close and (visible or speaker):
        if tier == "lead":
            return "G", "主角近景表演"
        if tier != "extra" or visible:
            return "I", "近景人物表演"
    if tier in ("lead", "supporting"):
        return "I", "主角常规出镜" if tier == "lead" else "重要配角出镜"
    return "H", "群演常规出镜" if tier == "extra" else "普通角色常规出镜"


def initial_target(row):
    """正式双镜表前，按本人的角色定位与已标镜头中最高要求做一次预算。"""
    needs = row["needs"]
    # 未标注的常规镜仍可能出场，不能凭一条 detail 将主角整套降到 H。
    return choose(row["tier"], set(needs) - {"detail"}, derived=row["identity"] != row["asset"])[0]


def folder_for(root, ep):
    folder = boards.folder_for(root, ep) / "整板实测"
    require(folder.resolve() == folder, "拒绝链接目录")
    return folder


def _cast(root, ep):
    path = root / "剧本" / ep / f"{ep}_shots.yaml"
    if not path.exists():  # 3b-D 允许先于 Stage 5
        return None
    shots = pv.read_yaml(path)["shots"]
    looks = {s["shot_id"]: set(s["refs"].get("look_ids") or []) for s in shots}
    require(len(looks) == len(shots) and all(s.startswith(ep + "-S") for s in looks), "镜表集号或镜号不符")
    return looks


def _plan(asset, spec, cast):
    category, base = pv.identify(asset)
    require(category == "looks" and asset == asset.strip(), f"{asset} 仅限角色形象")
    pv.mapping(spec, asset)
    require(set(spec) <= {"tier", "side", "needs", "reason", "accepted", "anchor_no_back"},
            f"{asset} 策略字段错误")
    accepted = pv.mapping(spec.get("accepted", {}), asset)
    no_back = spec.get("anchor_no_back", False)
    require(type(no_back) is bool and all(k in set(ORDER) and isinstance(v, str)
            and re.fullmatch("[0-9a-f]{64}", v) for k, v in accepted.items()), f"{asset} 验收字段错误")
    require("I" not in accepted or "H" in accepted, f"{asset} I 须同时核验 H 底板")
    tier = spec["tier"]
    side = spec["side"]
    require(tier in METHODS and side in ("left", "right"), f"{asset} 分级或侧别有误")
    needs = pv.mapping(spec.get("needs", {}), asset)
    for view, shots in needs.items():
        require(view in NEEDS and isinstance(shots, list)
                and shots and all(isinstance(s, str) and re.fullmatch(r"S[0-9]{2,}", s) for s in shots)
                and len(shots) == len(set(shots)), f"{asset} 补图须注明镜号")
        if cast is not None:
            require(all(asset in cast.get(s, ()) for s in shots), f"{asset} 补图镜号或出场不符")
    detail = set(needs.get("detail", []))
    require(not ({"left", "right"} & needs.keys()) - {side},
            f"{asset} 指定侧别与板不符，另一侧请单独选角")
    require(not any(detail.intersection(needs.get(k, [])) for k in ("face", "emotion", "reverse")),
            f"{asset} 同一镜不能同时要求看脸和只拍手物")
    return dict(asset=asset, tier=tier, method=METHODS[tier], side=side,
                reason=pv.required(spec["reason"], asset), supplements=list(needs), needs=needs,
                identity=base, accepted=accepted, anchor_no_back=no_back)


def _png(path, sha):
    require(path.stat().st_size <= 30 * 1024**2, f"{path.name} 超出参考图限制")
    raw = read(path)
    require(digest(raw) == sha, f"{path.name} 摘要不符")
    with Image.open(io.BytesIO(raw)) as im:
        require(im.format == "PNG" and not im.is_animated and im.height >= 800
                and im.width * im.height <= 32_000_000 and 2.18 <= im.width/im.height <= 2.34,
                f"{path.name} 必须为完整横版四格 PNG")
        im.load()
        return list(im.size)


def _casting(row):
    return row["asset"] == row["identity"] and row["tier"] in ("standard", "extra")


def card_text(root, row, keyword):
    require(_casting(row), "仅普通角色和群演的 L01 可用纯卡选角")
    card = root / "资产/角色卡片.md"
    require(card.resolve() == card, "拒绝链接卡片")
    try:
        _, prompt = extract_prompt.extract(card, row["asset"].rsplit("-", 1)[0])
    except SystemExit as exc:
        raise ValueError(str(exc)) from exc
    require(pv.required(keyword, "关键词") in prompt, "关键词不符，需人工核对角色卡")
    return prompt


def reframe(prompt, composition):
    """只替换已知构图模板，保留原卡其余文字；不猜测自定义构图。"""
    if prompt.count(VERTICAL) == 1 and STUDIO not in prompt:
        return prompt.replace(VERTICAL, composition)
    if prompt.startswith(STUDIO) and VERTICAL not in prompt:
        body = prompt[len(STUDIO):]
        for ratio in ("Vertical 9:16, ", "Horizontal 16:9, "):
            body = body.replace(ratio, "")
        return composition + " Plain white background, clean flat studio lighting." + body
    raise ValueError("角色卡构图不是支持的模板，需人工核对，禁止直接提交")


def _attach_samples(root, ep, rows):
    folder = folder_for(root, ep)
    index = folder / "样板记录.json"
    if not index.exists() and not index.is_symlink():
        return
    record = json.loads(read(index))
    require(record["episode"] == ep and record["samples"], "样板集号或记录缺失")
    seen = set()
    for item in record["samples"]:
        key, mode = item["asset"], item["mode"]
        require(key in rows and mode in ("anchor", "text") and mode not in rows[key],
                f"{key} 试样角色、类型或数量不符")
        row = rows[key]
        require(row["side"] == item["side"] and key == row["identity"], f"{key} 试样须对应 L01 和指定侧别")
        if mode == "anchor":
            ref = pv.relative(key)
            require(item["refs"] == [ref.as_posix()] and (root/ref).resolve() == root/ref
                    and digest(read(root/ref)) == item["front_sha256"], f"{key} 原定装变化")
            design = read(folder / "试验设计.json")
            require(digest(design) == record["design_sha256"], "有锚试验设计变化")
            example, = [s for s in json.loads(design)["examples"] if s["id"] == key]
            require(example["ref"] == ref.as_posix() and example["prompt"], f"{key} 锚点错配")
            suffix = "direct"
        else:
            original = card_text(root, row, item["keyword"])
            require(item["refs"] == [] and digest(original.encode()) == item["card_sha256"]
                    and item["prompt"] == reframe(original, item["composition"])
                    and item["composition"].startswith(LAYOUT.format(direction=row["side"].upper())[:-1]),
                    f"{key} 纯卡来源、侧别或提示词不符")
            suffix = "card"
        path = folder / f"{key}-{suffix}.png"
        sha = item["sha256"]
        require(sha not in seen, "样板内容重复")
        seen.add(sha)
        size = _png(path, sha)
        require(size == item["size"], f"{key} 尺寸变化")
        row[mode] = dict(src=path.relative_to(root/"docs").as_posix(), size=size,
                         sha256=sha, status=pv.required(item["status"], "验收说明"))


def load_strategy(root, ep):
    folder_for(root, ep)
    path = root / "资产/角色制板.yaml"
    if not path.exists() and not path.is_symlink():
        return []
    require(path.resolve() == path, "拒绝链接配置")
    config = pv.read_yaml(path)
    if ep not in config:
        return []
    looks = pv.mapping(config[ep], ep)
    cast = _cast(root, ep)
    if cast is not None:
        require(set(looks) == set().union(*cast.values()), "制板清单与本集形象不符")
        cast = {key.split("-")[1]: values for key, values in cast.items()}
    rows = {key: _plan(key, spec, cast) for key, spec in looks.items()}
    _attach_samples(root, ep, rows)
    return list(rows.values())


def trial_clips(root, ep, segment, boards, strategy):
    require(re.fullmatch(r"SEG[0-9]{2,}", segment), "段号错误")
    folder = folder_for(root, ep) / segment
    require(folder.resolve() == folder, "拒绝链接目录")
    if not folder.exists():
        return []
    manifest = blocking.build(root, ep, segment, check=True)
    return blocking.verified_clips(folder, manifest, portraits=boards, strategy=strategy)


def load_closeups(root, ep, boards, strategy):
    """先校验原 G/H 双组，再按独立冻结的计划选配 I，不把待回片当成功。"""
    if ep != "EP01":
        return {}
    directory = folder_for(root, ep).parent / "近景实测"
    require(directory.resolve() == directory, "拒绝链接目录")
    if not directory.exists():
        return {}
    import sys
    adapter = str(Path(__file__).resolve().parents[1] / "mcps/minimax/scripts")
    if adapter not in sys.path:
        sys.path.insert(0, adapter)
    import sheet_trials
    result, stock = {}, None
    for shot in ("S10", "S36"):
        folder = sheet_trials.closeup_folder_for(root, ep, shot)
        paths = [folder / f"{g}1.mp4" for g in "GHI"]
        require(not any(p.is_symlink() for p in paths), "拒绝链接试片")
        if not any(p.exists() for p in paths):
            continue
        archive = folder / "assets/tasks_minimax_video.json"
        require(archive.resolve() == archive, "近景归档含链接")
        tasks = json.loads(read(archive))["tasks"]
        if stock is None:
            _, stock = blocking.sheets.inventory(root, ep)
        plan = sheet_trials.prepare_closeup(root, ep, shot, boards=boards, strategy=strategy, stock=stock)
        require(plan == json.loads(read(folder / "plan.json")), "近景对照输入或提示词已变化")
        variants = []
        plans = [plan, plan]
        if paths[2].exists() or any(t["params"]["segment_id"] == f"{ep}-{shot}-I1"
                                    and t["status"] == "succeeded" for t in tasks):
            mixed = sheet_trials.prepare_hybrid(root, ep, shot, boards=boards, strategy=strategy, stock=stock)
            require(mixed == json.loads(read(folder / "plan-I.json")), "I 组计划或基线已变化")
            plans.append(mixed)
        for name, path, current in zip("GHI", paths, plans):
            group, = [v for v in current["variants"] if v["id"] == name]
            sid = f"{ep}-{shot}-{name}1"
            hits = [t for t in tasks if t["params"]["segment_id"] == sid]
            require(len(hits) <= 1, "近景归档重复")
            if not path.exists() and not any(t["status"] == "succeeded" for t in hits):
                continue
            body = sheet_trials.body_for(root, current, name)
            fingerprint = digest(json.dumps(body, sort_keys=True).encode())
            require(len(hits) == 1 and hits[0]["status"] == "succeeded"
                    and hits[0]["params"]["fingerprint"] == fingerprint
                    and hits[0]["local_mp4"] == path.name, f"{sid} 回片归档不符")
            raw = read(path)
            require(raw[4:8] == b"ftyp" and digest(raw) == hits[0]["sha256"], f"{sid} 视频摘要不符")
            clip = dict(round=1, src=path.relative_to(root / "docs").as_posix(), note=group["title"])
            variants.append(dict(id=name, title=group["title"], refs=group["refs"], clips=[clip]))
        if [v["id"] for v in variants[:2]] == ["G", "H"]:
            result[shot] = dict(duration=plan["duration"], variants=variants)
    return result


def proposal(root, row, keyword=None):
    """3b-D 草案，不返回可直接发单的批次。已定装不能通过改关键词变回纯卡。"""
    key, base, side = row["asset"], row["identity"], row["side"]
    stock = pv.Inventory(root)
    front = stock.lookup(key)
    if key != base:
        stock.require(base)
    if row.get("route") in ("reuse", "review-anchor", "review-casting"):
        return dict(route=row["route"], next="先检查现有板，不重复开单。")
    if row.get("route") == "split" or (key == base and initial_target(row) == "G"):
        return dict(route="split", views=["face", "front", side, "back"],
                    next="保留独立原图；按库存复用后仅报缺口，先审侧别和背部。")
    if not front and (key != base or initial_target(row) == "I"):
        return dict(route="front-first", identity=base,
                    next="先审定本造型正面；衍生形象须带 L01 永久地址，不作纯卡。")
    design = pv.read_yaml(root/"资产/四视图.yaml")["assets"]
    anchor, views, props, _, _ = pv.design_for(design, key, "looks", base)
    require(not props, f"{key} 绑定道具，需单独审查接触面并按分图处理")
    layout = LAYOUT.format(direction=side.upper())
    details = " ".join([anchor] + [f"{v.upper()}: {views[v]}" for v in ("front", side, "back")])
    if front:
        refs = [stock.require(base), front] if key != base else [front]
        prompt = ("The SAME person as the reference image. Keep the SAME face. "
                  "Image 1 locks identity. The last reference locks the full costume. "
                  "Match lighting and proportions exactly. White seamless background. "
                  + layout + " " + details)
        return dict(route="anchor", image_urls=refs, prompt=prompt)
    original = card_text(root, row, keyword)
    return dict(route="casting-only", image_urls=[],
                prompt=reframe(original, layout + " " + details))


def plan(root, ep, rows):
    """估算板本身的首轮缺口；不把送审的纯卡样板当成原演员。"""
    ready = {b["asset"]: b for b in boards.load_boards(root, ep)}
    require(ready.keys() <= {r["asset"] for r in rows}, "原板角色集合不符")
    hybrids = boards.load_hybrids(root, ep, rows)
    inventory = pv.Inventory(root)
    for row in rows:
        key, side = row["asset"], row["side"]
        target = initial_target(row)
        row = dict(row, target=target)
        if target == "H" and row.get("anchor") and "H" in row["accepted"]:
            yield dict(**row, route="review-anchor", selected="H", pending=[], review=row["supplements"])
            continue
        if target != "G" and key in hybrids and "I" in row["accepted"]:
            yield dict(**row, route="reuse", selected="I", pending=[], review=[])
            continue
        if key in ready:
            require(ready[key]["views"][2] == side, f"{key} 原板侧别不符")
            yield dict(**row, route="reuse", selected="G", pending=[], review=[])
            continue
        front = inventory.lookup(key)
        if row["identity"] != key:
            inventory.require(row["identity"])
        missing = [v for v in ("front", side, "back") if not inventory.lookup(pv.view_stem(key, v))]
        if target == "G" or (not missing and "anchor" not in row):
            yield dict(**row, route="split", pending=[*missing, "face"], review=row["supplements"])
            continue
        if front:
            route, pending = ("review-anchor", []) if "anchor" in row else ("anchor", ["board"])
        elif target == "H" and _casting(row):
            route, pending = ("review-casting", []) if "text" in row else ("casting-only", ["board"])
        else:
            route, pending = "front-first", ["front", "board"]
        # 首轮先验定装/整板；没有独立特写及重拼验收，I 不能标为就绪。
        followup = ["face", "hybrid"] if target == "I" else []
        yield dict(**row, route=route, pending=pending, after_anchor=followup, review=row["supplements"])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("episode")
    cli.add_argument("--project-root", type=Path, required=True)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="验证角色、镜号、来源与现存拼版")
    cli.add_argument("--id", help="只查看一个形象")
    mode.add_argument("--prompt", action="store_true", help="附带制板草案，不发单")
    cli.add_argument("--keyword", help="未定装 L01 的角色卡专属关键词")
    args = cli.parse_args()
    try:
        root = pv.assert_valid_drama_project_root(args.project_root)
        rows = load_strategy(root, args.episode)
        require(rows, "本集未配置 资产/角色制板.yaml")
        result = list(plan(root, args.episode, rows))
        if args.id:
            result = [row for row in result if row["asset"] == args.id]
            require(result, "所选形象不属于本集")
        if args.prompt:
            require(args.id, "生成草案须指定 --id")
            result[0]["draft"] = proposal(root, result[0], args.keyword)
        if args.check:
            print(f"已核验 {len(result)} 个形象；复用 {sum(r['route']=='reuse' for r in result)} 张原板。未提交。")
        else:
            print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
