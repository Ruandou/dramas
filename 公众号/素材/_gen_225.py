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
ARTICLE = BASE.parent / "文章/225_发布版.md"
CARD = BASE / "225_增量卡.md"
INFO = BASE / "225_编辑信息.json"
PREVIEW = BASE / "225_图文预览.html"
FIG1 = BASE / "225_图1_海外业务记录_1080.png"
FIG2 = BASE / "225_图2_系列项目延展_1080.png"
COVER = BASE / "封面_225_胶片航线_900x383.png"
PROOF = BASE.parent.parent / "samples/225_封面与配图验收.png"
S = 2
INK, BLUE, ORANGE = "#17243E", "#2458E6", "#F57943"
PAPER, PALE, MUTED = "#FAF7EF", "#E9EEFC", "#596478"
STATUS = "本地备稿（未上传、未定时、未发表）"
DESC = "群众新闻12月23日报道陕西短剧企业：一家AI剧企自述80%产能转向海外、收入200余万元，丰行制作近200部海外剧，芒果影视则投入系列项目。产能、收入和版权积累，分别进展到哪一步？"
SOURCE = "http://news.cnwest.com/sxxw/a/2026/12/23/23497491.html"
CROP = (259, 0, 642, 383)


@lru_cache(None)
def font(size, style="bold"):
    name, index = {
        "bold": ("Hiragino Sans GB.ttc", 2),
        "body": ("Hiragino Sans GB.ttc", 0),
        "serif": ("Supplemental/Songti.ttc", 0),
    }[style]
    return ImageFont.truetype("/System/Library/Fonts/" + name, round(size * S), index=index)


def coords(values):
    return tuple(round(v * S) for v in values)


class Canvas:
    def __init__(self, w, h, color=PAPER):
        self.w, self.h = w, h
        self.image = Image.new("RGB", (w * S, h * S), color)
        self.d = ImageDraw.Draw(self.image)
        self.text_boxes = []

    def rect(self, box, color):
        self.d.rectangle(coords(box), fill=color)

    def polygon(self, points, color):
        self.d.polygon([coords(point) for point in points], fill=color)

    def line(self, points, color=INK, width=2):
        self.d.line([coords(p) for p in points], fill=color, width=round(width * S), joint="curve")

    def ellipse(self, box, fill=None, outline=None, width=2):
        self.d.ellipse(coords(box), fill=fill, outline=outline, width=round(width * S))

    def text(self, x, y, text, size, color=INK, style="bold", align="left", region=None):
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

    def curve(self, a, b, c, d, color=BLUE, width=3):
        points = []
        for i in range(101):
            t = i / 100
            points.append(tuple((1 - t) ** 3 * a[j] + 3 * (1 - t) ** 2 * t * b[j] + 3 * (1 - t) * t ** 2 * c[j] + t ** 3 * d[j] for j in (0, 1)))
        self.line(points, color, width)

    def save(self, path):
        result = self.image.resize((self.w, self.h), Image.Resampling.LANCZOS)
        result.save(path, optimize=True)
        with Image.open(path) as saved:
            assert saved.size == (self.w, self.h) and saved.tobytes() == result.tobytes()
        return result


def globe(c, x, y, r, color=BLUE):
    c.ellipse((x - r, y - r, x + r, y + r), outline=color, width=3)
    c.ellipse((x - r * .5, y - r, x + r * .5, y + r), outline=color, width=2)
    c.ellipse((x - r, y - r * .35, x + r, y + r * .35), outline=color, width=2)
    c.line(((x - r, y), (x + r, y)), color, 2)


def reel(c, x, y, r, color=BLUE):
    c.ellipse((x - r, y - r, x + r, y + r), fill=color)
    for i in range(5):
        angle = i * math.tau / 5 - math.pi / 2
        dx, dy = x + math.cos(angle) * r * .56, y + math.sin(angle) * r * .56
        rr = r * .2
        c.ellipse((dx - rr, dy - rr, dx + rr, dy + rr), fill=PAPER)
    c.ellipse((x - r * .1, y - r * .1, x + r * .1, y + r * .1), fill=ORANGE)


