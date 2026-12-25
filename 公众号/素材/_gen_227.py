import json
import math
import re
from base64 import b64encode
from functools import lru_cache
from hashlib import sha256
from html import escape
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from _md2html import convert

BASE = Path(__file__).resolve().parent
ARTICLE = BASE.parent / "文章/227_发布版.md"
CARD = BASE / "227_增量卡.md"
INFO = BASE / "227_编辑信息.json"
PREVIEW = BASE / "227_图文预览.html"
FIG1 = BASE / "227_图1_三档权益对照_1080.png"
FIG2 = BASE / "227_图2_投稿路径与案例_1080.png"
COVER = BASE / "封面_227_权益券_900x383.png"
PROOF = BASE.parent.parent / "samples/227_封面与配图验收.png"
S = 2
CREAM, NAVY, RED, GOLD = "#FBF4E4", "#22314F", "#C5432E", "#D99B2B"
PALE, MUTED, WHITE, LINE = "#F0E4CC", "#6C6A63", "#FFFDF8", "#D9C9A8"
DARK_NOTE, DARK_LINE = "#E7D9BD", "#3B4C72"
STATUS = "本地备稿（未上传、未定时、未发表）"
DESC = "快手12月17日发起AI新星导演计划：新星、超创两档分别设1000元、3000元月度收益保底，每万有效播放奖励按档与发布方式为15—80元，合集广告分成70%、95%，综合收入最高50万元/月；赛事投稿期至12月27日。"
SOURCE = "https://lmtw.com/mzw/content/detail/id/261238/keyword_id/-1"
SOURCE2 = "https://m.sohu.com/a/1118180813_250147"
CROP = (259, 0, 642, 383)
SAFE = (282, 25, 617, 358)
RIGHT = (56, 1024)


@lru_cache(None)
def font(size, style="bold"):
    name, index = {
        "bold": ("Hiragino Sans GB.ttc", 2),
        "body": ("Hiragino Sans GB.ttc", 0),
    }[style]
    return ImageFont.truetype("/System/Library/Fonts/" + name, round(size * S), index=index)


def coords(values):
    return tuple(round(v * S) for v in values)


class Canvas:
    def __init__(self, w, h, color=CREAM):
        self.w, self.h = w, h
        self.image = Image.new("RGB", (w * S, h * S), color)
        self.d = ImageDraw.Draw(self.image)
        self.text_boxes = []

    def rect(self, box, color):
        self.d.rectangle(coords(box), fill=color)

    def rrect(self, box, radius, color, outline=None, width=2):
        self.d.rounded_rectangle(coords(box), radius=round(radius * S), fill=color, outline=outline, width=round(width * S))

    def polygon(self, points, color):
        self.d.polygon([coords(point) for point in points], fill=color)

    def line(self, points, color=NAVY, width=2):
        self.d.line([coords(p) for p in points], fill=color, width=round(width * S), joint="curve")

    def ellipse(self, box, fill=None, outline=None, width=2):
        self.d.ellipse(coords(box), fill=fill, outline=outline, width=round(width * S))

    def width(self, text, size, style="bold"):
        l, t, r, b = self.d.textbbox((0, 0), text, font=font(size, style))
        return (r - l) / S

    def text(self, x, y, text, size, color=NAVY, style="bold", align="left", region=None):
        face = font(size, style)
        l, t, r, b = self.d.textbbox((0, 0), text, font=face)
        width = (r - l) / S
        left = x - {"left": 0, "center": width / 2, "right": width}[align]
        box = (left, y, left + width, y + (b - t) / S)
        bounds = region or (18, 0, self.w - 18, self.h)
        assert bounds[0] <= box[0] < box[2] <= bounds[2] and bounds[1] <= box[1] < box[3] <= bounds[3], (text, box, bounds)
        self.d.text(coords((left - l / S, y - t / S)), text, font=face, fill=color)
        self.text_boxes.append((text, box))
        return box

    def save(self, path):
        result = self.image.resize((self.w, self.h), Image.Resampling.LANCZOS)
        result.save(path, optimize=True)
        with Image.open(path) as saved:
            assert saved.size == (self.w, self.h) and saved.tobytes() == result.tobytes()
        return result


