"""215 | 本地绘图、离线预览及交稿检查。已进入后台的编辑记录不覆盖。"""
import json
import re
from base64 import b64encode
from hashlib import sha256
from html import escape
from pathlib import Path

from PIL import Image

from _cover_215 import DEST as COVER, print_cover
from _fig_215 import FIG1, FIG2, report, salon
from _md2html import convert

BASE = Path(__file__).resolve().parent
ARTICLE = BASE.parent / "文章/215_发布版.md"
PREVIEW = BASE / "215_图文预览.html"
INFO = BASE / "215_编辑信息.json"
CARD = BASE / "215_增量卡.md"
DESC = ("第五届上海国际网络文学周报告：网文海外市场规模2025年69.83亿元、AI翻译累计上线超53000部；"
        "沙龙上美国电影协会冯伟称奈飞约300部AI辅助影视、降本约30%，DataEye称短剧应用D30留存约2%。")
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
    assert all(url in CARD.read_text() for url in urls) and len(urls) == 4
    assert len(title) <= 24 and len(DESC) <= 120 and len(boundary) <= 120
    assert md.count("内容由AI生成") == 1 and len(anchors) == 2
    assert "12月18日" in plain[:120] and "网络文学周" in plain[:120]
    body = convert(md)
    assert body.count("<h2>") == 6 and body.count("<strong>") == 3
    images = []
    assets = [
        (FIG1, 1400, "据中新网、北京日报客户端、上海证券报、澎湃新闻报道整理。报告以中国音像与数字出版协会行业调查和阅文集团材料为主要蓝本；报告原文未打开，数据为媒体转述。"),
        (FIG2, 1400, "据上海证券报、澎湃新闻报道整理。奈飞约300部、降本约30%为美国电影协会人士在沙龙上的转述；D30为DataEye口径，样本与统计期未披露。"),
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
<main><header><small>一人短剧厂牌　/　2026.12.20</small>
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
    record = dict(number=215, title=title, description=DESC, prepared_date="2026-12-20",
                  status=STATUS, article_path="公众号/文章/"+ARTICLE.name,
                  article_sha256=digest(ARTICLE), preview_path="公众号/素材/"+PREVIEW.name,
                  body_stats=stats, images=images,
                  cover=dict(file=COVER.name, size=[900, 383], square_crop=[259, 0, 642, 383],
                             note="左侧三行数字（网文海外市场 69.8 亿、AI 翻译超 5.3 万部、漫剧 7 部播放破亿）；右侧 D30 约 2% 徽章与北美约 3%、奈飞 300 部 AI 辅助·降本约 30%；居中裁切保留「上海网文周」题签、「奈飞300部AI辅助」「短剧D30留存约2%」与下方两行数字。",
                             sha256=digest(COVER)), sources=urls, increment_card="公众号/素材/"+CARD.name,
                  source_notes="中国新闻网12月18日21:13（开幕报告：29.05→69.83亿元、WebNovel 606部破千万、AI翻译超53000部、ToonScroll 7部破亿/115部破千万/Top10中7部WebNovel改编）、北京日报客户端12月18日18:55（李弘发布、《诡秘之主》、入藏大英图书馆累计44部、《我人类的身份…》破亿）、上海证券报（新浪财经转载）12月19日21:30（沙龙：冯伟奈飞约300部AI辅助影视/降本约30%、庄雅云D30约2%/北美约3%、王中杰ToonScroll 25部破5000万、古羲）、澎湃新闻（腾讯新闻）12月19日23:33（两场沙龙全名与引语）；独立来源4个（开幕式2家+沙龙2家，同场信源为活动发言）；报告原文未打开，数据为媒体转述；奈飞约300部、降本约30%为美国电影协会人士转述，非奈飞官方披露；D30为DataEye口径、样本与统计期未披露；本号未到场、未打开报告原文。",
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
    report()
    salon()
    art = print_cover()
    art.save(COVER, optimize=True)
    with Image.open(COVER) as saved:
        assert saved.size == (900, 383) and saved.tobytes() == art.tobytes()
    preview()
