"""221 | 本地绘图、离线预览及交稿检查。已进入后台的编辑记录不覆盖。"""
import json
import re
from base64 import b64encode
from hashlib import sha256
from html import escape
from pathlib import Path

from PIL import Image

from _cover_221 import DEST as COVER, print_cover
from _fig_221 import FIG1, FIG2, data, stage
from _md2html import convert

BASE = Path(__file__).resolve().parent
ARTICLE = BASE.parent / "文章/221_发布版.md"
PREVIEW = BASE / "221_图文预览.html"
INFO = BASE / "221_编辑信息.json"
CARD = BASE / "221_增量卡.md"
DESC = ("12月20日，盐言故事在无锡惠山映月里发布第四届短篇故事影响力榜：80部作品、20位作者入选，"
        "并与无锡梁溪发起影视人才与IP共创计划，首个创作者基地落地崇安寺钟楼图书馆。"
        "平台口径：Q3改编短剧、漫剧超2000部，版权合作作品同比增34倍。")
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
    assert "12月20日" in plain[:120] and "盐言" in plain[:120]
    body = convert(md)
    assert body.count("<h2>") == 6 and body.count("<strong>") == 3
    images = []
    assets = [
        (FIG1, 1400, "据新浪科技（12-21）与无锡博报（12-21）报道整理（双源）。34 倍、2000 部、20%、12.8 亿等均为知乎/盐言故事平台口径，未给统计方法与第三方复核；完整榜单名单未见公布。"),
        (FIG2, 1400, "据新浪科技（12-21）与无锡博报（12-21）报道整理（双源）。活动 12-20 于无锡惠山映月里举行；参与公司名单与三场仪式为现场发布口径。"),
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
<main><header><small>一人短剧厂牌　/　2026.12.22</small>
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
    record = dict(number=221, title=title, description=DESC, prepared_date="2026-12-22",
                  status=STATUS, article_path="公众号/文章/"+ARTICLE.name,
                  article_sha256=digest(ARTICLE), preview_path="公众号/素材/"+PREVIEW.name,
                  body_stats=stats, images=images,
                  cover=dict(file=COVER.name, size=[900, 383], square_crop=[259, 0, 642, 383],
                             note="左侧三条（80部作品 20位作者、版权合作作品增34倍、Q3短剧漫剧超2000部）；右侧徽章「80 / 部作品」与四行（12-20 无锡惠山映月里、80 部作品 · 20 位作者、版权合作作品同比增 34 倍、平台口径 · 名单未公布）；居中裁切保留 tag「榜单 · 合作」、主题「盐言故事来无锡」「80部作品榜与短剧IP」与下方两行「80 部作品 · 20 位作者 · 34 倍」「新浪科技 · 无锡博报 · 双源」。",
                             sha256=digest(COVER)), sources=urls, increment_card="公众号/素材/"+CARD.name,
                  source_notes="新浪科技《盐言故事发起“影视人才与IP共创计划”，首个创作者基地落地无锡梁溪》，2026-12-21 15:16，责编孙同怀：12月20日发布“2026第四届短篇故事影响力榜”；现场盐言故事与无锡市发起“盐言故事×梁溪”影视人才与IP共创计划，首个创作者基地落地梁溪区；周源称原创生万象、AI 时代最稀缺的仍是背后的故事；2024 年至今榜单历经四届；本届 80 部作品、20 位优秀作者入选，覆盖 2026 盐言三绝、短篇、中长篇、影视、短剧、漫剧、版权记录、高价值开发等；盐言三绝、长篇创作马拉松作品加入榜单；截至第三季度末 2026 年版权合作作品总量同比暴增 34 倍；第三季度内改编自盐言故事 IP 的漫剧、短剧突破 2000 部；9 月单月 IP 版权售卖改编爆款率 20%、单部最高播放量 12.8 亿。无锡博报《知乎来了！叶兆言来了！》，2026-12-21 13:16，来源：无锡广电梁溪融媒体中心陆金芸、过倩雯、陈沛昀（经新浪财经滚动）：12-20 在惠山映月里举行 2026 无锡·知乎“网络文学+”产业合作对接会暨第四届知乎盐言故事·短篇故事影响力榜；周源、叶兆言、《雄狮少年2》编剧史迈、20 位获奖作者、约 70 位头部创作者与公会、CV 主播等到场；历时四届，《胤都异妖录》《河清海晏》等被送上网文、影视、有声剧、短剧；用 10—20 分钟短篇幅承载“精、奇、快、热”的当代情绪；数百部 IP 售出影视版权、5000 多部制成有声剧、近百万字现实题材储备于“盐珍阁”；“盐言故事 落笔无锡”文化生态签约、“盐言故事 字映梁溪”影视短剧漫剧合作、“无锡·盐言故事空间”创作者基地启幕；“无锡·盐言故事空间”落地崇安寺钟楼图书馆；共创计划有星途闪耀、新脑科技、久时科技、梦唐传媒、尚林科技等参与，对接影视园区、AIGC 平台、短剧制作公司、词元超市；“跟着盐言故事游无锡·梁溪首站”；惠山映月里万象街“盐言故事”主题市集；三个“入口”。剧短短 12-21 转无锡博报，不计独立来源。独立来源 2 个（新浪科技、无锡博报）；平台口径数字（34 倍、2000 部、20%、12.8 亿、数百部、5000 多部、近百万字）未给统计方法；完整名单未公布；10-28 媒体已披露 Q3 超 2000 部（平台单源稿）。",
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
    data()
    stage()
    art = print_cover()
    art.save(COVER, optimize=True)
    with Image.open(COVER) as saved:
        assert saved.size == (900, 383) and saved.tobytes() == art.tobytes()
    preview()