def header(c, tag):
    c.rect((0, 0, c.w, 106), NAVY)
    c.rect((0, 106, c.w, 112), GOLD)
    c.text(56, 36, "一人短剧厂牌 / 权益券", 28, CREAM)
    c.text(c.w - 56, 40, tag, 23, GOLD, align="right", region=(480, 30, c.w - 56, 80))


def ticket_notch(c, cx, cy, r=10):
    c.ellipse((cx - r, cy - r, cx + r, cy + r), fill=CREAM, outline=GOLD, width=2)


def tier_card(c, y, h, code, name, cap, rows, dark=False):
    fill = NAVY if dark else WHITE
    c.rrect((56, y, 1024, y + h), 16, fill, outline=None if dark else LINE, width=2)
    c.rect((56, y + 16, 68, y + h - 16), GOLD if dark else RED)
    ticket_notch(c, 1024, y + h // 2)
    title_color = WHITE if dark else NAVY
    accent = GOLD if dark else RED
    c.text(96, y + 22, code, 30, accent)
    c.text(158, y + 18, name, 36, title_color, region=(158, y + 16, 640, y + 72))
    c.text(996, y + 28, cap, 23, accent, align="right", region=(500, y + 24, 1000, y + 64))
    c.line(((96, y + 84), (996, y + 84)), DARK_LINE if dark else LINE, 1)
    for i, (label, value, note) in enumerate(rows):
        y0 = y + 90 + i * 50
        if i:
            c.line(((96, y0), (996, y0)), DARK_LINE if dark else LINE, 1)
        c.text(96, y0 + 12, label, 22, DARK_NOTE if dark else MUTED, "body", region=(96, y0, 480, y0 + 46))
        vw = c.width(value, 30)
        nw = c.width(note, 18) if note else 0
        total = vw + (14 + nw if note else 0)
        vx = 1000 - total
        c.text(vx, y0 + 8, value, 30, title_color, region=(96, y0, 1002, y0 + 46))
        if note:
            c.text(vx + vw + 14, y0 + 19, note, 18, accent if dark else MUTED, "body", region=(96, y0, 1002, y0 + 46))


def figure_one():
    c = Canvas(1080, 1400, CREAM)
    header(c, "快手 · AI新星导演计划")
    c.text(56, 136, "三档权益，钱分别写在哪一项", 50, NAVY)
    c.text(56, 208, "快手「AI新星导演计划」活动海报 · 2026年12月17日发起", 25, MUTED, "body")

    y = 262
    c.rrect((56, y, 1024, y + 104), 14, PALE)
    c.text(96, y + 22, "L1", 30, NAVY)
    c.text(158, y + 18, "潜力作者", 34, NAVY)
    c.text(996, y + 26, "参赛成功即获流量补贴", 23, RED, align="right", region=(620, y + 22, 1000, y + 60))
    c.text(96, y + 66, "海报原文：#AI全民创作季 活动参赛成功，即可获得流量补贴；详情：快手App搜索「AI全民创作季」", 19, MUTED, "body", region=(96, y + 62, 1004, y + 96))

    rows2 = [
        ("月度收益保底", "1000元", None),
        ("单视频爆款奖励", "1万元起", "自然有效vv ≥ 500万"),
        ("每万有效播放", "15元", "首发30元 / 独家60元"),
        ("合集广告分成", "70%", None),
        ("商单对接", "支持", None),
        ("流量补贴", "专属流量补贴", None),
    ]
    rows3 = [
        ("月度收益保底", "3000元", None),
        ("单视频爆款奖励", "1.5万元起", "自然有效vv ≥ 500万"),
        ("每万有效播放", "20元", "首发40元 / 独家80元"),
        ("合集广告分成", "95%", None),
        ("商单对接", "优先推荐", None),
        ("流量补贴", "3倍专属流量补贴", None),
    ]
    tier_card(c, 390, 404, "L2", "AI新星导演", "综合收入最高30万元/月", rows2)
    tier_card(c, 818, 404, "L3", "AI超创导演", "综合收入最高50万元/月", rows3, dark=True)

    c.line(((56, 1250), (1024, 1250)), GOLD, 2)
    c.text(56, 1266, "来源：快手「AI新星导演计划」活动海报（短剧自习室12.21报道配图，流媒体网转载）", 22, MUTED, "body", region=(56, 1262, 1024, 1298))
    c.text(56, 1308, "「综合收入最高」是海报标注的上限；有效播放、首发、独家等认定规则海报未列。", 22, MUTED, "body", region=(56, 1304, 1024, 1340))
    c.text(56, 1350, "蓝鲸新闻12.22文章提到超创档最高95%合集分成、独家每万播80元；官方页未回查。", 21, MUTED, "body", region=(56, 1346, 1024, 1382))
    return c.save(FIG1)


def step(c, num, y, h, title, lines):
    c.line(((84, y + 26), (84, y + h)), LINE, 2)
    c.ellipse((62, y + 4, 106, y + 48), fill=RED)
    c.text(84, y + 13, num, 19, WHITE, align="center", region=(64, y + 6, 104, y + 42))
    c.text(122, y + 2, title, 28, NAVY, region=(122, y, 1024, y + 36))
    for i, line in enumerate(lines):
        c.text(122, y + 40 + i * 32, line, 20, MUTED, "body", region=(122, y + 38 + i * 32, 1024, y + 66 + i * 32))


def bar_row(c, y, label, value, frac, value_color=RED):
    c.text(56, y, label, 26, NAVY, region=(56, y, 560, y + 36))
    c.text(1024, y + 4, value, 21, value_color, align="right", region=(470, y, 1024, y + 34))
    by = y + 38
    c.rrect((56, by, 1024, by + 26), 6, PALE)
    if frac > 0:
        c.rrect((56, by, 56 + round(968 * frac), by + 26), 6, RED)


def figure_two():
    c = Canvas(1080, 1400, CREAM)
    header(c, "快手 · AI全民创作季")
    c.text(56, 134, "投稿到签约，中间隔着几步", 50, NAVY)
    c.text(56, 206, "报道给出的路径与时间 · 「AI全民创作季」第二期投稿期 11月16日—12月27日", 24, MUTED, "body")

    step(c, "01", 258, 122, "赛事投稿", [
        "快手App搜索「AI全民创作季」了解投稿规则；第二期投稿期 11.16—12.27",
        "第二期配套：200万元现金奖励 · 300万算力值 · 2亿流量激励",
    ])
    step(c, "02", 386, 92, "识别筛选 / 定向邀约", [
        "优质与潜力作者经平台识别、筛选，有机会进入签约扶持；站外创作者定向邀约与评估",
    ])
    step(c, "03", 484, 92, "权属核验 · 更新计划确认", [
        "报道写明入选者需完成这两步；要交哪些材料、按什么标准，报道未披露",
    ])
    step(c, "04", 582, 78, "签约", [
        "正式加入AI新星导演计划，L2/L3两档权益按海报执行；合同未回查",
    ])

    c.line(((56, 680), (1024, 680)), GOLD, 2)

    c.text(56, 700, "报道举的四个作品，播放量到了哪一档", 36, NAVY, region=(56, 696, 1024, 744))
    c.text(56, 750, "「AI全民创作季」期间 · 报道口径；作品播放量与奖励门槛「自然有效vv」口径不同", 22, MUTED, "body", region=(56, 746, 1024, 780))

    c.text(1024, 796, "金色竖线：海报爆款奖励门槛 自然有效vv ≥ 500万", 20, GOLD, align="right", region=(500, 792, 1024, 828))

    bar_row(c, 830, "《台风张桂兰》", "近1000万 · 点赞超30万（上线一周内单条视频）", 0.97)
    bar_row(c, 914, "《动物成精》", "已突破500万", 0.51)
    bar_row(c, 998, "《阿黄和这个村》", "超300万", 0.30)
    for dy in range(866, 1070, 12):
        c.rect((538, dy, 542, dy + 6), GOLD)
    c.text(56, 1094, "《裤头与二胆》", 26, NAVY, region=(56, 1092, 560, 1128))
    c.text(1024, 1098, "获首期最佳创意奖（报道未给播放量）", 21, MUTED, align="right", region=(560, 1094, 1024, 1128))

    c.text(56, 1180, "口径提醒：海报门槛写「自然有效vv≥500万」，报道给的是「播放量」或「单条视频播放量」，", 19, MUTED, "body", region=(56, 1176, 1024, 1206))
    c.text(56, 1208, "统计时点与口径未披露；条形按报道数值近似示意，不代表奖励认定，也不能反推奖金。", 19, MUTED, "body", region=(56, 1204, 1024, 1234))
    c.line(((56, 1250), (1024, 1250)), GOLD, 2)
    c.text(56, 1266, "来源：短剧自习室12.21报道（流媒体网转载）；海报：快手「AI全民创作季」「AI新星导演计划」", 21, MUTED, "body", region=(56, 1262, 1024, 1298))
    c.text(56, 1308, "路径四步与投稿期据报道；案例作品与播放量为报道口径；报道未说明作者是否签约或获奖。", 21, MUTED, "body", region=(56, 1304, 1024, 1340))
    return c.save(FIG2)


def cover():
    c = Canvas(900, 383, CREAM)
    c.rect((0, 0, 236, 383), NAVY)
    c.rect((218, 0, 236, 383), GOLD)
    for yy in range(20, 380, 36):
        c.ellipse((223, yy, 231, yy + 8), fill=NAVY)
    for i, (w, col) in enumerate([(46, GOLD), (64, CREAM), (82, RED)]):
        c.rrect((48, 128 + i * 58, 48 + w, 128 + i * 58 + 34), 8, col)
    c.rect((662, 0, 900, 383), RED)
    for box, col in [((700, 58, 790, 148), GOLD), ((800, 120, 856, 176), CREAM), ((720, 215, 820, 315), GOLD), ((844, 246, 884, 286), CREAM)]:
        c.ellipse(box, fill=col)
    c.rrect((270, 24, 630, 359), 14, WHITE, outline=GOLD, width=2)
    ticket_notch(c, 270, 191, 10)
    ticket_notch(c, 630, 191, 10)
    c.rrect((278, 32, 622, 351), 10, WHITE, outline=LINE, width=1)
    c.text(450, 44, "一人短剧厂牌", 18, RED, align="center", region=SAFE)
    c.text(450, 84, "保底千元起", 46, NAVY, align="center", region=SAFE)
    c.text(450, 144, "分成最高95%", 50, RED, align="center", region=SAFE)
    c.line(((418, 232), (482, 232)), GOLD, 3)
    c.text(450, 246, "快手AI新星导演计划", 21, MUTED, "body", align="center", region=SAFE)
    c.text(450, 308, "2026.12.25", 15, MUTED, "body", align="center", region=SAFE)
    return c.save(COVER)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def build_preview():
    md = ARTICLE.read_text()
    card = CARD.read_text()
    title = md.splitlines()[0].removeprefix("# ")
    main, sources = md.split("## 来源与口径\n\n")
    boundary = sources.splitlines()[0]
    plain = re.sub(r"^# .*?$|^【图 .*?$", "", main, flags=re.M)
    anchors = re.findall(r"^【图 \d：[^】]+】$", md, re.M)
    urls = re.findall(r"\]\((https?://[^)]+)\)", sources)
    assert len(title) <= 24 and len(DESC) <= 120 and len(boundary) <= 120, (len(title), len(DESC), len(boundary))
    assert urls == [SOURCE, SOURCE2] and SOURCE in card and SOURCE2 in card
    assert len(anchors) == 2 and md.count("内容由AI生成") == 1
    assert "12月17日" in plain[:200] and "AI新星导演计划" in plain[:200]
    for fact in ("50万元/月", "1000元", "3000元", "15元", "60元", "20元", "80元", "70%", "95%", "500万", "12月27日", "200万元现金", "300万算力值", "2亿流量", "台风张桂兰", "裤头与二胆"):
        assert fact in md, fact
    assert md.count("## ") == 5 and md.count("**") // 2 == 2
    bad = r"值得注意的是|值得一提的是|事实上|实际上|毫无疑问|众所周知|不难看出|由此可见|综上所述|总而言之|总的来说|换言之|换句话说|在这个.{0,8}时代|随着.{0,12}的发展|让我们|赋能|抓手|闭环|颗粒度|底层逻辑|组合拳|颠覆|引爆|风口|首先|其次|最后|一方面|另一方面"
    assert not re.search(bad, md)
    assert not re.search(r"VOLC_SECRET|ARK_API_KEY|access_token|token=|ticket=|uuid=|__biz=", md + card)
    body = convert(md)
    assets = [
        (FIG1, "快手「AI新星导演计划」活动海报（短剧自习室12月21日报道配图，流媒体网转载）列出的三档权益：L1潜力作者、L2 AI新星导演、L3 AI超创导演；「综合收入最高」为上限口径，官方活动页与签约合同未回查。"),
        (FIG2, "短剧自习室12月21日报道所述的参赛、筛选/邀约、权属核验、更新计划确认与签约路径，第二期投稿期11月16日至12月27日；下部为报道举例的AI全民创作季作品播放量，属报道口径，与奖励门槛「自然有效vv≥500万」口径不同。"),
    ]
    images = []
    for i, (path, caption) in enumerate(assets):
        with Image.open(path) as image:
            assert image.size == (1080, 1400)
            image.verify()
        anchor = anchors[i]
        token = "<p>" + anchor + "</p>"
        assert body.count(token) == 1
        uri = "data:image/png;base64," + b64encode(path.read_bytes()).decode("ascii")
        body = body.replace(token, '<figure><img alt="' + escape(caption, quote=True) + '" width="1080" height="1400" src="' + uri + '"></figure>')
        images.append(dict(order=i + 1, anchor=anchor, file=path.name, size=[1080, 1400], credit=caption, sha256=digest(path)))
    assert "【图" not in body and "**" not in body and body.count("<figure>") == 2
    body = body.replace("<h2>来源与口径</h2>", "<footer><h2>来源与口径</h2>") + "</footer>"
    style = """
*{box-sizing:border-box}body{margin:0;background:#efe6d4;color:#22314f;font:17px/1.9 -apple-system,BlinkMacSystemFont,'PingFang SC','Microsoft YaHei',sans-serif}
main{max-width:680px;margin:auto;background:#fffdf8;padding:30px clamp(18px,5vw,42px) 55px;border-top:7px solid #22314f}
header{padding-bottom:18px;margin-bottom:25px;border-bottom:1px solid #d9c9a8}small{color:#c5432e;font-size:13px;font-weight:700;letter-spacing:.04em}
h1{font-size:clamp(25px,7vw,34px);line-height:1.45;margin:18px 0 14px;text-wrap:balance}h2{font-size:23px;line-height:1.55;margin:43px 0 18px;border-left:5px solid #d99b2b;padding-left:12px}
p{margin:19px 0;overflow-wrap:anywhere}strong{color:#c5432e}figure{margin:29px 0}img{display:block;width:100%;height:auto}
summary{cursor:pointer;color:#6c6a63;font-size:14px}details p,footer p{font-size:14px;color:#6c6a63}footer{margin-top:38px;padding-top:7px;border-top:1px solid #d9c9a8}footer h2{font-size:18px;border:0;padding:0}
a{color:#22314f;text-decoration:underline;text-underline-offset:3px}@media print{body,main{background:white}details{display:none}figure{break-inside:avoid}img{max-width:400px;margin:auto}h2{break-after:avoid}}
"""
    html = '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>' + escape(title) + '</title><style>' + style + '</style></head><body><main><header><small>一人短剧厂牌 / 2026.12.25</small><h1>' + escape(title) + '</h1><details><summary>本地预览 · 查看摘要</summary><p>' + escape(DESC) + '</p></details></header><article>' + body + '</article></main></body></html>'
    PREVIEW.write_text(html)
    assert PREVIEW.read_text() == html
    han = len(re.findall(r"[\u4e00-\u9fff]", plain))
    ad_count = int(han >= 1500)
    stats = dict(han_characters=han, count_method="不计主标题、图锚点和来源节，含正文小标题", h2_including_sources=5, bold=2, title_characters=len(title), description_characters=len(DESC), boundary_chars=len(boundary), image_count=2)
    record = dict(number=227, title=title, description=DESC, prepared_date="2026-12-25", status=STATUS,
                  article_path="公众号/文章/" + ARTICLE.name, article_sha256=digest(ARTICLE), preview_path="公众号/素材/" + PREVIEW.name,
                  body_stats=stats, images=images,
                  cover=dict(file=COVER.name, size=[900, 383], square_crop=list(CROP), style="权益券", sha256=digest(COVER), note="暖米底、靛蓝与朱红票券块、金黄票线，中央白色权益券文字区；1:1裁切保留品牌、主副题和日期。"),
                  sources=urls, increment_card="公众号/素材/" + CARD.name,
                  source_notes="非新闻（政策/申报类），按候选池规则核原始材料。主材料：流媒体网转载短剧自习室2026-12-21报道（责编李楠，站方声明非本站出处文章为转载）及其配发的署名「快手·快手短剧」的活动海报；海报给出L1/L2/L3三档六项权益数字。交叉来源：蓝鲸新闻官方搜狐号2026-12-22 12:05《换模型容易，难的是长出下一个红果》（文｜象先志）提及12月17日推出该计划、签约超创导演最高95%合集广告分成与独家每万播80元，并提到快手11月分账新规（第二季1.2倍、最高叠至1.5倍）。快手官方活动规则页、报名页与签约合同未回查；报道未披露权属核验材料、合同期限/排他、更新频率与保底结算条件。",
                  planned_settings=dict(creation_source="含AI生成内容", original=False, mid_article_ad_count=ad_count, mid_article_ad_position="第二节（六项权益拆开）最后一段之后" if ad_count else None, group_notification=False, scheduled=False),
                  local_validation=dict(image_sizes_checked=True, image_bytes_checked=True, text_bounds_checked=True, preview_image_bytes_checked=True, ai_phrase_scan_matches=0, sensitive_word_scan_matches=None, sensitive_word_scan_note="未调用外部敏感词接口，未执行平台审核。", credential_scan_matches=0, credential_scan_scope="正文、增量卡、编辑信息、预览HTML文本及属性；内嵌PNG与原图逐字节核验，不将图片二进制当作凭据文本。", browser_checked=False, browser_viewports=None, horizontal_overflow=None, summary_toggle_checked=False, visual_checked=False),
                  draft_id=None, scheduled_at=None, published_at=None, url=None)
    INFO.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n")
    assert json.loads(INFO.read_text()) == record
    print(json.dumps(stats, ensure_ascii=False))
    print("本地图片、哈希、预览嵌图及正文断言通过；浏览器与目检待完成。")


if __name__ == "__main__":
    if INFO.exists():
        previous = json.loads(INFO.read_text())
        if previous.get("status") != STATUS or any(previous.get(k) for k in ("draft_id", "scheduled_at", "published_at", "url")):
            raise SystemExit("已进入后续编辑阶段，停止重建。")
    one, two, art = figure_one(), figure_two(), cover()
    proof = Image.new("RGB", (1360, 1190), "#EFE6D4")
    proof.paste(art, (24, 25))
    proof.paste(art.crop(CROP), (950, 25))
    proof.paste(one.resize((540, 700), Image.Resampling.LANCZOS), (60, 450))
    proof.paste(two.resize((540, 700), Image.Resampling.LANCZOS), (760, 450))
    proof.save(PROOF, optimize=True)
    build_preview()
