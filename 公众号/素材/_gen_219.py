"""219 | 本地绘图、离线预览及交稿检查。已进入后台的编辑记录不覆盖。"""
import json
import re
from base64 import b64encode
from hashlib import sha256
from html import escape
from pathlib import Path

from PIL import Image

from _cover_219 import DEST as COVER, print_cover
from _fig_219 import FIG1, FIG2, data, stage
from _md2html import convert

BASE = Path(__file__).resolve().parent
ARTICLE = BASE.parent / "文章/219_发布版.md"
PREVIEW = BASE / "219_图文预览.html"
INFO = BASE / "219_编辑信息.json"
CARD = BASE / "219_增量卡.md"
DESC = ("横店1—11月接待竖屏剧剧组3223个、同比减少6.85%，传统剧剧组364个、减少22.39%；"
        "7月扶持后Q3竖屏短剧项目环比增25%。基地负责人称AI现阶段是效率工具，替身岗位收缩最明显；"
        "「横店落地签」与新岗位也在长出来。")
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
    assert "12月17日" in plain[:120] and "横店" in plain[:120]
    body = convert(md)
    assert body.count("<h2>") == 6 and body.count("<strong>") == 3
    images = []
    assets = [
        (FIG1, 1400, "据中新网「三里河」12-21 报道整理（单源）。剧组数与增长数字为横店提供给媒体的口径，原文未写第三方复核；「传统剧剧组」「竖屏剧剧组」定义原文未给；60% 与 25% 为三季度对二季度环比。"),
        (FIG2, 1400, "据中新网「三里河」12-21 报道整理（单源）。替身收缩、中腰部承压、横漂转型与新岗位均为报道中转述的横店观察或说法，非统计数据；原文称入驻企业为「头部ai短剧公号」，疑为「公司」笔误。"),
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
    record = dict(number=219, title=title, description=DESC, prepared_date="2026-12-22",
                  status=STATUS, article_path="公众号/文章/"+ARTICLE.name,
                  article_sha256=digest(ARTICLE), preview_path="公众号/素材/"+PREVIEW.name,
                  body_stats=stats, images=images,
                  cover=dict(file=COVER.name, size=[900, 383], square_crop=[259, 0, 642, 383],
                             note="左侧三条（竖屏剧组少6.85%、传统剧组少22.39%、Q3 竖屏项目环比+25%）；右侧徽章「3223 / 竖屏剧组」与四行（传统剧组 364 个 · -22.39%、竖屏剧组 3223 个 · -6.85%、7 月扶持后 Q3 环比 +60% / +25%、横店口径 · 未获第三方复核）；居中裁切保留 tag「横店 · 剧组」、主题「横店竖屏剧组少6.85%」「AI在抢哪些镜头」与下方两行「3223 个 · 364 个 · 环比 +25%」「中新网「三里河」· 单源报道」。",
                             sha256=digest(COVER)), sources=urls, increment_card="公众号/素材/"+CARD.name,
                  source_notes="中新网·三里河《AI冲击下横店探索产业升级》，2026-12-21 15:12:33，来源：三里河（文末署名：总策划 俞岚、策划 周锐、统筹 王庆凯、执笔 李金磊、责编 程春雨、编辑 黄蕾；页面显示 作者/责任编辑 刘阳禾）：12 月 17 日晚横店影视城广州街·香港街园区，31 岁的演员宋垒背后被点燃从高处跃下、29 岁的演员赵学文从 10 多级楼梯翻滚；2026 年 1 至 11 月横店接待传统剧剧组 364 个、同比减少 22.39%，竖屏剧剧组 3223 个、同比减少 6.85%（原文写「数据显示」）；横店有关负责人称真人竖屏短剧的开机规模、整体制作体量有所回落，大量标准化群像大场面、吊威亚、爆破等高成本高风险镜头越来越多借助 AI 生成辅助完成；「AI 现阶段更多是效率工具」；「目前横店剧组拍摄的基本盘，依然以横屏长剧、主旋律作品为主」及三样底气（体系化实景资产、全链条配套生态、成熟稳定专业协作体系）；「AI 负责前期预演、辅助特效制作，核心戏份、人物表演、关键场景落地横店实拍」；7 月扶持政策（50 万平方米摄影棚、20 万平方米现代戏场景免费使用、60 元/晚剧组置景用房、续集专项回馈，向现代戏、电影、综艺倾斜）；三季度对比二季度现代戏、院线电影项目增长 60%、竖屏短剧项目增长 25%（原文写「统计显示」）；2026 年暑期面向散客推出 388 元起「短剧拍摄体验」（宫廷、逆袭、谍战、武侠、民国等题材，编剧可按游客诉求定制），「全资进组」被称「横店落地签」，「十一」单日开拍体验组超 60 组，前三季度入境游客量同比增长 245%（横店提供给三里河的数据）；横店观察：实力派演员替代性很低、依赖套路化表演与同质化面孔的中腰部演员承压、替身岗位收缩最为明显、背景路人群像与演员替身是 AI 优先替代方向；赵学文（学武术八年）与宋垒（13 年演员）引语；横店引导「横漂」转型为游客短剧指导、沉浸式演艺造梦师、实景互动演员；新岗位 AI 提示词工程师、AI 分镜师、虚拟制片统筹、数字人调校师（把片场审美、实拍经验注入 AI 生产流程，既懂传统剧组流程、又能熟练运用 AI 工具的复合型人才）；枫叶互动、巨豹互娱等「头部ai短剧公号」（原文如此）入驻，带动近千名复合型人才就业；横店数智影视创孵中心（OPC 社区）成立 4 个多月、吸纳公司近 20 家。第一财经（中新网 2026-12-04 13:17 转载，作者缪琦；读自池内 12-05 扫描条已读记录，本轮未重新打开原文）：横店影视城口径 2025 年接待微短剧剧组 4016 个（+237.48%）、2026 年前 10 个月短剧接片量 2900 多个。独立来源 1 个（中新网·三里河，单源；搜狐号同稿转发不计第二源）；剧组数字与增长数字均为横店提供给媒体的口径，原文未写第三方复核；「传统剧剧组」「竖屏剧剧组」定义未给；60%/25% 是环比不是同比；第一财经「短剧接片量」与本文「竖屏剧剧组」统计项与区间不同、不能相减；7 月扶持分项（50 万+20 万）与本号 157 引的「70 余万平方米」「新增超 20 万平方米」对不上；本号 157（11-30）与 216（张江）、217、218 只作区分引用。",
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