def clap(c, x, y, color=BLUE):
    c.rect((x - 45, y - 24, x + 45, y + 38), color)
    c.polygon(((x - 46, y - 45), (x + 42, y - 62), (x + 47, y - 42), (x - 41, y - 26)), color)
    for i in range(4):
        xx = x - 34 + i * 21
        c.polygon(((xx, y - 47 - i * 4), (xx + 11, y - 49 - i * 4), (xx + 4, y - 30 - i * 4), (xx - 7, y - 28 - i * 4)), PAPER)
    c.line(((x - 23, y + 3), (x + 24, y + 3)), PAPER, 3)
    c.line(((x - 23, y + 19), (x + 10, y + 19)), PAPER, 3)


def header(c, tag):
    c.rect((0, 0, c.w, 106), BLUE)
    c.text(56, 36, "一人短剧厂牌 / 企业现场", 28, PAPER)
    c.text(c.w - 56, 40, tag, 23, PAPER, align="right")


def figure_one():
    c = Canvas(1080, 1400)
    header(c, "陕西 · 海外业务")
    c.text(56, 151, "一家AI剧企的海外记录", 58)
    c.text(56, 244, "陕西爆款剧影视科技有限公司 · 受访企业口径", 27, MUTED, "body")
    cx, cy, radius = 290, 485, 163
    box = coords((cx - radius, cy - radius, cx + radius, cy + radius))
    c.d.arc(box, start=-90, end=270, fill=PALE, width=58 * S)
    c.d.arc(box, start=-90, end=-90 + .8 * 360, fill=ORANGE, width=58 * S)
    metric = c.text(cx, 445, "80%", 80, BLUE, align="center")
    label = c.text(cx, 546, "产能去向", 24, MUTED, "body", "center")
    inner_radius = radius - 58
    for text_box in (metric, label):
        for x in (text_box[0], text_box[2]):
            for y in (text_box[1], text_box[3]):
                assert math.hypot(x - cx, y - cy) < inner_radius
    c.text(525, 355, "2026年4月起", 33, BLUE)
    c.text(525, 414, "主要生产资源", 46)
    c.text(525, 482, "转向国外", 46)
    c.text(525, 568, "不是海外收入占比", 27, MUTED, "body")
    c.line(((56, 696), (1024, 696)), INK, 2)
    rows = [
        (755, "10", "个国家", "作品进入的市场范围"),
        (922, "超3亿", "次累计播放", "传播规模，不是收入"),
        (1089, "200余万", "元收入", "未披露成本与利润"),
    ]
    for i, (top, amount, unit, note) in enumerate(rows):
        if i == 0:
            globe(c, 127, top + 53, 48)
        elif i == 1:
            reel(c, 127, top + 53, 47)
        else:
            c.polygon(((84, top + 4), (163, top + 4), (163, top + 98), (153, top + 91), (143, top + 98), (133, top + 91), (123, top + 98), (113, top + 91), (103, top + 98), (93, top + 91), (84, top + 98)), ORANGE)
            c.line(((101, top + 30), (145, top + 30)), PAPER, 4)
            c.line(((101, top + 50), (138, top + 50)), PAPER, 4)
            c.line(((101, top + 70), (129, top + 70)), PAPER, 4)
        c.text(225, top, amount, 73, BLUE)
        c.text(225, top + 91, unit, 28)
        c.text(1017, top + 50, note, 25, MUTED, "body", "right")
        if i < 2:
            c.line(((225, top + 138), (1024, top + 138)), "#D6DCEA", 1)
    c.line(((56, 1260), (1024, 1260)), BLUE, 2)
    c.text(56, 1287, "来源：群众新闻12月23日专题，西部网转载；采访为12月9日。", 25, MUTED, "body")
    c.text(56, 1331, "企业自述，未核平台及财务记录；播放与收入不推算收益率。", 25, MUTED, "body")
    return c.save(FIG1)


