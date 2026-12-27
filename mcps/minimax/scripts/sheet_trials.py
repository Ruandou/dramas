"""H3 的单段参考图实验：离线锁定分组，不改动生产 YAML、图床或正片。"""
from __future__ import annotations

import base64
import hashlib
import json
import re
import sys
from pathlib import Path

from media_utils import guess_mime
from prompt_renderer import render
from view_refs import _target_stem, _filename, _category, _FIELDS, view_stem

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "script"))
import reference_sheets as sheets
import blocking_refs

TITLES = {"A": "按段单图", "B": "场景正反双视图", "C": "人物多视图",
          "D": "人物多视图＋场景正反", "E": "人物细节＋完整场景与道具"}
RULE = ("每个图号只指同一个人、同一地点或同一件物品。若图内有多格，只是同一主体的不同观察角度和细部，"
        "并非分镜或多人；逐镜匹配角度。只输出单幅竖屏实拍，不出现拼版、分屏、重复人物、字幕或配乐。")
BLOCKING_RULE = ("图1至4各为同一个人的不同角度，图6是物件细节。图5左、中、右三格依次只对应镜头1、2、3，"
                 "以各格的站位、门框和远近关系为准，第三镜从另一端朝回拍；同一人不重复入画，动作连续。"
                 "只输出单幅竖屏实拍，不出现拼版、分屏、重复人物、字幕或配乐。")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def kind(group, category):
    if category == "looks":
        return {"C": "standard", "D": "standard", "E": "pro"}.get(group)
    if category == "scenes":
        return {"B": "pair", "D": "pair", "E": "standard"}.get(group)
    return "standard" if group == "E" else None


def folder_for(root, ep, segment):
    require(re.fullmatch(r"EP[0-9]{2,}", ep) and re.fullmatch(r"SEG[0-9]{2,}", segment), "集号或段号错误")
    folder = root / "docs" / f"{ep}_拼版" / segment
    require(folder.resolve() == folder, "不允许链接目录")
    return folder


def prepare(root, ep, segment):
    """重新核对母图、来源和拼版，不从用户可编辑的结果页反读提交素材。"""
    folder = folder_for(root, ep, segment)
    pv = sheets.pv
    sid = f"{ep}-{segment}"
    docs = root / "docs"
    doc = pv.read_yaml(root / "剧本" / ep / f"{ep}_segments.yaml")
    item, = [s for s in doc["segments"] if s["segment_id"] == sid]
    settings, api = doc["defaults"], item["api"]
    roles = api["content_roles"]
    keys = [x["file"] for x in roles]
    require(0 < len(keys) <= 6 and len(set(keys)) == len(keys) and
            all(r["role"] == "reference_image" for r in roles) and
            keys == [s["file"] for s in api["subjects"]], "只支持图序明确且没有首尾帧的参考图段")
    duration = item["duration_sec"]
    require(type(duration) is int and 4 <= duration <= 12 and
            duration == sum(x["duration_sec"] for x in api["shots"]), "时长异常")
    require(settings["model"] == "MiniMax-H3" and settings["resolution"] == "768P"
            and settings["ratio"] == "9:16" and settings["generate_audio"] is True, "实验参数不符")
    selection = pv.read_yaml(docs / f"{ep}_选图预案.yaml")
    choices = selection["segments"][sid]
    staging = pv.read_yaml(docs / f"{ep}_走位.yaml")["shots"]
    # 逐组完全相同的文本。避免同一人物有背面图时错误锁成全段背影。
    shots = []
    for key, shot in zip(item["shot_ids"], api["shots"]):
        mark = staging[key.split("-")[1]]
        angles = selection["shots"][key]
        backs = [s["id"] for s in api["subjects"] if s["role"] == "character" and angles.get(s["file"]) == "back"]
        facing = ("本镜" + "、".join(backs) + "背向镜头。") if backs else ""
        shots.append(dict(shot, visual=shot["visual"] + mark["cue"] + mark["keep"] + facing))
    require(len(shots) == len(api["shots"]) == len(item["shot_ids"]), "分段镜号不齐")
    prompt = render("minimax", dict(api, shots=shots, summary=api["summary"] + RULE),
                    prompt_suffix=settings.get("prompt_suffix"), view_refs={k: "reference" for k in keys})
    # 独立复排：不只相信清单里的哈希，保证发出的每一格都来自本剧本集。
    rows = sheets.build(root, ep, check=True)
    _, inventory = sheets.inventory(root, ep)
    require(rows["episode"] == ep, "拼版集号不匹配")
    index = {(r["asset"], r["kind"]): r for r in rows["sheets"]}
    require(len(index) == len(rows["sheets"]), "重复的拼版")
    variants = []
    for group, title in TITLES.items():
        refs, hashes = [], []
        for k in keys:
            category = _category(k)
            name = _filename(item["assets"][_FIELDS[category]][k])
            stem = _target_stem(k, choices[k], name, item.get("refs", {}).get("scene_id"))
            asset = stem.partition("-v-")[0]
            request = kind(group, category)
            row = index.get((asset, request))
            if request == "pair" and not row:
                row = index.get((asset, "standard"))
                require(row and row["views"] == ["main", "reverse"], f"{asset} 缺正反图")
            if request and not row:
                require(any(s["asset"] == asset for s in rows["singles"]), f"{asset} 缺 {request}")
            if row:
                sha = row["sha256"]
                src = f"{ep}_拼版/{asset}-sheet-{row['kind']}-{sha[:12]}.jpg"
                require(re.fullmatch("[0-9a-f]{64}", sha) and src == row["src"], "拼版路径或摘要错误")
                sources = [view_stem(asset, a) for a in row["views"]]
                require(len(set(sources)) >= 2 and sources == row["sources"] and
                        {s: inventory[s]["digest"] for s in sources} == row["source_sha256"],
                        f"{asset} 来源已变化，请重新拼版")
            else:
                src = inventory[stem].get("src")
                require(src, f"{stem} 缺单角图")
                sha = inventory[stem]["digest"]
            path = docs / src
            require(not path.is_symlink() and digest(path.read_bytes()) == sha, f"{src} 文件与摘要不符")
            refs.append(src)
            hashes.append(sha)
        variants.append(dict(id=group, title=title, refs=refs, hashes=hashes))
    require(len({tuple(v["hashes"]) for v in variants}) == len(TITLES), "本段素材不足以区分五组，拒绝重复试拍")
    return dict(segment=segment, episode=ep, keys=keys, variants=variants, prompt=prompt,
                model=settings["model"], ratio=settings["ratio"], resolution=settings["resolution"],
                generate_audio=True, duration=duration)


