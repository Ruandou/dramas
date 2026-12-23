"""222 | 本地绘图、离线预览及交稿检查。已进入后台的编辑记录不覆盖。"""
import json
import re
from base64 import b64encode
from hashlib import sha256
from html import escape
from pathlib import Path

from PIL import Image

from _cover_222 import DEST as COVER, print_cover
from _fig_222 import FIG1, FIG2, data, stage
from _md2html import convert

BASE = Path(__file__).resolve().parent
ARTICLE = BASE.parent / "文章/222_发布版.md"
PREVIEW = BASE / "222_图文预览.html"
INFO = BASE / "222_编辑信息.json"
CARD = BASE / "222_增量卡.md"
DESC = ("12月22日，中国网络视听协会在北京房山发布“2026金橙指数”：样本覆盖2025年6月至2026年10月的"
        "七大品类逾50万部作品，设四项一级指标。协会秘书长周结概括微短剧四个走向："
        "多元跨越、人物驱动、IP系列、全民共创。")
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
    "新华社《新华鲜报丨微短剧发展进入“高位进阶、多元扩容”新阶段》，2026-12-22 19:50:49，记者白瀛，编辑赵文涵：中国网络视听协会 12 月 22 日在京发布视听节目综合评价体系“2026金橙指数”，测算样本覆盖 2025 年 6 月至 2026 年 10 月上线播出的七个品类逾 50 万部作品；微短剧进入“高位进阶、多元扩容”新阶段；四个走向——从“套路复刻”走向“多元跨越”（《马背摇篮》《扁担银行》《荆棘花开》《万家灯火之小巷无小事》）、从“钩子驱动”走向“人物驱动”（《盛夏芬德拉》《小满人间》《冒姓琅琊》系列第三部）、从“单部爆款”走向“IP系列”（今年 9 月某短剧平台系列 IP 由 8 月 23 个增至 41 个，AI 剧百强榜 61 部为系列续作，一些高分系列均超 10 季）、从“科班主导”走向“全民共创”（《持械入宋》6 名主创均非影视科班出身、涵盖网约车司机、送货员等基层从业者，该系列全网累计播放量突破 120 亿次；浙江缙云县南湖村《好一朵山茶花》第一集播放超 30 万次、带动茶油产业增收超百万元）；协会秘书长周结引语（精品微短剧故事内核共性：对未知的探索、对不公的反抗、对尊严的坚守、对家庭的责任；头部微短剧 IP 化趋势倒逼人物弧光、世界观构建与叙事连贯性的长线规划）。"
    "国家广电智库（流媒体网 2026-12-23 刊发，责编李楠，中国网络视听协会供稿）《2026金橙指数发布:揭示视听行业新趋势》：12-22 发布会北京房山，中国网络视听协会与北京市房山区人民政府联合主办；金橙指数由中国网络视听协会出品，中国传媒大学国家传播创新研究中心全程参与设计开发，清华大学、北京大学、中国人民大学、云合数据提供学术与技术支持，至今已连续发布三年；四项一级指标传播力、引导力、影响力、公信力，传播力+影响力+公信力为客观指数（权重约占三分之二，覆盖全网可比播放表现、社交热度、搜索热度、用户反馈活跃度等 7 项二级指标、20 余项三级指标），引导力为专业指数（权重约占三分之一，围绕思想性、观赏性、艺术性、创新性，综合主流媒体报道、专业评论、行业从业者多方观点等舆情数据）；观测窗 2025-06—2026-10，七大内容赛道（微短剧、播客、综艺、纪录片、动画片、网络故事片、电视剧（网络剧）），累计测算作品超 50 万部、整体数据处理规模达千亿级；中文播客听众规模突破 1.5 亿；网络故事片 2026 年 1—10 月备案 985 部；上线“金橙指数”网络视听作品常态化数据监测平台（面向主管部门的专业版数据可视化看板 + 面向全行业开放的微信小程序“金橙表现力”）。"
    "北京商报（今日头条转载，剧短短 2026-12-22 20:40）《金橙指数怎样为微短剧立起评价标尺？四项一级指标三十余项三级，年度真人与人工智能短剧成果房山发布》：11 项二级指标、30 余项三级指标；称协会联合中国社会科学院新闻与传播研究所、中国传媒大学国家传播创新研究中心共同打造（与国家广电智库稿不一致，待核）；两场专题对话（“守正创新——微短剧精品创作与价值表达”与“匠心入屏——视听……地方文旅发展”）；房山推介周口店遗址、云居寺、十渡等取景点位。独立来源 3 个（新华社、国家广电智库、北京商报）；样本为七品类合计、微短剧单品类未单列；“某短剧平台”“AI 剧百强榜”未点名；《持械入宋》120 亿次与 DataEye 12-22 综合稿 180 亿次（截至 12-16）口径不同、不混用；权重为约数，算法与评审构成未披露。"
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
    assert "12月22日" in plain[:120] and "金橙" in plain[:120]
    body = convert(md)
    assert body.count("<h2>") == 6 and body.count("<strong>") == 3
    images = []
    assets = [
        (FIG1, 1400, "据新华社（12-22）、国家广电智库（12-23，中国网络视听协会供稿）与北京商报（12-22）报道整理（三源）。指标与权重为协会发布口径；权重是约数，具体算法未披露；11 项二级、30 余项三级为北京商报口径。"),
        (FIG2, 1400, "据新华社（12-22）与国家广电智库（12-23）报道整理。四个走向及举例为 2026 金橙指数微短剧板块结论（协会秘书长周结概括）；“某短剧平台”“AI剧百强榜”未点名，120 亿次未给统计方法。"),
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
    record = dict(number=222, title=title, description=DESC, prepared_date="2026-12-23",
                  status=STATUS, article_path="公众号/文章/"+ARTICLE.name,
                  article_sha256=digest(ARTICLE), preview_path="公众号/素材/"+PREVIEW.name,
                  body_stats=stats, images=images,
                  cover=dict(file=COVER.name, size=[900, 383], square_crop=[259, 0, 642, 383],
                             note="左侧三条（四项一级指标、样本逾50万部、AI剧百强61部续作）；右侧徽章「2/3 客观指数」与四行（12-22 北京房山发布、样本逾 50 万部 · 七品类、四个走向 · 系列 IP 41 个、协会口径 · 部分待核）；居中裁切保留 tag「指数 · 评价」、主题「金橙指数发布」「微短剧四个走向」与下方两行「50万部样本 · 4项一级指标」「新华社 · 广电智库 · 北京商报」。",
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
