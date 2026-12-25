import json
import re
from base64 import b64encode
from functools import lru_cache
from hashlib import sha256
from html import escape
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from _md2html import convert

BASE = Path(__file__).resolve().parent
ARTICLE = BASE.parent / "文章/228_发布版.md"
CARD = BASE / "228_增量卡.md"
INFO = BASE / "228_编辑信息.json"
PREVIEW = BASE / "228_图文预览.html"
FIG1 = BASE / "228_图1_两条续作时间线_1080.png"
FIG2 = BASE / "228_图2_破亿名单与真人席位_1080.png"
COVER = BASE / "封面_228_时间轴_900x383.png"
PROOF = BASE.parent.parent / "samples/228_封面与配图验收.png"

S = 2
DEEP, CARD_BG, ORANGE, AMBER = "#163B35", "#F7F4EC", "#DE6B3C", "#E9A13B"
INK, MUTED, FIG_BG, LINE = "#22302C", "#6B7671", "#EEF3EC", "#D3E0D8"
PALE, SOFT = "#A9C2B8", "#4E6E63"

STATUS = "本地稿（未进后台，未发表、未定时、未群发、未标原创）"
DESC = "《太奶奶5》10月31日红果上线，24小时热度12068万，是近半年唯一破亿真人短剧。界面新闻称今年仅两部真人短剧破亿，另有报道可数出四部；本文核对太奶奶五季与少夫人三部的数据口径、红果榜单真人席位与平台激励方向。"
SOURCES = [
    "https://www.jiemian.com/article/15482131.html",
    "https://www.163.com/dy/article/LAOFH1JG0531KHEM.html",
    "https://news.qq.com/rain/a/20261115A0C7FN00",
    "https://timeline.sohu.com/news/FXLhliVDK3",
    "https://www.thepaper.cn/newsDetail_forward_34504870",
    "https://k.sina.cn/article_6105713761_16bedcc6102001yib6.html",
]
CROP = (259, 0, 642, 383)
SAFE = (282, 25, 617, 358)


@lru_cache(None)
def font(size, style="bold"):
    name, index = {"bold": ("Hiragino Sans GB.ttc", 2), "body": ("Hiragino Sans GB.ttc", 0)}[style]
    return ImageFont.truetype("/System/Library/Fonts/" + name, round(size * S), index=index)


def coords(values):
    return tuple(round(v * S) for v in values)


class Canvas:
    def __init__(self, w, h, color=FIG_BG):
        self.w, self.h = w, h
        self.image = Image.new("RGB", (w * S, h * S), color)
        self.d = ImageDraw.Draw(self.image)
        self.text_boxes = []

    def rect(self, box, color):
        self.d.rectangle(coords(box), fill=color)

    def rrect(self, box, radius, color, outline=None, width=2):
        self.d.rounded_rectangle(
            coords(box), radius=round(radius * S), fill=color, outline=outline, width=round(width * S)
        )

    def line(self, points, color=INK, width=2):
        self.d.line([coords(p) for p in points], fill=color, width=round(width * S), joint="curve")

    def ellipse(self, box, fill=None, outline=None, width=2):
        self.d.ellipse(coords(box), fill=fill, outline=outline, width=round(width * S))

    def width(self, text, size, style="bold"):
        l, t, r, b = self.d.textbbox((0, 0), text, font=font(size, style))
        return (r - l) / S

    def text(self, x, y, text, size, color=INK, style="body", align="left", region=None):
        face = font(size, style)
        l, t, r, b = self.d.textbbox((0, 0), text, font=face)
        width = (r - l) / S
        left = x - {"left": 0, "center": width / 2, "right": width}[align]
        box = (left, y, left + width, y + (b - t) / S)
        bounds = region or (18, 0, self.w - 18, self.h)
        assert bounds[0] <= box[0] < box[2] <= bounds[2] and bounds[1] <= box[1] < box[3] <= bounds[3], (
            text,
            box,
            bounds,
        )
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
    c.rect((0, 0, 1080, 106), DEEP)
    c.rect((0, 106, 1080, 112), ORANGE)
    c.text(56, 38, "一人短剧厂牌", 26, CARD_BG, "bold")
    c.text(1024, 42, tag, 22, AMBER, "bold", "right")


