"""223 | 本地绘图、离线预览及交稿检查。已进入后台的编辑记录不覆盖。"""
import json
import re
from base64 import b64encode
from hashlib import sha256
from html import escape
from pathlib import Path

from PIL import Image

from _cover_223 import DEST as COVER, print_cover
from _fig_223 import FIG1, FIG2, data, stage
from _md2html import convert

BASE = Path(__file__).resolve().parent
ARTICLE = BASE.parent / "文章/223_发布版.md"
PREVIEW = BASE / "223_图文预览.html"
INFO = BASE / "223_编辑信息.json"
CARD = BASE / "223_增量卡.md"
DESC = ("12月23日，CNNIC发布第58次《中国互联网络发展状况统计报告》：截至2026年9月，微短剧用户7.7亿人，"
        "较2025年底增1.06亿，为增长最快互联网应用；截至9月中旬下架6.8万部；预计2026年出海60—90亿美元。")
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
SOURCE_NOTES = (
    "央视新闻（财联社电报，2026-12-23 14:57:01）《我国微短剧用户规模7.7亿人 预计2026年出海规模将达60至90亿美元》："
    "中国互联网络信息中心（CNNIC）第58次《中国互联网络发展状况统计报告》；截至今年9月，我国微短剧用户规模达7.7亿人，较2025年12月增长1.06亿人，成为用户规模增长最快的互联网应用；"
    "截至9月中旬全网已下架微短剧6.8万部；我国微短剧海外应用已突破300款，预计2026年出海规模将达60至90亿美元。"
    "光明日报「荧光实验室」（流媒体网 2026-12-23 刊发，责编李楠）《数据:我国网民规模达11.34亿人,微短剧用户规模7.7亿人》："
    "网民11.34亿（较2025年12月增长836万人）、互联网普及率80.7%；生成式AI用户7.11亿（+1.09亿、+18.1%）、普及率50.6%（+7.7pp）、40岁及以上35.7%（+5.4pp）、AI辅助消费决策1.91亿（16.9%）；"
    "《微短剧发展管理办法》9月施行（AI 生成微短剧强制标注、分类备案）；AI 一站式字幕翻译、声线匹配、多语种集中生成同步上线；网购9.71亿（+3401万）、1—9月网上商品和服务零售额15.15万亿元（+4.4%）、5G基站525.4万、6G 完成第一阶段技术试验。"
    "IT之家（凤凰网转载，据央视新闻，2026-12-23 15:08:24）《我国微短剧用户规模达7.7亿人，较去年底提升8.9个百分点》："
    "微短剧7.70亿、较2025年底提升8.9个百分点；网络视频11.03亿（97.3%）；6至7小时一站式；海外300款；60–90亿美元按现汇率约合402.74–604.12亿元；网络音乐7.62亿、游戏5.30亿、网络文学4.98亿、在线旅行5.17亿。"
    "独立来源 2 个（央视新闻、光明日报）；IT之家据央视新闻，与财联社同源。数字为 CNNIC 报告媒体转述口径；7.7亿不是日活；8.9个百分点为IT之家口径；67.9%为本号换算；"
    "7.7亿（截至2026-09）与本号池内此前记录「8.5亿」（11月底报道）不是同一时点；下架6.8万部未给原因分类与平台明细；60—90亿美元为「预计」区间、未给测算方法与基数；CNNIC 官网报告原文未打开。"
)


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
    assert all(url in CARD.read_text() for url in urls) and len(urls) == 3
    assert len(title) <= 24 and len(DESC) <= 120 and len(boundary) <= 120
    assert md.count("内容由AI生成") == 1 and len(anchors) == 2
    assert "12月23日" in plain[:120] and "微短剧" in plain[:120]
    body = convert(md)
    assert body.count("<h2>") == 6 and body.count("<strong>") == 3
    images = []
    assets = [
        (FIG1, 1400, "据央视新闻（财联社电报、IT之家转发，12-23）与光明日报「荧光实验室」（12-23）报道整理（两源）。数字为CNNIC第58次《中国互联网络发展状况统计报告》口径，官网原文未核对；8.9个百分点为IT之家转述，67.9%为本号换算。"),
        (FIG2, 1400, "据央视新闻、光明日报（12-23）两源报道整理。四组数字：微短剧用户7.7亿、下架6.8万部、出海300款与60—90亿美元、生成式AI 7.11亿；「预计」未给测算方法，下架未分类，7.7亿不是日活。"),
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
<main><header><small>一人短剧厂牌　/　2026.12.23</small>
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
    record = dict(number=223, title=title, description=DESC, prepared_date="2026-12-23",
                  status=STATUS, article_path="公众号/文章/"+ARTICLE.name,
                  article_sha256=digest(ARTICLE), preview_path="公众号/素材/"+PREVIEW.name,
                  body_stats=stats, images=images,
                  cover=dict(file=COVER.name, size=[900, 383], square_crop=[259, 0, 642, 383],
                             note="左侧三条（7.7亿微短剧用户、6.8万部下架、出海60—90亿美元）；右侧徽章「7.7 亿用户」与四行（12-23 第58次报告发布、较 2025 年底 +1.06 亿、下架 6.8 万部 · 办法 9 月施行、预计出海 60—90 亿美元）；居中裁切保留 tag「报告 · 数据」、主题「微短剧用户7.7亿」「增长最快的应用」与下方两行「下架6.8万部 · AI用户7.11亿」「央视新闻 · 光明日报 · 两源」。",
                             sha256=digest(COVER)), sources=urls, increment_card="公众号/素材/"+CARD.name,
                  source_notes=SOURCE_NOTES,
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