def prepare_blocking(root, ep, segment):
    """复用 C 的镜头与已冻结的参考顺序；仅改第 5 位及读图说明。"""
    plan = prepare(root, ep, segment)
    control = folder_for(root, ep, segment) / "plan.json"
    require(not control.is_symlink() and json.loads(control.read_text(encoding="utf-8")) == plan,
            "原拼版实验已变更，无法对照")
    board = blocking_refs.load_blocking(root, ep, segment)
    require(board, "本段未生成构图板")
    return with_blocking(plan, board)


def with_blocking(plan, board):
    """组装与回片核对共用同一套图位和读图规则。"""
    baseline, = [v for v in plan["variants"] if v["id"] == "C"]
    refs, hashes = list(baseline["refs"]), list(baseline["hashes"])
    require(len(refs) == len(hashes) == len(plan["keys"]) == 6 and
            plan["keys"][4].startswith("SCENE-") and hashes[4] != board["sha256"]
            and plan["prompt"].count(RULE) == 1, "基线位次或指令不符")
    refs[4], hashes[4] = board["board"], board["sha256"]
    variant = dict(id="F", title="人物多视图＋带人构图", refs=refs, hashes=hashes)
    return dict(plan, variants=[variant], prompt=plan["prompt"].replace(RULE, BLOCKING_RULE))


def portrait_folder_for(root, ep, segment):
    """G 组独立归档；设定板为集级，视频为段级。"""
    import character_boards

    require(re.fullmatch(r"SEG[0-9]{2,}", segment), "段号错误")
    folder = character_boards.folder_for(root, ep) / segment
    require(folder.resolve() == folder, "拒绝链接目录")
    return folder


def prepare_portraits(root, ep, segment):
    """F 尚无回片也可预演；已冻结时不能借更新构图改变 G 的对照基线。"""
    import character_boards

    portrait_folder_for(root, ep, segment)
    boards = character_boards.load_boards(root, ep)
    require(boards, "本集无角色设定板")
    plan = prepare_blocking(root, ep, segment)
    frozen = blocking_refs.folder_for(root, ep, segment) / "plan.json"
    if frozen.exists() or frozen.is_symlink():
        require(json.loads(blocking_refs.read(frozen)) == plan, "F 组基线已变更，无法对照")
    return with_portraits(plan, boards)