def figure_one():
    c = Canvas(1080, 1400, FIG_BG)
    header(c, "两条续作时间线")
    c.text(56, 138, "《太奶奶》五季 × 《少夫人来自东北》三部", 38, INK, "bold")
    c.text(56, 192, "同一平台的两条续作：首日、次日、24小时、预约量与播放量，各报道口径不同", 19, MUTED)

    # ---- 太奶奶 1-5 季 ----
    c.rect((56, 250, 66, 286), ORANGE)
    c.text(82, 248, "《太奶奶》五季｜从50亿播放到首日12068万", 30, INK, "bold")
    centers_a = [153, 346, 540, 734, 927]
    axis_a = 366
    c.line([(centers_a[0], axis_a), (centers_a[-1], axis_a)], "#AFC5B9", 4)
    cols_a = [
        ("第1部", "截至2025年末", "播放超50亿"),
        ("第2部", "红果首部", "首日热度破亿"),
        ("第3部", "2025年峰值", "20164万"),
        ("第4部", "2026.02.18 上线", "次日1.7亿"),
        ("第5部", "2026.10.31 上线", "首日12068万"),
    ]
    for i, (cx, (name, small, big)) in enumerate(zip(centers_a, cols_a)):
        last = i == len(centers_a) - 1
        if last:
            c.ellipse((cx - 18, axis_a - 18, cx + 18, axis_a + 18), fill=ORANGE)
            c.ellipse((cx - 22, axis_a - 22, cx + 22, axis_a + 22), fill=None, outline=AMBER, width=3)
        else:
            c.ellipse((cx - 9, axis_a - 9, cx + 9, axis_a + 9), fill=SOFT)
        c.text(cx, 314, name, 21, ORANGE if last else INK, "bold", "center", region=(cx - 96, 300, cx + 96, 346))
        c.text(cx, 392, small, 16, MUTED, "body", "center", region=(cx - 96, 380, cx + 96, 412))
        c.text(cx, 414, big, 20, ORANGE if last else INK, "bold", "center", region=(cx - 96, 406, cx + 96, 444))

    c.rrect((56, 470, 1024, 600), 14, CARD_BG, LINE, 2)
    c.text(80, 486, "复算与口径", 20, ORANGE, "bold")
    c.text(80, 518, "首日12068万 ÷ 《太奶奶3》峰值20164万 ≈ 59.8%（约六成）", 19, INK)
    c.text(80, 546, "预约量：380万（2026.02.20 发稿时）→ 1560万（上线前），约4.1倍", 19, INK)
    c.text(80, 574, "前四部全网累计播放超200亿；第四部上线24小时收藏超200万（新腕儿、红星新闻）", 17, MUTED)

    # ---- 少夫人 1-3 部 ----
    c.rect((56, 652, 66, 688), ORANGE)
    c.text(82, 650, "《少夫人来自东北》三部｜播放量30亿与8700万", 30, INK, "bold")
    centers_b = [217, 540, 863]
    axis_b = 768
    c.line([(centers_b[0], axis_b), (centers_b[-1], axis_b)], "#AFC5B9", 4)
    cols_b = [
        ("第1部", "2026年2月上线", "次日热度破亿", "霸榜13天，29天播放30亿"),
        ("第2部", "上线月份两说", "首日热度破亿", "5天观看量破10亿"),
        ("第3部", "2026.11.14上线", "预约800万 · 8700万", "破8700万：首日或次日两说"),
    ]
    for cx, (name, small, big, small2) in zip(centers_b, cols_b):
        c.ellipse((cx - 10, axis_b - 10, cx + 10, axis_b + 10), fill=SOFT)
        c.text(cx, 716, name, 21, INK, "bold", "center", region=(cx - 150, 700, cx + 150, 750))
        c.text(cx, 790, small, 16, MUTED, "body", "center", region=(cx - 150, 780, cx + 150, 810))
        c.text(cx, 812, big, 21, INK, "bold", "center", region=(cx - 150, 804, cx + 150, 842))
        c.text(cx, 844, small2, 15, MUTED, "body", "center", region=(cx - 150, 836, cx + 150, 864))

    c.rrect((56, 890, 1024, 1004), 14, CARD_BG, LINE, 2)
    c.text(80, 906, "两处两说，按报道原文并列", 20, ORANGE, "bold")
    c.text(80, 938, "第二部上线：搜狐号「5月底」／澎湃号「距上一部5个月」（按11月14日倒推约6月中旬）", 18, INK)
    c.text(80, 968, "第三部破8700万：腾讯新闻「次日」／澎湃号「开播首日」；报道未给更细日期", 18, INK)

    c.rrect((56, 1034, 1024, 1242), 14, CARD_BG, LINE, 2)
    c.text(80, 1050, "读图提示", 20, ORANGE, "bold")
    c.text(80, 1082, "太奶奶：新腕儿 11-02、搜狐号 11-14、红星新闻 02-20", 17, MUTED)
    c.text(80, 1110, "少夫人：腾讯新闻 11-15、搜狐号 11-14、澎湃号 11-19", 17, MUTED)
    c.text(80, 1146, "热度值、播放量、预约量是三类指标，报道未给换算公式", 18, INK)
    c.text(80, 1178, "「首日」「次日」「24小时」按各报道原文记录，不合并", 18, INK)
    c.text(80, 1210, "所有数字未回查红果或抖音集团原始公告；本号不做换算或估算", 18, INK)

    c.line([(56, 1298), (1024, 1298)], ORANGE, 3)
    c.text(
        56,
        1314,
        "来源：新腕儿 2026-11-02；腾讯新闻 2026-11-15；搜狐号 2026-11-14；澎湃号·湃客 2026-11-19；红星新闻 2026-02-20。",
        15,
        MUTED,
    )
    c.text(
        56,
        1342,
        "热度值、播放量、预约量为三类不同指标，报道未给换算；第二部上线月份与第三部8700万首日/次日两说并存。",
        15,
        MUTED,
    )
    return c.save(FIG1)


