"""220 | 本地绘图、离线预览及交稿检查。已进入后台的编辑记录不覆盖。"""
import json
import re
from base64 import b64encode
from hashlib import sha256
from html import escape
from pathlib import Path

from PIL import Image

from _cover_220 import DEST as COVER, print_cover
from _fig_220 import FIG1, FIG2, data, stage
from _md2html import convert

BASE = Path(__file__).resolve().parent
ARTICLE = BASE.parent / "文章/220_发布版.md"
PREVIEW = BASE / "220_图文预览.html"
INFO = BASE / "220_编辑信息.json"
CARD = BASE / "220_增量卡.md"
DESC = ("流媒体网·视听潮《2026年“AI+网络视听”调研报告》：AI真人短剧每分钟成本从约4000～5000元降到约1000元；"
        "前8个月上线微短剧43万部、AI占比超九成，5000万播放回本线达标不足1.3%。报告还归纳五种平台合作模式。")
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
    assert all(url in CARD.read_text() for url in urls) and len(urls) == 1
    assert len(title) <= 24 and len(DESC) <= 120 and len(boundary) <= 120
    assert md.count("内容由AI生成") == 1 and len(anchors) == 2
    assert "12月21日" in plain[:120] and "AI" in plain[:120]
    body = convert(md)
    assert body.count("<h2>") == 6 and body.count("<strong>") == 3
    images = []
    assets = [
        (FIG1, 1400, "据流媒体网·视听潮《2026年“AI+网络视听”调研报告》12-21 整理（单源）。数字为报告口径或其转述口径（含 DataEye 等），未回查原始报告；统计区间不同，不能互相换算。"),
        (FIG2, 1400, "据流媒体网·视听潮《2026年“AI+网络视听”调研报告》12-21 整理（单源）。五种合作模式为报告归纳，部分项目会混合两种以上；例子中《封刀》为爱奇艺 AI 动画、灵创剧场为芒果 TV。"),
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
    record = dict(number=220, title=title, description=DESC, prepared_date="2026-12-22",
                  status=STATUS, article_path="公众号/文章/"+ARTICLE.name,
                  article_sha256=digest(ARTICLE), preview_path="公众号/素材/"+PREVIEW.name,
                  body_stats=stats, images=images,
                  cover=dict(file=COVER.name, size=[900, 383], square_crop=[259, 0, 642, 383],
                             note="左侧三条（AI真人剧每分钟1000元、前8月上线43万部、回本线达标不足1.3%）；右侧徽章「1000 / 元 / 分钟」与四行（2025 约 4000～5000 元/分、2026 约 1000 元/分、前 8 个月 43 万部 · AI 九成、报告口径 · 未回查原始报告）；居中裁切保留 tag「报告 · 成本」、主题「AI短剧每分钟1000元」「省下的钱和没算的账」与下方两行「43 万部 · 13 倍 · 回本线 1.3%」「流媒体网·视听潮 · 单源报告」。",
                             sha256=digest(COVER)), sources=urls, increment_card="公众号/素材/"+CARD.name,
                  source_notes="流媒体网·视听潮《2026年“AI+网络视听”调研报告》，2026-12-21，作者 林沛｜视听潮，责编 凌美；摘要注明为《“TV地标”（2026）广电和网络视听综合实力大型调研报告》的一部分。已读到：2026 一季度全行业上线微短剧约 12.8 万部、其中 AI 微短剧约 12.2 万部（占比超 95%）；前 8 个月上线微短剧 43 万部（2025 全年的 13 倍）、AI 剧占比超九成；2025 年 AI 真人短剧每分钟成本约 4000～5000 元、2026 年降到约 1000 元，AI 漫剧从 2024 年约 1.5 万元/分钟降到 2026 年约 1000 元、一部漫剧总成本约 10 万～12 万元，60 集×2 分钟腰部剧真人五六十万元→AI 不到 20 万元；承制市场报价每分钟 1000～2000 元（高品质 3000～5000 元）、30 集以上承制总预算多数 7 万～20 万元；分账自主 30 集以上算力+人工综合成本普遍 7 万～8 万元；DataEye：2026 上半年抖音端新上线 AI 剧与漫剧 22.19 万部、破亿 1055 部（0.47%）、AI 漫剧爆款率不足 0.1%、以 5000 万播放为回本门槛达标不足 1.3%（约每 77 部 1 部）；春节档真人短剧上线量约 AI 剧 1/50、总播放量 25 倍；五种合作模式（定制承制、平台自制进组、分账自主、创投孵化、工具开放自助），例：爱奇艺 AI 动画《封刀》（定制承制）、芒果 TV 灵创剧场（自制进组）、爱奇艺纳逗 AIGC 创投大会与 B 站 AI 影像大赛（创投孵化）、剪映/腾讯 Work Rally/B 站（工具自助）；单部译制成本约 300～500 元、降超 80%，听花岛副总裁、总编审臧楠称 6～7 小时可完成多语种版本，杭州容量互娱 20 种语言 100 多国；《嘘！她是渡梦师》XR+AI、约百平方米虚拟影棚、全剧 7 天、省 60% 以上场景制作成本、红果首日热度近 3500 万；15 秒边界（现有大模型不支持中长视频生成）；4 月 7 日红果低质漫剧专项治理一周下架 3522 部；AI 剧制作公司负责人 juju：每部剧三轮人工审核、素材合规性核查 3 天；芒果 TV 副总裁、CTO 卢海波：生成与后处理工作量约 4:6；DataEye 研究院 2026-08 监测单日 AI 短剧、AI 漫剧招聘岗位超 1.9 万个；深圳市人社局口径人才缺口约 1 万人；校招 AI 相关岗位占比 35.8%；第 16 号令《微短剧发展管理办法》第三十四条（9-1 施行）要求 AI 微短剧每集明显位置添加提示标识；11-01 至 12 月底微短剧低俗化同质化专项治理。独立来源 1 个（流媒体网·视听潮，单源）；报告转述 DataEye、中国网络视听发展研究报告等第三方数据未逐一回查；12.8 万/12.2 万与 43 万统计区间不同且未标统计方；五种合作模式为报告归纳。",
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
