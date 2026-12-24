"""224 | 本地绘图、离线预览及交稿检查。已进入后台的编辑记录不覆盖。"""
import json
import re
from base64 import b64encode
from hashlib import sha256
from html import escape
from pathlib import Path

from PIL import Image

from _cover_224 import DEST as COVER, print_cover
from _fig_224 import FIG1, FIG2, boundaries, cases
from _md2html import convert

BASE = Path(__file__).resolve().parent
ARTICLE = BASE.parent / "文章/224_发布版.md"
PREVIEW = BASE / "224_图文预览.html"
INFO = BASE / "224_编辑信息.json"
CARD = BASE / "224_增量卡.md"
DESC = ("12月22日AIPPI中国分会发布2026年度版权典型案件，其中4件涉微短剧与AI制作："
        "短剧改小说赔30万，AI二创《甄嬛传》推游戏赔36万，LoRA训练划清复制权边界，广电治理延至网盘与浏览器。")
STATUS = "本地备稿（未上传、未定时、未发表）"
STYLE = """
:root{color-scheme:light}
*{box-sizing:border-box}
body{margin:0;background:#ece6d8;color:#1b1d1a;font:17px/1.88 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}
main{max-width:678px;margin:0 auto;padding:29px clamp(18px,5vw,42px) 56px;background:#fcf9f1;border-top:6px solid #1b1d1a}
header{border-bottom:1px solid #c8beaa;padding-bottom:14px;margin-bottom:24px}
small{color:#b53421;font-size:13px;font-weight:600;letter-spacing:.06em}
h1,h2{font-family:"Songti SC",STSong,"Songti TC",serif;color:#1b1d1a;line-height:1.42;font-weight:900;text-wrap:balance}
h1{font-size:clamp(23px,7vw,34px);margin:14px 0}
h1 span{display:block}
h2{font-size:clamp(22px,4vw,25px);margin:41px 0 16px}
h2:before{display:block;content:"";height:3px;width:39px;background:#b53421;margin-bottom:11px}
details,footer{color:#5c5649;font-size:14px;line-height:1.8}
summary{cursor:pointer}
details p,footer p{margin:12px 0}
p{margin:18px 0;overflow-wrap:anywhere}
strong{color:#103e40}
figure{margin:26px 0}
img{display:block;width:100%;height:auto}
footer{border-top:1px solid #c8beaa;margin-top:40px}
footer h2{font-size:18px;margin:20px 0 14px}
footer h2:before{display:none}
a{display:inline-block;color:#103e40;text-decoration:none;border-bottom:1px solid #b9ae96}
@media print{body,main{background:white}details{display:none}figure{break-inside:avoid}img{max-width:404px;margin:auto}h2{break-after:avoid}}
"""
SOURCE_NOTES = (
    "知产财经网（2026-12-22 18:36，来源：TA娱乐法）《2026年度AIPPI中国分会版权典型案件正式发布》："
    "共12件年度典型案件，其中4件直接相关：案件10（广州互联网法院2025-11-05一审/广州知产法院2026-03-17二审维持并已履行，"
    "知乎作者聂某某笔名月某1.45万字《阮阮》2024-05-02首发独家授权A公司五年；B主导、D承制、C发行付费短剧《不再说从前》2024-08-19上线，"
    "原告称播放量过亿；换主角名+加支线仍按主线、人设、情节序列、标志性场景和核心台词认定实质性相似，三被告共同侵害改编、摄制、信网权，"
    "不侵复制权，原告诉请200万、被告拒交收益数据，酌定共同赔偿30万元含合理开支）；"
    "案件8（广州互联网法院2026-05-08一审，《甄嬛传》AI二创推广游戏，判赔36万元、接手方连带10.3万元）；"
    "案件3（上海金山法院2025-11-03一审/上海知产法院2026-04-29二审维持，截《斗XXX》二十余张角色图建训练图包并炼2个LoRA模型生图售卖，"
    "截原图做图包侵复制权，输入训练不当然复制、生成物实质相似才侵复制权，模型和AI图不构成作品不侵改编权，平台免责，摘要未公布判赔额）；"
    "案件2（广电总局2026-11-28通报，覆盖微短剧与AI魔改，百度网盘、迅雷云盘、微博、360、夸克搜索、悟空浏览器处置违规账号和链接，属行政监管非民事判决）。"
    "知产财经网（2026-12-22 18:27，附判决报道）补充案件8细节：原告优某公司，被告御某公司、某杭州公司、易某公司；"
    "2024年9-10月抖音取证6名达人104个视频（两类AI二创形式）；抖音二创规则仅限非商用途、禁止直接商业推广；"
    "法院驳回原告禁止AI编辑的主张（AI只是技术之一）；6人中5人于2024-11-13后转签易某公司、2025-08复取证仍未下架；"
    "原告按CPM 7.14元与3.5亿次播放推算249.9万未获采信；判赔35万经济损失+1万合理开支，易某连带10万+3000元。"
    "两篇均刊发于知产财经网，未核对判决书原件。"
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
    assert all(url in CARD.read_text() for url in urls) and len(urls) == 2
    assert len(title) <= 24 and len(DESC) <= 120 and len(boundary) <= 120, (
        len(title), len(DESC), len(boundary)
    )
    assert md.count("内容由AI生成") == 1 and len(anchors) == 2
    assert "12月22日" in plain[:120] and "微短剧" in plain[:120]
    body = convert(md)
    assert body.count("<h2>") == 6 and body.count("<strong>") == 3
    images = []
    assets = [
        (FIG1, 1400, "据知产财经网12月22日两篇报道整理（典型案件发布稿来源TA娱乐法，另一篇为《甄嬛传》案附判决报道），未核对判决书原件。四件案例裁判/通报落在2025-11至2026-11；案件3摘要未公布判赔额。"),
        (FIG2, 1400, "按案件10（终审）、案件8（一审）、案件3（终审）裁判要点整理三组踩线与技术边界；案件2属广电总局行政监管通报。涉案公司名按原文匿名。"),
    ]
    for i, (file, h, caption) in enumerate(assets, 1):
        with Image.open(file) as im:
            assert im.size == (1080, h)
            im.verify()
        anchor = anchors[i - 1]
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
<main><header><small>一人短剧厂牌　/　2026.12.24</small>
<h1>{heading}</h1><details><summary>本地预览　·　查看摘要</summary><p>{escape(DESC)}</p></details></header>
<article>{body}</article></main></body></html>
"""
    PREVIEW.write_text(html)
    assert PREVIEW.read_text() == html and html.count("<figure>") == 2
    han = len(re.findall(r"[\u4e00-\u9fff]", plain))
    stats = dict(han_characters=han,
                 count_method="不计主标题、图锚点和来源节，含正文小标题",
                 h2_including_sources=md.count("## "), bold=md.count("**") // 2,
                 title_characters=len(title), description_characters=len(DESC),
                 image_count=len(images), boundary_chars=len(boundary))
    assert han >= 1500
    print(PREVIEW.name, stats)
    record = dict(number=224, title=title, description=DESC, prepared_date="2026-12-24",
                  status=STATUS, article_path="公众号/文章/" + ARTICLE.name,
                  article_sha256=digest(ARTICLE), preview_path="公众号/素材/" + PREVIEW.name,
                  body_stats=stats, images=images,
                  cover=dict(file=COVER.name, size=[900, 383], square_crop=[259, 0, 642, 383],
                             style="报纸头版",
                             note="报纸头版风格：双线黑框、报头「一人短剧厂牌」+日期「2026.12.24」+「微短剧 · 版权」；左栏「01 / 判例」三条（36万、30万、LoRA）；右栏「02 / 划界」五条与旋转红印章「案读 12·24」；居中 1:1 裁切保留红眉「案读 · AIPPI 2026 版权典型案」、双行大题「甄嬛传AI二创赔36万」「短剧改小说赔30万」、副题「换名加支线仍侵权 · 商用二创越线」及来源行。",
                             sha256=digest(COVER)),
                  sources=urls, increment_card="公众号/素材/" + CARD.name,
                  source_notes=SOURCE_NOTES,
                  planned_settings=dict(creation_source="含AI生成内容", original=False,
                                        mid_article_ad_count=1,
                                        mid_article_ad_position="第二节（《甄嬛传》AI二创案）最后一段之后",
                                        group_notification=False, scheduled=False),
                  draft_id=None, scheduled_at=None, published_at=None, url=None)
    INFO.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n")
    assert json.loads(INFO.read_text()) == record
    print(INFO.name, "已回读")


if __name__ == "__main__":
    if INFO.exists():
        previous = json.loads(INFO.read_text())
        if previous.get("status") != STATUS or any(previous.get(k) for k in ("draft_id", "scheduled_at", "published_at", "url")):
            raise SystemExit("已进入后续编辑阶段，停止重建。")
    cases()
    boundaries()
    art = print_cover()
    art.save(COVER, optimize=True)
    with Image.open(COVER) as saved:
        assert saved.size == (900, 383) and saved.tobytes() == art.tobytes()
    art.crop((259, 0, 642, 383)).save("/tmp/cover_224_square.png")
    preview()
