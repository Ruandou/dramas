#!/usr/bin/env python3
"""本地四视图审阅。仅将 HTML 打到 stdout，页面应放在项目 docs/ 下。

读取资产/四视图.yaml、计划及本地 PNG 和登记；不调用生成、上传或验收流程。
--strict 仍输出整页，但缺图、待登记、依赖缺口或文件异常时返回 1。
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
import hashlib
from html import escape
from pathlib import Path
import re

from PIL import Image
import yaml

if __package__:
    from . import episode_views, plan_views as pv
else:
    import episode_views
    import plan_views as pv
import view_refs as vr


KINDS = {"looks": "角色", "scenes": "场景", "props": "道具"}
STATES = {"ready": "已登记", "missing": "未生成", "pending": "待登记", "error": "异常"}
LABELS = {
    "looks": {"front": "正面", "left": "本人左侧", "right": "本人右侧", "back": "背面"},
    "scenes": {"main": "主机位", "left": "左向", "right": "右向", "reverse": "反打"},
    "props": {"front": "主视图", "side": "侧面", "back": "背面", "detail": "细节"},
}
NOTES = {
    "looks": "按角色自身分左右。正面时左侧在画右，背面时在画左。核对脸型、发结、缝线和鞋履。",
    "scenes": "按机位核对门窗、光向与固定陈设。场景保持无人、无人脸，不带情节道具。",
    "props": "只动相机，不翻转实物。核对材质、接缝、缺角与磨损；画面不得出现手或人脸。",
}


@dataclass
class Check:
    state: str
    size: str = ""
    digest: str = ""
    issues: list[str] = field(default_factory=list)

    def fail(self, issue):
        self.state = "error"
        self.issues.append(issue)


def inspect(root, key, ratio, status, reason=""):
    """登记与文件分开检查。可预览本地未登记的图，但不能算作已登记。"""
    path = root / pv.relative(key)
    check = Check(status)
    if path.resolve() != path:
        check.fail("拒绝读取含符号链接的图像路径")
        return check
    if status == "missing":
        return check
    if status == "blocked":
        if "本地已有图但未登记" in reason:
            check.state = "pending"
        else:
            check.fail(reason.replace(str(root) + "/", ""))
    if not path.is_file():
        if not check.issues:
            check.fail("本地文件缺失")
        return check
    try:
        with path.open("rb") as fp:
            with Image.open(fp) as image:
                if image.format != "PNG" or image.is_animated:
                    check.fail(f"须为静态 PNG，实为 {image.format}（{getattr(image, 'n_frames', 1)} 帧）")
                    return check
                w, h = image.size
                image.verify()  # PNG 块和校验和；不重采样、不改写原文件
            fp.seek(0)
            digest = hashlib.sha256()
            for chunk in iter(lambda: fp.read(256 * 1024), b""):
                digest.update(chunk)
            check.digest = digest.hexdigest()
        check.size = f"{w} × {h}"
        x, y = map(int, ratio.split(":"))
        if "-v-" in key or vr.requires_views(root):
            size = pv.video_defaults(aspect_ratio=ratio)["image_resolution"]
            min_w, min_h = map(int, size.split("×"))
            if w < min_w or h < min_h:
                check.fail(f"新参考图尺寸不足 {size}")
        elif min(w, h) < 720:
            check.fail("短边不足 720 像素")
        if abs(w * y - h * x) * 100 > h * x:
            check.fail(f"画幅偏离 {ratio} 超过 1%")
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        check.fail("文件损坏或无法读取 PNG")
    return check


def audit(root, rows):
    checks, copies = {}, defaultdict(list)
    for row in rows:
        key = row["id"]
        image = inspect(root, key, row["ratio"], row["status"], row.get("reason", ""))
        checks[key] = image
        if image.digest:
            copies[key.partition("-v-")[0], image.digest].append(key)
    for group in copies.values():
        if len(group) > 1:
            for key in group:
                others = "、".join(other for other in group if other != key)
                checks[key].fail(f"与 {others} 为完全相同的文件")

    # --ids 只收窄展示范围。未展示的基准图、同角度图和可见道具仍须核对。
    inventory = pv.Inventory(root)
    for row in rows:
        for key in row["requires"]:
            if key in checks:
                continue
            try:
                status = "ready" if inventory.lookup(key) else "missing"
                checks[key] = inspect(root, key, row["ratio"], status)
            except ValueError as exc:
                checks[key] = inspect(root, key, row["ratio"], "blocked", str(exc))
    return checks


def attach_previews(docs, data, checks):
    """从四视图设计白名单取本集本地补角。仅增强显示，不写入制作登记或提交状态。"""
    def ensure(condition, message):
        if not condition:
            raise ValueError(message)

    ep = data["ep"]
    ensure(re.fullmatch(r"EP[0-9]{2,}", ep), "集号非法")
    folder = docs / f"{ep}_补角"
    report = docs / f"{ep}_正反打对比.html"
    for p in (docs, folder, report):
        ensure(not p.is_symlink(), f"拒绝符号链接：{p.name}")
    if report.is_file():
        data["comparison"] = report.name
    if not folder.exists():
        return
    ensure(folder.is_dir(), f"{folder.name} 必须是目录")
    x, y = map(int, data["ratio"].split(":"))
    spec = pv.video_defaults(aspect_ratio=data["ratio"])["image_resolution"]
    min_w, min_h = map(int, spec.split("×"))
    seen = {check.digest: key for key, check in checks.items() if check.digest}
    for stem, row in data["images"].items():
        if "-v-" not in stem:
            continue
        ensure(re.fullmatch(r"[A-Za-z0-9_-]+", stem), f"非法补角名：{stem}")
        path = folder / f"{stem}.png"
        ensure(not path.is_symlink(), f"拒绝符号链接：{path.name}")
        if not path.exists() or checks[stem].state != "missing":
            continue  # 正式目录提供的图或登记异常，均不得被本地稿遮蔽。
        ensure(path.is_file() and path.stat().st_size <= 64 * 1024 * 1024, f"{path.name} 文件异常")
        try:
            with path.open("rb") as fp:
                with Image.open(fp) as im:
                    ensure(im.format == "PNG" and not im.is_animated, f"{path.name} 须为静态 PNG")
                    w, h = im.size
                    ensure(w * h <= 32_000_000, f"{path.name} 像素过多")
                    im.verify()
                fp.seek(0)
                with Image.open(fp) as im:
                    im.load()  # 块校验通过不保证像素能解码
                fp.seek(0)
                digest = hashlib.sha256(fp.read()).hexdigest()
        except (OSError, SyntaxError, Image.DecompressionBombError) as exc:
            raise ValueError(f"无法读取补角 PNG：{path.name}") from exc
        ensure(digest not in seen, f"{path.name} 与 {seen.get(digest)} 文件完全相同")
        seen[digest] = stem
        issues = []
        if w < min_w or h < min_h:
            issues.append(f"小于交付尺寸 {spec}")
        if abs(w * y - h * x) * 100 > h * x:
            issues.append(f"偏离 {data['ratio']} 超过 1%")
        row.update(src=path.relative_to(docs).as_posix(), local=True, size=f"{w} × {h}",
                   issues=issues, digest=digest)


def render_view(folder, row, checks, views, props, stations):
    key, view = row["id"], row["view"]
    check = checks[key]
    label = LABELS[folder][view]
    local = row.get("local")
    status = "本地审片 · 未登记" if local else STATES[check.state]
    state = "pending" if local else check.state
    if check.size or local:
        url = local["src"] if local else "../" + pv.relative(key).as_posix()
        size = local["size"] if local else check.size
        preview = f'''<a class="frame" href="{url}" target="_blank" rel="noopener">
<img loading="lazy" src="{url}" alt="{key} {label}"><span>{size} · 查看原图 ↗</span></a>'''
    else:
        preview = f'<div class="frame blank">{STATES[check.state]}<small>{key}.png</small></div>'
    station = ""
    if view in stations:
        station = f'<p class="camera">指定机位 · {escape(stations[view])}</p>'
    elif folder == "scenes" and view != "main":
        station = '<p class="camera">主机位原地转向 · ' + ("180°" if view == "reverse" else "90°") + "</p>"
    contacts = "".join(f'<p>接触面 · {prop} · {escape(info["contact"])}</p>'
                       for prop, info in props.items() if view in info["visible"])
    refs = "".join(f'<span class="{checks[k].state}">{k} · {STATES[checks[k].state]}</span>'
                   for k in row["requires"])
    issues = "".join(f'<p class="error">{escape(issue)}</p>' for issue in
                     (local["issues"] if local else check.issues))
    placement = ""
    if "placements" in row:
        lines = []
        for stem, groups in row["placements"].items():
            for field, ids in groups.items():
                if ids:
                    label_type = "镜" if field == "shots" else "段"
                    short = " · ".join(s.split("-", 1)[1] for s in ids)
                    suffix = "（处理版）" if stem != key else ""
                    lines.append(f'<span>{len(ids)} {label_type}{suffix}　{short}</span>')
        placement = '<div class="places">' + ("".join(lines) or "本集未选用") + '</div>'
    return f'''<figure data-view="{key}">
<figcaption>{label} <small>{view}</small><b class="{state}">{status}</b></figcaption>
{preview}{placement}{issues}{station}<p>{escape(views[view])}</p>{contacts}
<div class="refs">参考依赖{refs or " · 无"}</div>
</figure>'''


def render_asset(key, rows, assets, checks):
    folder, base = pv.identify(key)
    anchor, views, props, delta, stations = pv.design_for(assets, key, folder, base)
    name = escape(str(assets[key].get("name") or assets.get(base, {}).get("name") or key))
    cards = "".join(render_view(folder, row, checks, views, props, stations) for row in rows)
    states = ["local" if r.get("local") else checks[r["id"]].state for r in rows]
    gaps = {k for r in rows for k in r["requires"] if checks[k].state != "ready"}
    flags = sorted(set(states) | ({"deps"} if gaps else set()))
    if any(u["segments"] for row in rows for u in row.get("placements", {}).values()):
        flags.append("seg")
    warning = f'<strong class="error">依赖缺口 {len(gaps)}</strong>' if gaps else ""
    if "local" in states:
        warning += f'本地审片 {states.count("local")} ·'
    change = f"<p>状态变化 · {escape(delta)}</p>" if delta else ""
    return f'''<article id="{key}" data-kind="{folder}" data-states="{' '.join(flags)}">
<div class="heading"><small>{KINDS[folder]}</small><h2>{name}</h2><a href="#{key}">{key}</a>
<span>{warning} 已登记 {states.count("ready")} / 4</span></div>
<p class="note">{NOTES[folder]}</p>
<p><strong>{"空间锚点" if folder == "scenes" else "识别锚点"}</strong>　{escape(anchor)}</p>{change}
<div class="grid">{cards}</div>
</article>'''


STYLE = """
*{box-sizing:border-box}
:root{color:#203936;background:#f2f1eb;font:15px/1.6 system-ui,"PingFang SC","Microsoft YaHei",sans-serif}
body{max-width:1340px;margin:auto;padding:24px 3vw 56px}
h1,h2{font-family:"Songti SC","Noto Serif CJK SC",serif;line-height:1.25;margin:0}
h1{font-size:clamp(25px,3vw,36px)}h2{font-size:24px}
a{color:#225d59;text-underline-offset:4px}p{margin:7px 0}
header,.heading,nav,.metrics,figcaption{display:flex;flex-wrap:wrap;align-items:center;gap:9px 14px}
header{border-top:3px solid #225d59;padding-block:18px;justify-content:space-between}
header p{margin:0;color:#4e625c;font-size:14px}
.metrics{font-weight:600;gap:18px}.metrics b{font:600 25px/1.2 ui-monospace,monospace;display:block}
.ready{color:#176257}.missing{color:#875921}.pending{color:#335994}.error{color:#aa352b}
nav{position:sticky;top:0;z-index:1;background:#203936;border-radius:6px;padding:12px;color:white;font-size:14px}
select,input{font:inherit;border:0;border-radius:4px;padding:6px;background:#fffef9;color:#203936;max-width:100%}
input[type=search]{width:190px}nav a{color:inherit;margin-left:auto}label{cursor:pointer}
article{background:#fffefb;margin:20px 0;padding:22px;border:1px solid #dadcd4;border-radius:6px;scroll-margin-top:80px}
article:target{border-color:#225d59}
.heading small,.camera{color:#225d59;background:#e7f0ea;padding:3px 7px}
.heading a,.refs span,small{font:13px/1.55 ui-monospace,monospace}
.heading span{margin-left:auto;font-size:14px}.heading strong{margin-right:10px}
.note,footer{font-size:14px;color:#50655e}
.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:18px;margin-top:18px}
.large .grid{grid-template-columns:repeat(2,minmax(0,1fr))}
figure{margin:0;display:flex;flex-direction:column;overflow-wrap:anywhere;font-size:14px}
figcaption{border-top:1px solid #ced3cc;padding:10px 0;gap:6px;font-weight:600}
figcaption b{margin-left:auto;font-size:13px}figcaption small{color:#67736b}
.frame{position:relative;display:grid;place-items:center;background:#f3f2ed;aspect-ratio:var(--ratio);width:100%;margin-bottom:6px}
.frame img{position:absolute;width:100%;height:100%;object-fit:contain}
.frame span{position:absolute;right:5px;bottom:5px;padding:3px 6px;font-size:12px;background:#203936e6;color:#fff;border-radius:3px}
.blank{border:1px dashed #c7c9be;align-content:center;color:#59645d;padding:6px;text-align:center}
.blank small{margin-top:8px;font-size:12px}.camera{font-size:13px}
.refs{margin-top:auto;padding-top:10px;border-top:1px solid #e5e6df;color:#50655e;font-size:13px}
.refs span{display:block}footer{margin-top:18px}
.places{font:13px/1.6 ui-monospace,monospace;color:#77766e}.places span{display:block;color:#24574f;background:#edf3ec;padding:4px 8px}
@media(max-width:940px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}nav{position:static}nav label{display:none}article{scroll-margin-top:10px}}
@media(max-width:600px){body{padding:10px}article{padding:12px}.grid{gap:12px}.heading{gap:8px}
figcaption small{display:none}.metrics{gap:10px;font-size:13px}nav input[type=search]{width:100%}.frame span{font-size:11px}}
@media print{nav{display:none}article{break-inside:avoid}.grid{grid-template-columns:repeat(4,minmax(0,1fr))}}
"""

SCRIPT = """
const get = id => document.getElementById(id);
const groups = [...document.querySelectorAll('article')];
function filter() {
  const query = get('search').value.trim().toLowerCase();
  const category = get('kind').value, state = get('status').value;
  let count = 0;
  for (const group of groups) {
    const {kind, states} = group.dataset;
    const matches = group.querySelector('h2').textContent.toLowerCase().includes(query)
      || [...group.querySelectorAll('figure')].some(el => el.dataset.view.toLowerCase().includes(query));
    group.hidden = !matches || (category && kind !== category) || (state && !states.split(' ').includes(state));
    if (!group.hidden) count++;
  }
  get('count').textContent = count + ' / ' + groups.length + ' 组';
  get('empty').hidden = count !== 0;
  document.body.classList.toggle('large', get('large').checked);
}
document.querySelector('nav').addEventListener('input', filter);
filter();
"""


def review(root, assets, ids=None, ep=None):
    plan = pv.build(root, assets, ids=ids, plan=True)
    root = Path(plan["project_root"])
    rows = plan["plan"]
    summary = ""
    option = ""
    checks = audit(root, rows)
    if ep:
        report = episode_views.audit(root, ep)
        stats = report["summary"]
        docs = root / "docs"
        data = dict(ep=ep, ratio=rows[0]["ratio"], images={r["id"]: {} for r in rows})
        attach_previews(docs, data, checks)
        desk = docs / f"{ep}_导演台.html"
        if desk.is_file() and not desk.is_symlink():
            summary = f'<a href="{desk.name}">← 返回 {ep} 导演台</a>'
        summary += (f'<p>{ep} 全集选图预案 · {stats["shots"]["count"]} 镜 / {stats["segments"]["count"]} 段'
                   f'　去重 {stats["total"]["distinct"]} 张，正式登记缺 {stats["total"]["missing"]} 张'
                   f'（分段直接缺 {stats["segments"]["missing"]} 张），异常 {stats["total"]["blocked"]} 张。'
                   '仅表示本集需求，不改变整组验收要求。</p>')
        option = '<option value="seg">分段直接引用</option>'
        for row in rows:
            if data["images"][row["id"]].get("local"):
                row["local"] = data["images"][row["id"]]
            row["placements"] = {k: usage for k, usage in report["usage"].items()
                                 if k.removesuffix("-mesh") == row["id"]}
    groups = defaultdict(list)
    counts = Counter()
    for row in rows:
        groups[row["id"].partition("-v-")[0]].append(row)
        counts["local" if row.get("local") else checks[row["id"]].state] += 1
    if counts["local"]:
        option += '<option value="local">本地审片</option>'
        selected = [r for r in rows if any(u["segments"] for u in r["placements"].values())]
        available = sum(bool(r.get("local") or checks[r["id"]].size) for r in selected)
        summary += (f'<p class="pending">本页分段选图可看 {available}/{len(selected)}。'
                    f'本地补角 {counts["local"]} 张仅供审片，不计入登记、依赖和正式放行。</p>')
    cards = "\n".join(render_asset(k, group, assets, checks) for k, group in groups.items())
    metrics = "".join(f'<span class="{s}"><b>{counts[s]}</b>{label}</span>' for s, label in STATES.items())
    if counts["local"]:
        metrics += f'<span class="pending"><b>{counts["local"]}</b>本地审片</span>'
    kinds = "".join(f'<option value="{k}">{label}</option>' for k, label in KINDS.items())
    states = "".join(f'<option value="{k}">{label}</option>' for k, label in STATES.items())
    title = f"《{escape(root.name)}》四视图审阅"
    ratio = rows[0]["ratio"]
    page = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><style>{STYLE}</style></head>
<body id="top" style="--ratio:{ratio.replace(':', '/')}">
<header><h1>{title}</h1><div class="metrics"><span><b>{len(rows)}</b>计划图位</span>{metrics}</div>
<p>{len(groups)} 组 · {ratio}　登记仅表示文件与登记表相符，不代表视觉验收通过。空位保留设计，点击实图查看原件。</p>{summary}</header>
<nav aria-label="筛选资产">
<select id="kind" aria-label="类别"><option value="">全部类别</option>{kinds}</select>
<select id="status" aria-label="图位状态"><option value="">全部状态</option>{states}<option value="deps">依赖缺口</option>{option}</select>
<input id="search" type="search" placeholder="输入 ID 或名称" aria-label="输入 ID 或名称">
<label><input id="large" type="checkbox"> 2 × 2 大图</label><output id="count" aria-live="polite"></output>
<a href="#top">回到顶部 ↑</a></nav>
<main><p id="empty" hidden>没有匹配的资产，请调整筛选条件。</p>
{cards}
</main>
<footer>本地预检快照 · 静态 PNG，新项目及补角至少 {pv.video_defaults(aspect_ratio=ratio)["image_resolution"]}，历史主图短边至少 720 像素，画幅相对误差不超过 1%。
仅检查同组文件是否逐字节重复、登记与直接参考依赖。镜像、视角、身份及空间连续性仍需人工检查。换图或登记后请重新生成此页。</footer>
<script>{SCRIPT}</script></body></html>'''
    return page, all(check.state == "ready" for check in checks.values())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--ids", nargs="+", help="主图 ID，逗号或空格分隔")
    parser.add_argument("--ep", help="可选：同时显示该集选图预案的镜号和段号")
    parser.add_argument("--strict", action="store_true", help="有缺口或异常时输出页面并返回 1")
    args = parser.parse_args(argv)
    try:
        root = pv.assert_valid_drama_project_root(args.project_root)
        design = pv.read_yaml(root / "资产/四视图.yaml")
        ids = [k.strip() for arg in args.ids for k in arg.split(",")] if args.ids else None
        page, complete = review(root, design.get("assets"), ids, args.ep)
    except (OSError, RuntimeError, ValueError, yaml.YAMLError) as exc:
        parser.error(str(exc))
    print(page)
    return int(args.strict and not complete)


if __name__ == "__main__":
    raise SystemExit(main())