def with_portraits(plan, boards):
    """G 与 F 的镜头、提示词、构图和道具完全相同，只按原图序替换四人设定板。"""
    base, = plan["variants"]
    keys = plan["keys"]
    refs, hashes = list(base["refs"]), list(base["hashes"])
    require(base["id"] == "F" and len(refs) == len(hashes) == len(keys) == len(set(keys)) == 6
            and [_category(key) for key in keys] == ["looks"] * 4 + ["scenes", "props"]
            and plan["prompt"].count(BLOCKING_RULE) == 1, "F 组图位或指令不符")
    index = {row["asset"]: row for row in boards}
    require(len(index) == len(boards), "角色设定板重复")
    for i, key in enumerate(keys[:4]):
        row = index.get(key)
        require(row and row["kind"] == "portrait4" and row["views"] in (
            ["face", "front", "left", "back"], ["face", "front", "right", "back"]
        ), f"{key} 缺少特写、正面、侧面、背面完整设定板")
        sha = row["sha256"]
        src = f"{plan['episode']}_角色设定板/{key}-sheet-portrait4-{sha[:12]}.jpg"
        require(re.fullmatch("[0-9a-f]{64}", sha) and row["src"] == src
                and sha not in base["hashes"] and sha not in hashes[:i],
                f"{key} 设定板路径或摘要不符，禁止复用")
        refs[i], hashes[i] = src, sha
    variant = dict(id="G", title="角色四格设定板＋带人构图", refs=refs, hashes=hashes)
    return dict(plan, variants=[variant])


def anchored_folder_for(root, ep, segment):
    """仅首集 SEG02 试验有两张已审的有锚整板；H 不共用 G 的任务档。"""
    import board_strategy

    require((ep, segment) == ("EP01", "SEG02"), "有锚直出实验仅限 EP01-SEG02")
    folder = board_strategy.folder_for(root, ep) / segment
    require(folder.resolve() == folder, "拒绝链接目录")
    return folder


def prepare_anchored(root, ep, segment):
    import board_strategy

    anchored_folder_for(root, ep, segment)
    strategy = board_strategy.load_strategy(root, ep)
    require(strategy, "本集无整板实测记录")
    plan = prepare_portraits(root, ep, segment)
    frozen = portrait_folder_for(root, ep, segment) / "plan.json"
    if frozen.exists() or frozen.is_symlink():
        require(json.loads(blocking_refs.read(frozen)) == plan, "G 组基线已变更，无法对照")
    return with_anchors(plan, strategy)


def with_anchors(plan, strategy):
    """回片复核与发送使用同一规则：只用有定装锚点的直出图，禁止用纯文字卡替代。"""
    base, = plan["variants"]
    keys = ["CHAR-001-L01", "CHAR-003-L01", "CHAR-GRP-01-L01", "CHAR-002-L01", "SCENE-001", "PROP-003"]
    refs, hashes = list(base["refs"]), list(base["hashes"])
    require((plan["episode"], plan["segment"]) == ("EP01", "SEG02") and plan["keys"] == keys
            and base["id"] == "G" and len(refs) == len(hashes) == 6
            and plan["prompt"].count(BLOCKING_RULE) == 1, "G 组图位或指令不符")
    for key, src, sha in zip(keys[:4], refs, hashes):
        require(isinstance(sha, str) and re.fullmatch("[0-9a-f]{64}", sha)
                and src == f"EP01_角色设定板/{key}-sheet-portrait4-{sha[:12]}.jpg",
                f"{key} 与 G 组设定板不符")
    index = {row["asset"]: row for row in strategy}
    require(len(index) == len(strategy), "整板实测角色重复")
    text_hashes = {r["text"]["sha256"] for r in strategy if r.get("text")}
    for i in (0, 3):
        key = keys[i]
        anchor = index.get(key, {}).get("anchor")
        require(isinstance(anchor, dict), f"{key} 缺有锚直出板，禁止以纯文字卡替代")
        src = f"EP01_角色设定板/整板实测/{key}-direct.png"
        sha = anchor.get("sha256")
        require(anchor.get("src") == src and isinstance(sha, str) and re.fullmatch("[0-9a-f]{64}", sha)
                and sha not in text_hashes and sha not in base["hashes"] and sha not in hashes[:i],
                f"{key} 有锚直出板路径或摘要不符")
        refs[i], hashes[i] = src, sha
    variant = dict(id="H", title="阿芥、鲁七有锚直出板＋带人构图", refs=refs, hashes=hashes)
    return dict(plan, variants=[variant])


