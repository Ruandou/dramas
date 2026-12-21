"""217 | 本地绘图、离线预览及交稿检查。已进入后台的编辑记录不覆盖。"""
import json
import re
from base64 import b64encode
from hashlib import sha256
from html import escape
from pathlib import Path

from PIL import Image

from _cover_217 import DEST as COVER, print_cover
from _fig_217 import FIG1, FIG2, numbers, reasons
from _md2html import convert

BASE = Path(__file__).resolve().parent
ARTICLE = BASE.parent / "文章/217_发布版.md"
PREVIEW = BASE / "217_图文预览.html"
INFO = BASE / "217_编辑信息.json"
CARD = BASE / "217_增量卡.md"
DESC = ("巨日禄创始人杰夫12月18日称「远离Seedance或许是唯一出路」，理由是版权、模型调用、投流多环节向字节付费；"
        "火山引擎回应客户可自由比较、自由切换模型；凤凰网科技称腾讯列Seedance中国区客户前三、B站前十。")
STATUS = "本地备稿（未上传、未定时、未发表）"
STYLE = """
:root{color-scheme:light}
*{box-sizing:border-box}
body{margin:0;background:#f2efe7;color:#1d302e;font:17px/1.88 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}
main{max-width:678px;margin:0 auto;padding:29px clamp(18px,5vw,42px) 56px;background:#fffefa;border-top:6px solid #113f41}
header{border-bottom:1px solid #d4c7ab;padding-bottom:14px;margin-bottom:24px}
small{color:#973725;font-size:13px;font-weight:600;letter-spacing:.06em}
h1,h2{font-family:"Songti SC",STSong,"Songti TC",serif;color:#103e41;line-height:1.42;font-weight:900;text-wrap:balance}
h1{font-size:clamp(23px,7vw,34px);margin:14px 0}
h1 span{display:block}
h2{font-size:clamp(22px,4vw,25px);margin:41px 0 16px}
h2:before{display:block;content:"";height:3px;width:39px;background:#b53421;margin-bottom:11px}
details,footer{color:#50635f;font-size:14px;line-height:1.8}
summary{cursor:pointer}
details p,footer p{margin:12px 0}
p{margin:18px 0;overflow-wrap:anywhere}
strong{color:#0e514c}
figure{margin:26px 0}
img{display:block;width:100%;height:auto}
footer{border-top:1px solid #d4c7ab;margin-top:40px}
footer h2{font-size:18px;margin:20px 0 14px}
footer h2:before{display:none}
a{display:inline-block;color:#125950;text-decoration:none;border-bottom:1px solid #b5cac0}
@media print{body,main{background:white}details{display:none}figure{break-inside:avoid}img{max-width:404px;margin:auto}h2{break-after:avoid}}
"""


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def preview():
    md = ARTICLE.read_text()
    title = md.splitlines()[0].removeprefix("# ")
    heading = escape(title)
    main, sources = md.split("## 来源与口径\n\n")
    boundary = sources.splitlines()[0]
    anchors = re.findall(r"^【图 [0-9]：[^】]+】$", main, re.M)
    plain = re.sub(r"^# .*?$|^【图 .*?$", "", main, flags=re.M)
    urls = re.findall(r"\]\((https?://[^)]+)\)", sources)
    assert all(url in CARD.read_text() for url in urls) and len(urls) == 2
    assert len(title) <= 24 and len(DESC) <= 120 and len(boundary) <= 120
    assert md.count("内容由AI生成") == 1 and len(anchors) == 2
    assert "12月18日" in plain[:120] and "巨日禄" in plain[:120]
    body = convert(md)
    assert body.count("<h2>") == 6 and body.count("<strong>") == 3
    images = []
    assets = [
        (FIG1, 1400, "据时代财经、凤凰网科技报道整理。杰夫原帖未见全文；火山引擎回应为相关负责人口径，非官方公告；「退出合作」与「降低依赖」两家写法有差别。"),
        (FIG2, 1400, "据凤凰网科技、时代财经报道整理。「腾讯前三、B站前十」为凤凰网科技单方「了解到」，未获公司确认；「1.4%」是视频生成 Token 占字节全部推理 Token 的比例。"),
    ]
    for i, (file, h, caption) in enumerate(assets, 1):
        with Image.open(file) as im:
            assert im.size == (1080, h)
            im.verify()
        anchor = anchors[i-1]
        token = f"<p>{anchor}</p>"
        assert anchor.startswith(f"【图 {i}：") and body.count(token) == 1
        uri = "data:image/png;base64," + b64encode(file.read_bytes()).decode("ascii")
        body = body.replace(token, f'<figure><img alt="{escape(caption)}" width="1080" height="{h}" src="{uri}"></figure>')
        images.append(dict(order=i, anchor=anchor, file=file.name, size=[1080, h], credit=caption, sha256=digest(file)))
    assert "【图" not in body and "**" not in body
    body = body.replace("<h2>来源与口径</h2>", "<footer><h2>来源与口径</h2>") + "</footer>"
    html = f"""<!doctype html>
<html lang="zh-CN">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title><style>{STYLE}</style></head><body>
<main><header><small>一人短剧厂牌　/　2026.12.21</small>
<h1>{heading}</h1><details><summary>本地预览　·　查看摘要</summary><p>{escape(DESC)}</p></details></header>
<article>{body}</article></main></body></html>
"""
    PREVIEW.write_text(html)
    assert PREVIEW.read_text() == html and html.count("<figure>") == 2
    stats = dict(han_characters=len(re.findall(r"[\u4e00-\u9fff]", plain)),
                 count_method="不计主标题、图锚点和来源节，含正文小标题",
                 h2_including_sources=md.count("## "), bold=md.count("**")//2,
                 title_characters=len(title), description_characters=len(DESC),
                 image_count=len(images), boundary_chars=len(boundary))
    assert 600 < stats["han_characters"] < 1500
    print(PREVIEW.name, stats)
    record = dict(number=217, title=title, description=DESC, prepared_date="2026-12-21",
                  status=STATUS, article_path="公众号/文章/"+ARTICLE.name,
                  article_sha256=digest(ARTICLE), preview_path="公众号/素材/"+PREVIEW.name,
                  body_stats=stats, images=images,
                  cover=dict(file=COVER.name, size=[900, 383], square_crop=[259, 0, 642, 383],
                             note="左侧三行（杰夫：远离Seedance、火山引擎：客户可切换、腾讯前三 · B站前十）；右侧 Seedance 数字徽章（50%+ 海外收入、一半以上收入来自海外、腾讯前三 · B站前十（未确认）、视频生成 Token 占比 1.4%、火山引擎：客户可自由切换模型）；居中裁切保留「巨日禄 · 杰夫」「杰夫称远离Seedance」「火山引擎：客户可切换」与下方两行。",
                             sha256=digest(COVER)), sources=urls, increment_card="公众号/素材/"+CARD.name,
                  source_notes="凤凰网科技 12-18 21:02:08（更新 21:04:23，原创，作者/董雨晴，编辑/宋淑美；JSON-LD headline「巨日禄杰夫称“远离Seedance是唯一出路” 火山引擎回应」）：火山引擎相关负责人回应「视频生成和大模型行业属于充分竞争的市场，客户可以自由比较、自由切换模型，模型和工具的选择权始终在客户手中」；「字节跳动旗下各项业务坚持开放合作，抖音、红果等内容平台面向广大创作者和机构开放，并未限制客户使用其他模型和工具。Seedance 也将保持开放合作，目前客户覆盖互联网、影视制作、广告营销、电商、游戏互动、汽车、机器人、制造、通信及教育等多个行业」；「凤凰网科技了解到，Seedance 客户中包括多家头部互联网公司。其中，腾讯位列 Seedance 中国区客户前三，哔哩哔哩进入中国区客户前十」；杰夫发文称字节跳动同时拥有 Seedance、创作工具和内容分发平台，第三方 AI 视频工具如果与 Seedance 深度绑定，可能面临来自模型、平台和流量等多方面的竞争压力；巨日禄将退出与 Seedance 的合作，降低对单一模型的依赖，转向接入多个模型，并将竞争重点放在自有工作流及服务体系上；谭待曾披露 Seedance 一半以上的收入来自海外，国内短剧业务占比较小，并非其主要增长来源，应用场景延伸至广告营销、工业培训和具身智能数据合成等。时代财经（网易号转载，12-18 20:46:37，来源 时代财经，0 跟贴/0 评论；原标题《远离Seedance或许是唯一出路？火山引擎回应：任何客户都可以自由比较、自由切换模型》）：12 月 18 日下午火山引擎相关负责人称「视频生成和大模型行业是充分竞争的市场，任何客户都可以自由比较、自由切换模型。字节跳动各项业务坚持开放合作，抖音、红果等内容平台对广大创作者和机构保持开放，对模型和工具的选择权始终在客户手中。Seedance 也会保持开放合作」；稍早前 AI 剧制作平台巨日禄创始人杰夫在朋友圈发文表态远离 Seedance 或许是唯一出路，理由是深度绑定 Seedance 会陷入平台、模型、流量的多重挤压；AI 短剧从业者从番茄小说版权、Seedance 模型调用再到广告投流，全链条多个环节都要向字节付费，Seedance 定价偏高，平台有能力脱离该模型；巨日禄计划降低对 Seedance 的依赖，转向多模型接入，将核心壁垒放在自有工作流与服务体系上；12 月 16 日火山引擎原动力大会上字节跳动 CEO 梁汝波介绍 Seedance 视频生成算力使用的是淘汰下来的旧算力芯片，视频生成 Token 只占字节全部推理 Token 的 1.4%。独立来源 2 个（凤凰网科技、时代财经），同一事件；杰夫原帖未见全文；两家写法有差别（凤凰「将退出与 Seedance 的合作」vs 时代「计划降低对 Seedance 的依赖」）；火山引擎回应为相关负责人口径，非官方公告，两篇回应引语略有出入、意思一致，未单独回应「定价偏高」与「平台有能力脱离该模型」；腾讯、B站排名为凤凰网科技单方「了解到」，无第二家跟进、无公司确认；谭待披露与梁汝波讲话据两家转述，未回原文；观察者网 12-18 20:34 谭待 Q&A 为背景，不计独立来源；本号 175（巨日禄商业模式）与 201（Seedance 新版上线节奏）只作区分引用。",
                  planned_settings=dict(creation_source="含AI生成内容", original=False,
                                        mid_article_ad_count=0, mid_article_ad_position=None,
                                        group_notification=False, scheduled=False),
                  draft_id=None, scheduled_at=None, published_at=None, url=None)
    INFO.write_text(json.dumps(record, ensure_ascii=False, indent=2)+"\n")
    assert json.loads(INFO.read_text()) == record
    print(INFO.name, "已回读")


if __name__ == "__main__":
    if INFO.exists():
        previous = json.loads(INFO.read_text())
        if previous.get("status") != STATUS or any(previous.get(k) for k in ("draft_id", "scheduled_at", "published_at", "url")):
            raise SystemExit("已进入后续编辑阶段，停止重建。")
    reasons()
    numbers()
    art = print_cover()
    art.save(COVER, optimize=True)
    with Image.open(COVER) as saved:
        assert saved.size == (900, 383) and saved.tobytes() == art.tobytes()
    preview()