def figure_two():
    c = Canvas(1080, 1400)
    header(c, "陕西 · 系列开发")
    c.text(56, 151, "一部短剧之后", 62)
    c.text(56, 236, "项目怎样接着做", 62)
    c.text(56, 331, "芒果影视受访者描述的项目路径", 27, MUTED, "body")
    c.rect((56, 391, 1024, 537), INK)
    for x in range(68, 1010, 49):
        c.rect((x, 399, x + 20, 411), PAPER)
        c.rect((x, 517, x + 20, 529), PAPER)
    c.text(92, 437, "《九州万境·大梦千年》", 38, PAPER)
    c.text(954, 430, "8部", 56, ORANGE, align="right")
    c.text(56, 565, "2024年开始重点开发 · 系列已拍8部", 26, MUTED, "body")
    c.curve((460, 734), (375, 701), (195, 731), (195, 844), width=4)
    c.curve((620, 734), (705, 701), (885, 731), (885, 844), width=4)
    c.curve((491, 768), (429, 872), (294, 886), (294, 1031), width=4)
    c.curve((589, 768), (651, 872), (786, 886), (786, 1031), width=4)
    c.ellipse((431, 624, 649, 842), fill=ORANGE)
    c.text(540, 691, "鲁班", 52, PAPER, align="center")
    c.text(540, 762, "系列", 27, PAPER, align="center")
    clap(c, 195, 868)
    reel(c, 885, 871, 52)
    c.text(195, 938, "短剧", 34, align="center")
    c.text(885, 938, "电影", 34, align="center")
    c.ellipse((275, 1027, 313, 1094), fill=BLUE)
    c.d.arc(coords((264, 1062, 324, 1114)), start=0, end=180, fill=BLUE, width=4 * S)
    c.line(((294, 1114), (294, 1142)), BLUE, 4)
    c.line(((273, 1142), (315, 1142)), BLUE, 4)
    c.rect((737, 1062, 835, 1143), BLUE)
    c.polygon(((727, 1062), (749, 1029), (823, 1029), (845, 1062)), ORANGE)
    c.rect((756, 1080, 816, 1143), PAPER)
    c.text(294, 1171, "微综艺", 34, align="center")
    c.text(786, 1171, "线下尝试", 34, align="center")
    c.line(((56, 1260), (1024, 1260)), BLUE, 2)
    c.text(56, 1287, "来源：群众新闻12月23日专题，芒果影视采访为12月4日。", 25, MUTED, "body")
    c.text(56, 1331, "示意项目延展，不表示各项已获收入；续作与衍生权以合同为准。", 25, MUTED, "body")
    return c.save(FIG2)