def figure_two():
    c = Canvas(1080, 1400, FIG_BG)
    header(c, "破亿名单 · 真人席位")
    c.text(56, 138, "2026 年破亿真人短剧：两部，还是四部？", 38, INK, "bold")
    c.text(56, 192, "界面新闻说「仅两部」；腾讯新闻、搜狐号、红星新闻原话合起来能数出四部", 19, MUTED)

    c.rrect((56, 244, 524, 372), 14, CARD_BG, LINE, 2)
    c.text(80, 262, "界面新闻·娱乐独角兽 12-24", 17, MUTED)
    c.text(80, 298, "2 部", 50, ORANGE, "bold")
    c.text(222, 300, "《太奶奶4》", 20, INK)
    c.text(222, 332, "《太奶奶5》", 20, INK)

    c.rrect((540, 244, 1024, 372), 14, CARD_BG, LINE, 2)
    c.text(564, 262, "另几家报道原话可数出", 17, MUTED)
    c.text(564, 298, "4 部", 50, DEEP, "bold")
    c.text(704, 300, "少夫人1 · 少夫人2", 19, INK)
    c.text(704, 332, "太奶奶4 · 太奶奶5", 19, INK)

    c.text(56, 388, "界面未交代「两部」的统计截至时间与榜单口径，也未提《少夫人来自东北》系列；本号未回查平台。", 18, MUTED)

    rows = [
        ("《少夫人来自东北》首部", "2026年2月上线，播出次日热度破亿", "霸榜13天；红果播放量29天突破30亿", ("腾讯新闻", "11-15")),
        ("《少夫人来自东北2》", "开播首日国内热度值破亿，5天观看量破10亿", "上线月份两说：搜狐号「5月底」／澎湃号约6月中", ("腾讯新闻 11-15", "搜狐号 11-14")),
        ("《太奶奶4》", "2026-02-18（大年初二）上线，次日热度1.7亿", "上线24小时收藏超200万，11小时收藏破百万", ("红星新闻 02-20", "新腕儿 11-02")),
        ("《太奶奶5》", "2026-10-31 00:06 上线，首日热度12068万", "≈1.2068亿；16小时收藏破百万，连续三天霸榜", ("新腕儿 11-02", "搜狐号 11-14")),
    ]
    for i, (name, line1, line2, src) in enumerate(rows):
        y = 424 + i * 88
        c.rrect((56, y, 1024, y + 78), 12, CARD_BG, LINE, 2)
        c.text(80, y + 26, name, 21, INK, "bold")
        c.text(376, y + 14, line1, 17, INK, "body")
        c.text(376, y + 44, line2, 16, MUTED, "body")
        c.text(820, y + 16, src[0], 15, MUTED, "body")
        c.text(820, y + 44, src[1], 15, MUTED, "body")

    c.text(56, 782, "四部都是系列剧的新一季；上述报道未列出新原创单季作品，不代表平台全年只有这些作品。", 17, MUTED)

    # ---- 红果榜单真人席位 ----
    c.rect((56, 830, 66, 866), ORANGE)
    c.text(82, 828, "红果榜单里的真人席位：三个时间点", 30, INK, "bold")
    bars = [
        (882, "10月24日 · 综合热播榜 TOP100｜澎湃号", "真人 14 席 · 其余 86 席", 0.14),
        (994, "11月16日 · 综合热播榜 TOP30｜澎湃号", "真人 3 席 · 其余 27 席", 0.10),
        (1106, "10月31日 · 红果热播总榜 TOP10｜搜狐号", "真人 2 席 · 其余 8 席", 0.20),
    ]
    for y, label, value, frac in bars:
        c.text(56, y, label, 19, INK, "bold")
        c.text(1010, y, value, 19, ORANGE, "bold", "right")
        top = y + 28
        c.rrect((300, top, 1010, top + 38), 8, "#C4D3C8")
        c.rrect((300, top, 300 + round(710 * frac), top + 38), 8, ORANGE)

    c.text(56, 1206, "9-10月，云合数据短剧月榜 TOP5 全部为 AI剧或漫剧（搜狐号）", 18, MUTED)

    c.line([(56, 1300), (1024, 1300)], ORANGE, 3)
    c.text(56, 1314, "来源：澎湃号·湃客（何润萱）11-19；腾讯新闻「短剧内行人」11-15；搜狐号「娱乐萨米米」11-14；", 15, MUTED)
    c.text(56, 1338, "新腕儿（网易号）11-02；红星新闻 02-20；界面新闻·娱乐独角兽 12-24。", 15, MUTED)
    c.text(56, 1362, "榜单席位与「公开统计」为报道转述，未回查红果或云合原始数据；「两部」原文未交代统计口径。", 15, MUTED)
    return c.save(FIG2)


