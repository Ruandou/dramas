"""211 | 本地绘图、离线预览及交稿检查。已进入后台的编辑记录不覆盖。"""
import json
import re
from base64 import b64encode
from hashlib import sha256
from html import escape
from pathlib import Path

from PIL import Image

from _cover_211 import DEST as COVER, print_cover
from _fig_211 import FIG1, FIG2, card, platform
from _md2html import convert

BASE = Path(__file__).resolve().parent
ARTICLE = BASE.parent / "文章/211_发布版.md"
PREVIEW = BASE / "211_图文预览.html"
INFO = BASE / "211_编辑信息.json"
CARD = BASE / "211_增量卡.md"
DESC = ("广州12月17日签约五大AIGC创意中心：七猫、明略、广州电信与泰国、菲律宾两个出海中心；"
        "粤剧AI微短剧《焚香记》先导片发布，真人实拍+AI延展，20集、总时长约两小时，12月25日在爱奇艺、红果短剧、七猫、咪咕首播。")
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
    heading = escape(title).replace("《", "<span>《", 1) + "</span>" if "《" in title else escape(title)
    main, sources = md.split("## 来源与口径\n\n")
    boundary = sources.splitlines()[0]
    anchors = re.findall(r"^【图 [0-9]：[^】]+】$", main, re.M)
    plain = re.sub(r"^# .*?$|^【图 .*?$", "", main, flags=re.M)
    urls = re.findall(r"\]\((https://[^)]+)\)", sources)
    assert all(url in CARD.read_text() for url in urls) and len(urls) == 2
    assert len(title) <= 24 and len(DESC) <= 120 and len(boundary) <= 120
    assert md.count("内容由AI生成") == 1 and len(anchors) == 2
    assert "12月17日" in plain[:200] and "广州" in plain[:200]
    body = convert(md)
    assert body.count("<h2>") == 5 and body.count("<strong>") == 4
    images = []
    assets = [
        (FIG1, 1400, "据广州日报大洋网、南方都市报12月17日报道整理。报道未写OPC社区与接单平台的申请入口与条件。"),
        (FIG2, 1280, "据南方都市报报道（记者许晓蕾）整理。「全球首个/首部」为两篇报道口径；AI占比、成本与周期未披露。")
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
<main><header><small>一人短剧厂牌　/　2026.12.18</small>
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
    record = dict(number=211, title=title, description=DESC, prepared_date="2026-12-18",
                  status=STATUS, article_path="公众号/文章/"+ARTICLE.name,
                  article_sha256=digest(ARTICLE), preview_path="公众号/素材/"+PREVIEW.name,
                  body_stats=stats, images=images,
                  cover=dict(file=COVER.name, size=[900, 383], square_crop=[259, 0, 642, 383],
                             note="左侧粤剧幕布，右侧AI芯片；居中裁切保留《焚香记》、粤剧×AI、12月25日首播与五大AIGC创意中心签约。",
                             sha256=digest(COVER)), sources=urls, increment_card="公众号/素材/"+CARD.name,
                  source_notes="据广州日报大洋网（12-17 20:59，记者莫斯其格）、南方都市报搜狐号（12-17 21:28，记者许晓蕾）现场报道。全球首个/首部为两篇报道口径；AI占比、成本与周期未披露；OPC社区与接单平台未写入口条件；文旅数据为地方口径。",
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
    platform()
    card()
    art = print_cover()
    art.save(COVER, optimize=True)
    with Image.open(COVER) as saved:
        assert saved.size == (900, 383) and saved.tobytes() == art.tobytes()
    preview()