def closeup_folder_for(root, ep, shot):
    require(ep == "EP01" and shot in ("S10", "S36"), "本次单镜试拍限 EP01 S10/S36")
    folder = root / "docs" / f"{ep}_角色设定板" / "近景实测" / shot
    require(folder.resolve() == folder, "拒绝链接目录")
    return folder


def prepare_closeup(root, ep, shot, *, boards=None, strategy=None, stock=None):
    """单镜 G/H 成对冻结。近景只换图 1，不使用包含人物的构图板或第二张脸。"""
    import board_strategy
    import character_boards

    closeup_folder_for(root, ep, shot)
    pv = sheets.pv
    doc = pv.read_yaml(root / "剧本" / ep / f"{ep}_shots.yaml")
    sid = f"{ep}-{shot}"
    item, = [s for s in doc["shots"] if s["shot_id"] == sid]
    # shots 控制单镜时长与动作；声音随有声制作段，保留说话时的面部表演。
    api = item["api"]
    defaults = pv.read_yaml(root / "剧本" / ep / f"{ep}_segments.yaml")["defaults"]
    require(all(doc["defaults"][k] == defaults[k] for k in ("model", "ratio", "resolution", "prompt_suffix")),
            "镜段画面参数不一致")
    frame, = api["shots"]
    duration = item["duration_sec"]
    require(doc["episode_id"] == ep and frame["shot_type"] == "近景" and item["mode"] == "i2v_ref"
            and duration == frame["duration_sec"] == {"S10": 4, "S36": 5}[shot]
            and defaults["model"] == "MiniMax-H3" and defaults["resolution"] == "768P"
            and defaults["ratio"] == "9:16" and defaults["generate_audio"] is True
            and api.get("music") == "N/A", "近景镜号、时长或音画设置不符")
    cast = ["CHAR-001-L01", "CHAR-002-L01"]
    props = ["PROP-004"] if shot == "S10" else ["PROP-005-inner", "PROP-001"]
    keys = cast + ["SCENE-001"] + props
    roles = api["content_roles"]
    require(keys == [r["file"] for r in roles] == [s["file"] for s in api["subjects"]]
            == [s["id"] for s in api["subjects"]] and all(r["role"] == "reference_image" for r in roles)
            and item["refs"]["look_ids"] == cast and item["refs"]["prop_ids"] == props
            and item["refs"]["scene_id"] == keys[2], "近景图位、道具或角色不符")
    docs = root / "docs"
    choices = pv.read_yaml(docs / f"{ep}_选图预案.yaml")["shots"][sid]
    expected = (["front", "front", "reverse", "front"] if shot == "S10"
                else ["front", "back", "right", "front", "front"])
    require(choices == dict(zip(keys, expected)), "近景选图或机位有变化")
    mark = pv.read_yaml(docs / f"{ep}_走位.yaml")["shots"][shot]
    focus = ("以阿芥肩部以上为近景主体，回脸说话时眼睛与五官清晰可见，鲁七在后景。"
             if shot == "S10" else "前半段清楚对焦阿芥的脸与抬眼反应，鲁七仅右肩在近前景，后半段焦点才转至手指。")
    line = dict(frame, visual=frame["visual"] + mark["cue"] + mark["keep"] + focus)
    summary = ("本段仅一个连续近景，不另切镜。图1、图2各为同一角色的四格定装，"
               "首格锁面部，其余格锁发型、衣着。图3为空间机位。" + RULE)
    prompt = render("minimax", dict(api, shots=[line], summary=summary),
                    prompt_suffix=defaults["prompt_suffix"], view_refs=choices)

    if boards is None:
        boards = character_boards.load_boards(root, ep)
    if strategy is None:
        strategy = board_strategy.load_strategy(root, ep)
    if stock is None:
        _, stock = sheets.inventory(root, ep)
    sources = []
    for key in cast:
        board, = [r for r in boards if r["asset"] == key]
        require(board["kind"] == "portrait4" and board["views"] in (
            ["face", "front", "left", "back"], ["face", "front", "right", "back"])
            and board["src"] == f"{ep}_角色设定板/{key}-sheet-portrait4-{board['sha256'][:12]}.jpg",
            f"{key} 独立分图不符")
        sources.append((board["src"], board["sha256"]))
    for key in keys[2:]:
        filename = _filename(item["assets"][_FIELDS[_category(key)]][key])
        stem = _target_stem(key, choices[key], filename, keys[2])
        src = stock[stem].get("src")
        require(src and Path(src).stem == stem, f"缺少指定角度 {stem}")
        sources.append((src, stock[stem]["digest"]))
    actor, = [r for r in strategy if r["asset"] == keys[0]]
    anchor = actor.get("anchor")
    require(anchor and anchor["src"] == f"{ep}_角色设定板/整板实测/{keys[0]}-direct.png"
            and anchor["sha256"] not in [r["text"]["sha256"] for r in strategy if r.get("text")],
            "须使用阿芥有锚整板，禁止纯卡代替")
    direct = (anchor["src"], anchor["sha256"])
    require(len({sha for _, sha in [*sources, direct]}) == len(keys)+1, "参考图有重复")
    for src, sha in [*sources, direct]:
        path = docs / src
        require(path.resolve().is_relative_to(root) and digest(blocking_refs.read(path)) == sha,
                f"近景素材变动：{src}")
    variants = []
    for group, title, first in [("G", "独立特写拼版", sources[0]), ("H", "有锚一次整板", direct)]:
        refs, hashes = zip(first, *sources[1:])
        variants.append(dict(id=group, title=title, refs=list(refs), hashes=list(hashes)))
    return dict(episode=ep, segment=shot, keys=keys, variants=variants, prompt=prompt,
                model=defaults["model"], duration=duration, ratio=defaults["ratio"],
                resolution=defaults["resolution"], generate_audio=True)


