"""216 | 本地绘图、离线预览及交稿检查。已进入后台的编辑记录不覆盖。"""
import json
import re
from base64 import b64encode
from hashlib import sha256
from html import escape
from pathlib import Path

from PIL import Image

from _cover_216 import DEST as COVER, print_cover
from _fig_216 import FIG1, FIG2, forum, numbers
from _md2html import convert

BASE = Path(__file__).resolve().parent
ARTICLE = BASE.parent / "文章/216_发布版.md"
PREVIEW = BASE / "216_图文预览.html"
INFO = BASE / "216_编辑信息.json"
CARD = BASE / "216_增量卡.md"
DESC = ("浦东张江青创营AIGC短剧创业基地3月27日揭牌，入驻18家企业；论坛上提出未来3年培育1000家OPC，"
        "发布AIGC视听内容接单广场，整合张江科学城2.4万家企业需求；品牌化项目最高500万元，本届「张江杯」45部入围决赛、10部获奖。")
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
    assert "12月19日" in plain[:120] and "张江" in plain[:120]
    body = convert(md)
    assert body.count("<h2>") == 6 and body.count("<strong>") == 3
    images = []
    assets = [
        (FIG1, 1400, "据科技日报、上观新闻报道整理。基地 2026-03-27 揭牌，入驻 18 家为已入驻；1000 家 OPC 为三年目标；接单广场发单量未披露。"),
        (FIG2, 1400, "据科技日报、上观新闻（网易号转载）报道整理。「全国首个」仅见上观标题，两篇正文均为「全国率先」；500 万元为最高支持额度；细则与申报窗口未公布。"),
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
    record = dict(number=216, title=title, description=DESC, prepared_date="2026-12-21",
                  status=STATUS, article_path="公众号/文章/"+ARTICLE.name,
                  article_sha256=digest(ARTICLE), preview_path="公众号/素材/"+PREVIEW.name,
                  body_stats=stats, images=images,
                  cover=dict(file=COVER.name, size=[900, 383], square_crop=[259, 0, 642, 383],
                             note="左侧三行数字（已入驻 18 家企业、3 年目标 1000 家 OPC、接单广场 2.4 万家需求）；右侧张江杯徽章（45 部入围、10 部获奖、一等奖《太空电梯》、品牌化项目最高 500 万元）；居中裁切保留「张江青创营」「张江AIGC短剧基地」「3年培育1000家OPC」与下方两行数字。",
                             sha256=digest(COVER)), sources=urls, increment_card="公众号/素材/"+CARD.name,
                  source_notes="科技日报12月20日16:29:03（记者王春）：12-19 2026浦东国际人才港论坛 AIGC 产业人才分论坛在张江科学会堂举办，浦东新区人才工作局、浦东新区文化体育和旅游局、上海市张江科学城建设管理办公室指导，上海张江（集团）有限公司主办，上海市金融数据港开发有限公司承办；张江青创营 AIGC 短剧创业基地 2026-03-27 揭牌、累计入驻 18 家、注册资本 1.4 亿元、覆盖创作平台/内容制作/培训/投资/算力服务/海外发行；沈啸强「努力在未来 3 年发展培育 1000 家 AIGC 领域的 OPC 企业」；顾姬兰「第一个客户、第一个实验场与第一个出海通道」、品牌化项目最高 500 万元；陈强《太空电梯》一等奖（南京中医药大学康复护理专业毕业）、人才公寓等支持、考虑来沪就业或成立 OPC；接单广场「四方共拓」整合张江科学城 2.4 万家企业需求；基地与京东云、北斗智影、中瑞概念验证中心合作；张江杯 45 部入围决赛、10 部获奖；上海「沪8条」。上观新闻（网易号转载，12-20 12:21:52，原标题《全国首个聚焦AIGC短剧的青创载体落户浦东张江，未来3年将培育千家OPC》）：标题「全国首个」、正文「全国率先」；接单广场「四方共拓」四家分工（金融数据港牵头、浦东融媒体中心支持、上海电信市场拓展、耘擎文化日常运营）；基地三大核心功能体系（AIGC 全链条培训体系、AIGC 接单变现平台、AIGC 短剧全球发行服务）、居创一体空间、边缘算力中心节点部署中；文化创意产业专项资金；基地负责人「OPC 全生命周期服务」、获奖作品优先对接孵化。独立来源 2 个（同场同事件）；上观原页 jfdaily.com/news/detail?id=1233464 返回模板壳未读，全文据网易号转载页；「全国首个」仅见上观标题，两篇正文均写「全国率先」，无第三方认定；1000 家 OPC 为三年目标、18 家为已入驻、500 万元为最高支持额度；接单广场发单量与申报细则未公布；本号 025（沪8条五档支持）与 079（市文旅局专项经费）已写过，本稿只作区分引用。",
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
    forum()
    numbers()
    art = print_cover()
    art.save(COVER, optimize=True)
    with Image.open(COVER) as saved:
        assert saved.size == (900, 383) and saved.tobytes() == art.tobytes()
    preview()