def cover():
    c = Canvas(900, 383, BLUE)
    globe(c, 785, 185, 112, PAPER)
    reel(c, 107, 171, 93, INK)
    c.curve((25, 350), (138, 389), (226, 245), (378, 324), ORANGE, 37)
    c.curve((587, 61), (710, -30), (785, 84), (879, 26), ORANGE, 37)
    for x, y in ((44, 350), (95, 348), (144, 327), (193, 309), (656, 33), (710, 32), (761, 50), (816, 47)):
        c.ellipse((x - 5, y - 5, x + 5, y + 5), fill=PAPER)
    c.polygon(((270, 24), (614, 24), (630, 41), (630, 359), (286, 359), (270, 343)), PAPER)
    c.rect((270, 65, 278, 317), ORANGE)
    safe = (282, 25, 617, 358)
    c.text(450, 48, "一人短剧厂牌", 18, BLUE, align="center", region=safe)
    c.text(450, 92, "一家陕西AI剧企", 30, INK, align="center", region=safe)
    c.text(450, 146, "80%产能", 53, INK, align="center", region=safe)
    c.text(450, 218, "转向海外", 53, BLUE, align="center", region=safe)
    c.text(450, 295, "出片 · 收入 · 留项目", 21, MUTED, align="center", region=safe)
    c.text(450, 332, "2026.12.24", 14, MUTED, "body", "center", safe)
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
    assert urls == [SOURCE] and SOURCE in card
    assert len(anchors) == 2 and md.count("内容由AI生成") == 1
    assert "群众新闻12月23日" in plain[:150] and "12月9日" in plain[:150]
    assert "10个国家" in md and "200余万元" in md and "近200部" in md
    assert md.count("## ") == 5 and md.count("**") // 2 == 2
    bad = r"值得注意的是|值得一提的是|事实上|实际上|毫无疑问|众所周知|不难看出|由此可见|综上所述|总而言之|总的来说|换言之|换句话说|在这个.{0,8}时代|随着.{0,12}的发展|让我们|赋能|抓手|闭环|颗粒度|底层逻辑|组合拳|颠覆|引爆|风口|首先|其次|最后|一方面|另一方面"
    assert not re.search(bad, md)
    assert not re.search(r"VOLC_SECRET|ARK_API_KEY|access_token|token=|ticket=|uuid=|__biz=", md + card)
    body = convert(md)
    assets = [
        (FIG1, "爆款剧影视海外业务记录：80%产能、10个国家、超3亿次累计播放、200余万元收入；企业自述，非行业平均或利润。"),
        (FIG2, "芒果影视系列项目延展示意：《九州万境·大梦千年》已拍8部，鲁班系列尝试短剧、电影、微综艺与线下；未披露各项收入。"),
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
*{box-sizing:border-box}body{margin:0;background:#e9eefc;color:#17243e;font:17px/1.9 -apple-system,BlinkMacSystemFont,'PingFang SC','Microsoft YaHei',sans-serif}
main{max-width:680px;margin:auto;background:#fffdf8;padding:30px clamp(18px,5vw,42px) 55px;border-top:7px solid #2458e6}
header{padding-bottom:18px;margin-bottom:25px;border-bottom:1px solid #d6dcea}small{color:#2458e6;font-size:13px;font-weight:700;letter-spacing:.04em}
h1{font-size:clamp(25px,7vw,34px);line-height:1.45;margin:18px 0 14px;text-wrap:balance}h2{font-size:23px;line-height:1.55;margin:43px 0 18px;border-left:5px solid #f57943;padding-left:12px}
p{margin:19px 0;overflow-wrap:anywhere}strong{color:#2458e6}figure{margin:29px 0}img{display:block;width:100%;height:auto}
summary{cursor:pointer;color:#596478;font-size:14px}details p,footer p{font-size:14px;color:#596478}footer{margin-top:38px;padding-top:7px;border-top:1px solid #d6dcea}footer h2{font-size:18px;border:0;padding:0}
a{color:#2458e6;text-decoration:underline;text-underline-offset:3px}@media print{body,main{background:white}details{display:none}figure{break-inside:avoid}img{max-width:400px;margin:auto}h2{break-after:avoid}}
"""
    html = '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>' + escape(title) + '</title><style>' + style + '</style></head><body><main><header><small>一人短剧厂牌 / 2026.12.24</small><h1>' + escape(title) + '</h1><details><summary>本地预览 · 查看摘要</summary><p>' + escape(DESC) + '</p></details></header><article>' + body + '</article></main></body></html>'
    PREVIEW.write_text(html)
    assert PREVIEW.read_text() == html
    han = len(re.findall(r"[\u4e00-\u9fff]", plain))
    ad_count = int(han >= 1500)
    stats = dict(han_characters=han, count_method="不计主标题、图锚点和来源节，含正文小标题", h2_including_sources=5, bold=2, title_characters=len(title), description_characters=len(DESC), boundary_chars=len(boundary), image_count=2)
    record = dict(number=225, title=title, description=DESC, prepared_date="2026-12-24", status=STATUS,
                  article_path="公众号/文章/" + ARTICLE.name, article_sha256=digest(ARTICLE), preview_path="公众号/素材/" + PREVIEW.name,
                  body_stats=stats, images=images,
                  cover=dict(file=COVER.name, size=[900, 383], square_crop=list(CROP), style="胶片航线", sha256=digest(COVER), note="电蓝胶片与地球线稿，橙色航线；中央暖白文字岛，1:1裁切保留全部主副题。非地理路线示意，不代表实际发行渠道。"),
                  sources=urls, increment_card="公众号/素材/" + CARD.name,
                  source_notes="一个群众新闻原创专题，西部网转载；原发2026-12-23 08:41:26；芒果影视采访12-04，爆款剧影视采访12-09。产能/播放/收入是企业自述，未核平台财务，不视为利润；后续自主发行/本土化为计划；未采用未核奖项、入选率、省级排名与模型发布月份。",
                  planned_settings=dict(creation_source="含AI生成内容", original=False, mid_article_ad_count=ad_count, mid_article_ad_position="第二节（丰行产量）最后一段之后" if ad_count else None, group_notification=False, scheduled=False),
                  local_validation=dict(image_sizes_checked=True, image_bytes_checked=True, text_bounds_checked=True, preview_image_bytes_checked=True, ai_phrase_scan_matches=0, sensitive_word_scan_matches=None, browser_checked=False, visual_checked=False),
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
    proof = Image.new("RGB", (1360, 1190), "#DFE5F2")
    proof.paste(art, (24, 25))
    proof.paste(art.crop(CROP), (950, 25))
    proof.paste(one.resize((540, 700), Image.Resampling.LANCZOS), (60, 450))
    proof.paste(two.resize((540, 700), Image.Resampling.LANCZOS), (760, 450))
    proof.save(PROOF, optimize=True)
    build_preview()