def prepare_hybrid(root, ep, shot, *, boards=None, strategy=None, stock=None):
    """以原 G/H 冻结文件为准，另存 I 计划；不更改旧任务与旧指纹。"""
    import character_boards
    import board_strategy
    folder = closeup_folder_for(root, ep, shot)
    if boards is None:
        boards = character_boards.load_boards(root, ep)
    if strategy is None:
        strategy = board_strategy.load_strategy(root, ep)
    base = prepare_closeup(root, ep, shot, boards=boards, strategy=strategy, stock=stock)
    frozen = blocking_refs.read(folder / "plan.json")
    require(base == json.loads(frozen), "G/H 基线变化，禁止试拍 I")
    mixed = character_boards.hybrid(root, ep, portraits=boards, strategy=strategy)
    g, h = base["variants"]
    require(mixed["asset"] == base["keys"][0] and mixed["sources"][0]["sha256"] == h["hashes"][0]
            and g["hashes"][1:] == h["hashes"][1:] and g["refs"][1:] == h["refs"][1:]
            and mixed["sha256"] not in g["hashes"] + h["hashes"], "I 板与实测基线不符")
    variant = dict(id="I", title="独立特写混合板", refs=[mixed["src"], *h["refs"][1:]],
                   hashes=[mixed["sha256"], *h["hashes"][1:]])
    return dict(base, variants=[variant], baseline_sha256=digest(frozen), hybrid=mixed)


def body_for(root, plan, variant):
    content = [{"type": "text", "text": plan["prompt"]}]
    row, = [v for v in plan["variants"] if v["id"] == variant]
    for src, sha in zip(row["refs"], row["hashes"]):
        path = root / "docs" / src
        require(path.resolve().is_relative_to(root) and not path.is_symlink()
                and path.stat().st_size <= 30 * 1024**2, "参考图路径或体积异常")
        raw = path.read_bytes()
        require(digest(raw) == sha, "参考图读取期间变动")
        url = "data:" + guess_mime(path) + ";base64," + base64.b64encode(raw).decode("ascii")
        content.append(dict(type="image_url", role="reference_image", image_url=dict(url=url)))
    body = {k: plan[k] for k in ("model", "duration", "ratio", "resolution", "generate_audio")}
    body["content"] = content
    require(len(json.dumps(body)) < 64 * 1024 ** 2, "请求超过 64 MiB")
    return body