def cover():
    c = Canvas(900, 383, DEEP)
    c.rect((32, 58, 36, 326), AMBER)
    for i in range(14):
        y = 58 + i * 20
        c.line([(36, y), (48, y)], AMBER, 2)
    c.text(64, 66, "10.31", 66, AMBER, "bold", region=(58, 0, 270, 383))
    c.text(66, 148, "00:06 上线", 24, CARD_BG, "bold", region=(58, 0, 270, 383))
    c.text(66, 190, "红果短剧", 20, PALE, "body", region=(58, 0, 270, 383))
    c.text(66, 300, "2026 · 第5季", 16, PALE, "body", region=(58, 0, 270, 383))

    c.rrect((282, 25, 617, 358), 14, CARD_BG)
    c.text(450, 44, "一人短剧厂牌", 17, MUTED, "body", "center", region=SAFE)
    c.rect((372, 78, 528, 80), AMBER)
    c.text(450, 94, "《太奶奶5》", 42, INK, "bold", "center", region=SAFE)
    c.text(450, 156, "首日 1.2 亿", 42, ORANGE, "bold", "center", region=SAFE)
    c.text(450, 218, "破亿真人剧不止两部", 21, INK, "body", "center", region=SAFE)
    c.rrect((350, 262, 550, 302), 20, DEEP)
    c.text(450, 270, "2部，还是4部？", 18, CARD_BG, "bold", "center", region=SAFE)
    c.text(450, 318, "2026.12.25", 18, MUTED, "body", "center", region=SAFE)

    c.text(664, 38, "太奶奶 5 季", 18, AMBER, "bold")
    nodes = [84, 134, 184, 234, 284]
    c.line([(676, nodes[0]), (676, nodes[-1])], "#2D554B", 3)
    for i, y in enumerate(nodes):
        if i == 4:
            c.ellipse((664, y - 12, 688, y + 12), fill=ORANGE)
            c.ellipse((660, y - 16, 692, y + 16), fill=None, outline=AMBER, width=3)
            c.text(704, y - 11, "第5季 · 10.31", 17, CARD_BG, "bold", region=(698, 0, 884, 360))
        else:
            c.ellipse((668, y - 8, 684, y + 8), fill="#5E8378")
            c.text(704, y - 11, f"第{i + 1}季", 18, "#BFD4CA", "body", region=(698, 0, 884, 360))
    c.text(648, 318, "首日 12068 万", 16, AMBER, "bold", region=(636, 300, 884, 360))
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
    assert urls == SOURCES and all(url in card for url in SOURCES)
    assert len(anchors) == 2 and md.count("内容由AI生成") == 1
    assert "10月31日" in plain[:200] and "12068万" in plain[:200] and "仅有两部真人短剧在红果热度破亿" in plain[:400]
    facts = (
        "12068万", "2.0164亿", "20164万", "1.7亿", "8700万", "380万", "1560万", "200亿", "50亿", "30亿",
        "800万", "14席", "86席", "15亿元", "20%", "60", "40", "6%", "15%", "59.8%", "4.1倍", "FlickReels",
        "200万", "59.8",
    )
    for fact in facts:
        assert fact in md, fact
    assert md.count("## ") == 6 and md.count("**") // 2 == 3
    bad = r"值得注意的是|值得一提的是|事实上|实际上|毫无疑问|众所周知|不难看出|由此可见|综上所述|总而言之|总的来说|换言之|换句话说|在这个.{0,8}时代|随着.{0,12}的发展|让我们|赋能|抓手|闭环|颗粒度|底层逻辑|组合拳|颠覆|引爆|风口|首先|其次|最后|一方面|另一方面"
    assert not re.search(bad, md)
    assert not re.search(r"VOLC_SECRET|ARK_API_KEY|access_token|token=|ticket=|uuid=|__biz=", md + card)

    body = convert(md)
    assets = [
        (FIG1, "《太奶奶》1-5季与《少夫人来自东北》1-3部两条续作时间线，数值取自新腕儿（2026-11-02）、腾讯新闻（2026-11-15）、搜狐号（2026-11-14）、澎湃号（2026-11-19）、红星新闻（2026-02-20）；热度值、播放量、预约量口径不同，第二部上线月份与第三部8700万首日/次日两说并存。"),
        (FIG2, "上部为2026年破亿真人短剧两份名单：界面新闻（2026-12-24）称仅《太奶奶4》《太奶奶5》两部，腾讯新闻、搜狐号、红星新闻原话可数出四部；下部为红果榜单真人席位三个时间点（澎湃号、搜狐号）与云合数据月榜转述，均未回查原始榜单。"),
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
        body = body.replace(
            token,
            '<figure><img alt="' + escape(caption, quote=True) + '" width="1080" height="1400" src="' + uri + '"></figure>',
        )
        images.append(dict(order=i + 1, anchor=anchor, file=path.name, size=[1080, 1400], credit=caption, sha256=digest(path)))
    assert "【图" not in body and "**" not in body and body.count("<figure>") == 2
    body = body.replace("<h2>来源与口径</h2>", "<footer><h2>来源与口径</h2>") + "</footer>"

    style = (
        "*{box-sizing:border-box}"
        "body{margin:0;background:#EEF3EC;color:#22302C;font:17px/1.9 -apple-system,BlinkMacSystemFont,'PingFang SC','Hiragino Sans GB',sans-serif}"
        "main{max-width:760px;margin:0 auto;padding:0 22px 48px;background:#FBF9F2;border-top:7px solid #163B35}"
        "header{padding:26px 0 10px}"
        "header small{color:#6B7671;font-size:13px;letter-spacing:.04em}"
        "h1{font-size:28px;line-height:1.35;margin:10px 0 14px;color:#163B35}"
        "details{margin:0 0 18px;color:#6B7671;font-size:14px}"
        "details summary{cursor:pointer;color:#DE6B3C}"
        "article p{margin:0 0 18px;text-align:justify}"
        "article figure{margin:22px 0}"
        "article figure img{display:block;width:100%;height:auto;border-radius:8px}"
        "article h2{font-size:20px;line-height:1.5;margin:34px 0 16px;padding-left:12px;border-left:5px solid #DE6B3C;color:#163B35}"
        "article strong{color:#A8431C;background:#FBE3D6;padding:1px 3px}"
        "footer{margin-top:34px;padding-top:18px;border-top:1px solid #D3E0D8;font-size:14px;color:#4C5B56}"
        "footer h2{margin-top:0}"
        "footer a{color:#DE6B3C;word-break:break-all}"
        "@media(max-width:480px){body{font-size:16px}main{padding:0 14px 36px}h1{font-size:23px}}"
    )
    html = (
        '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        "<title>" + escape(title) + "</title><style>" + style + "</style></head><body><main>"
        "<header><small>一人短剧厂牌 / 2026.12.25</small><h1>" + escape(title) + "</h1>"
        "<details><summary>本地预览 · 查看摘要<p>" + escape(DESC) + "</p></details></header>"
        "<article>" + body + "</article></main></body></html>"
    )
    PREVIEW.write_text(html)
    assert PREVIEW.read_text() == html

    han = len(re.findall(r"[\u4e00-\u9fff]", plain))
    ad_count = int(han >= 1500)
    stats = dict(
        han_characters=han,
        count_method="不计主标题、图锚点和来源节，含正文小标题",
        h2_including_sources=md.count("## "),
        bold=md.count("**") // 2,
        title_characters=len(title),
        description_characters=len(DESC),
        boundary_chars=len(boundary),
        image_count=2,
    )
    source_notes = (
        "主材料：界面新闻·娱乐独角兽2026-12-24 09:19《2026短剧巨变之年：AI超创上桌，真人演员转型》（文｜娱乐独角兽 Mia），"
        "提出「2026年仅有两部真人短剧在红果热度破亿」；新浪财经创事记同日10:16同署名转载为同稿，不重复计源、未列入来源链接行。"
        "独立来源：新腕儿（网易号）2026-11-02 17:58、腾讯新闻「短剧内行人」2026-11-15 20:52、搜狐号「娱乐萨米米」2026-11-14 07:00、"
        "澎湃号·湃客（何润萱）2026-11-19 16:55、红星新闻2026-02-20 16:57（新浪新闻转载）。"
        "冲突与口径：界面「两部」与腾讯新闻/搜狐号/红星新闻可数出的四部冲突，两说并列并指出界面未交代统计截至时间与榜单口径；"
        "少夫人2上线月份（5月底 vs 约6月中旬）、少夫人3破8700万（开播首日 vs 次日）、听花岛超级IP计划启动月份（9月 vs 10月）均两说并存；"
        "界面「据了解」的1:9比例、回本率1%、头部演员降薪50%以上为单一未具名说法，未引用为事实；转引潮新闻剧组开工数未回查，未写入正文；"
        "热度值/播放量/预约量口径不同不给换算；澎湃号转述的AI分账系数与真人保底/续作激励未回查原始公告。"
    )
    record = dict(
        number=228,
        title=title,
        description=DESC,
        prepared_date="2026-12-25",
        status=STATUS,
        article_path="公众号/文章/" + ARTICLE.name,
        article_sha256=digest(ARTICLE),
        preview_path="公众号/素材/" + PREVIEW.name,
        body_stats=stats,
        images=images,
        cover=dict(
            file=COVER.name,
            size=[900, 383],
            square_crop=list(CROP),
            style="时间轴/年历",
            sha256=digest(COVER),
            note="深松绿底、左侧年历条与右侧五节点时间轴、中央浅色卡文字区；1:1裁切保留品牌、主副题与日期。",
        ),
        sources=urls,
        increment_card="公众号/素材/" + CARD.name,
        source_notes=source_notes,
        planned_settings=dict(
            creation_source="含AI生成内容",
            original=False,
            mid_article_ad_count=ad_count,
            mid_article_ad_position="第二节（太奶奶五季与少夫人三部）最后一段之后" if ad_count else None,
            group_notification=False,
            scheduled=False,
        ),
        local_validation=dict(
            image_sizes_checked=True,
            image_bytes_checked=True,
            text_bounds_checked=True,
            preview_image_bytes_checked=True,
            ai_phrase_scan_matches=0,
            sensitive_word_scan_matches=None,
            sensitive_word_scan_note="未调用外部敏感词接口，未执行平台审核。",
            credential_scan_matches=0,
            credential_scan_scope="正文、增量卡、编辑信息、预览HTML文本及属性；内嵌PNG与原图逐字节核验，不将图片二进制当作凭据文本。",
            browser_checked=False,
            browser_viewports=None,
            horizontal_overflow=None,
            summary_toggle_checked=False,
            visual_checked=False,
        ),
        draft_id=None,
        scheduled_at=None,
        published_at=None,
        url=None,
    )
    INFO.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n")
    assert json.loads(INFO.read_text()) == record
    print(json.dumps(stats, ensure_ascii=False))
    print("本地图片、哈希、预览嵌图及正文断言通过；浏览器与目检待完成。")


if __name__ == "__main__":
    if INFO.exists():
        previous = json.loads(INFO.read_text())
        if previous.get("status") != STATUS or any(
            previous.get(k) for k in ("draft_id", "scheduled_at", "published_at", "url")
        ):
            raise SystemExit("已进入后续编辑阶段，停止重建。")
    one, two, art = figure_one(), figure_two(), cover()
    proof = Image.new("RGB", (1360, 1190), "#DDE7DE")
    proof.paste(art, (24, 25))
    proof.paste(art.crop(CROP), (950, 25))
    proof.paste(one.resize((540, 700), Image.Resampling.LANCZOS), (60, 450))
    proof.paste(two.resize((540, 700), Image.Resampling.LANCZOS), (760, 450))
    proof.save(PROOF, optimize=True)
    build_preview()
