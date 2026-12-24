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
ARTICLE = BASE.parent / "文章/226_发布版.md"
CARD = BASE / "226_增量卡.md"
INFO = BASE / "226_编辑信息.json"
PREVIEW = BASE / "226_图文预览.html"
FIG1 = BASE / "226_图1_新榜周榜席位变化_1080.png"
FIG2 = BASE / "226_图2_AI漫剧三条路径_1080.png"
COVER = BASE / "封面_226_数据刻度_900x383.png"
PROOF = BASE.parent.parent / "samples/226_封面与配图验收.png"
S = 2
INK, TEAL, CORAL = "#17212D", "#1E857C", "#E8613C"
PAPER, PALE, MUTED = "#F8F3E8", "#E5E2D8", "#596573"
LIGHT_TEAL, LIGHT_LINE = "#8AC5BC", "#C9D8D2"
STATUS = "本地备稿（未上传、未定时、未发表）"
DESC = "澎湃新闻12月23日报道：AI漫剧《归墟》数亿播放、每集成本上万元，平台补贴一半算力后，实际收入接近普通上班族；新榜周榜TOP20真人席位一度降至1部。供给激增后，算力、剧本、自研IP与平台分发结算成为关键。"
SOURCE = "https://www.thepaper.cn/newsDetail_forward_34726268"
CROP = (259, 0, 642, 383)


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
    def __init__(self, w, h, color=PAPER):
        self.w, self.h = w, h
        self.image = Image.new("RGB", (w * S, h * S), color)
        self.d = ImageDraw.Draw(self.image)
        self.text_boxes = []

    def rect(self, box, color):
        self.d.rectangle(coords(box), fill=color)

    def rrect(self, box, radius, color):
        self.d.rounded_rectangle(coords(box), radius=round(radius * S), fill=color)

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

    def save(self, path):
        result = self.image.resize((self.w, self.h), Image.Resampling.LANCZOS)
        result.save(path, optimize=True)
        with Image.open(path) as saved:
            assert saved.size == (self.w, self.h) and saved.tobytes() == result.tobytes()
        return result


def header(c, tag):
    c.rect((0, 0, c.w, 106), INK)
    c.text(56, 36, "一人短剧厂牌 / 数据刻度", 28, PAPER)
    c.text(c.w - 56, 40, tag, 23, PAPER, align="right")


def globe(c, x, y, r, color=TEAL):
    c.ellipse((x - r, y - r, x + r, y + r), outline=color, width=3)
    c.ellipse((x - r * .5, y - r, x + r * .5, y + r), outline=color, width=2)
    c.ellipse((x - r, y - r * .35, x + r, y + r * .35), outline=color, width=2)
    c.line(((x - r, y), (x + r, y)), color, 2)


def building(c, x, y, color=TEAL):
    c.rect((x - 34, y - 40, x + 34, y + 38), color)
    c.rect((x - 48, y - 22, x + 48, y - 10), color)
    c.rect((x - 12, y + 10, x + 12, y + 38), PAPER)
    for wy in (y - 4, y + 10):
        for wx in (x - 24, x + 14):
            c.rect((wx, wy, wx + 10, wy + 9), PAPER)


def layers(c, x, y, color=PAPER):
    for dy in (0, 17, 34):
        c.polygon(((x - 46, y + 24 - dy), (x, y - 2 - dy), (x + 46, y + 24 - dy), (x, y + 50 - dy)), color)
        c.polygon(((x - 38, y + 24 - dy), (x, y + 2 - dy), (x + 38, y + 24 - dy), (x, y + 46 - dy)), INK)


def figure_one():
    c = Canvas(1080, 1400)
    header(c, "新榜 · 周榜TOP20")
    c.text(56, 148, "真人短剧，在榜上让出多少席", 54)
    c.text(56, 226, "抖音、快手在播短剧热度周榜TOP20 · 真人短剧席位数", 26, MUTED, "body")
    c.rect((56, 291, 72, 307), TEAL)
    c.text(82, 288, "真人短剧席位", 22, MUTED, "body")
    c.rect((268, 291, 284, 307), PALE)
    c.text(294, 288, "其余席位（11月22—28日全部为AI短剧）", 22, MUTED, "body")

    rows = [
        ("7—8月", "10—12席", 10, 2, "深色10席 + 浅色2席，表示该期区间为10—12席"),
        ("9月底", "12席", 12, 0, "真人短剧仍占12席"),
        ("10月25—31日", "1席", 1, 0, "较9月底明显下降"),
        ("11月22—28日", "0席", 0, 0, "TOP20全部为AI短剧"),
        ("12月前两期", "4席", 4, 0, "真人短剧回升至4部，AI短剧仍占多数"),
    ]
    top, step = 360, 130
    cell_w, cell_h, gap = 27, 38, 6
    grid_x = 340
    for i, (period, value, filled, secondary, note) in enumerate(rows):
        y = top + i * step
        if i:
            c.line(((56, y - 20), (1024, y - 20)), LIGHT_LINE, 1)
        c.text(56, y + 2, period, 27)
        c.text(56, y + 42, value, 52, CORAL if filled <= 1 else INK)
        for k in range(20):
            x = grid_x + k * (cell_w + gap)
            color = TEAL if k < filled else (LIGHT_TEAL if k < filled + secondary else PALE)
            c.rrect((x, y + 26, x + cell_w, y + 26 + cell_h), 5, color)
        c.text(grid_x, y + 74, note, 21, MUTED, "body", region=(grid_x, y + 74, 1035, y + 104))

    c.rect((56, 1010, 1024, 1255), PALE)
    c.text(84, 1032, "20个席位怎么读", 30)
    c.text(84, 1084, "· 每行20格对应抖音、快手在播短剧热度周榜TOP20；", 24, INK, "body", region=(84, 1084, 1000, 1114))
    c.text(84, 1124, "· 深色表示真人短剧席位，浅色表示其余席位（以AI短剧为主）；", 24, INK, "body", region=(84, 1124, 1000, 1154))
    c.text(84, 1164, "· 榜单反映在播热度席位，不等于上架数量、播放总量或收入。", 24, INK, "body", region=(84, 1164, 1000, 1194))
    c.line(((56, 1278), (1024, 1278)), CORAL, 2)
    c.text(56, 1296, "来源：新榜数据，据澎湃新闻12月23日15:02报道转引；原榜未回查。", 23, MUTED, "body")
    c.text(56, 1338, "席位指真人短剧在TOP20中占的席位；11月22—28日为全部AI短剧。", 23, MUTED, "body")
    return c.save(FIG1)


def figure_two():
    c = Canvas(1080, 1400)
    header(c, "AI漫剧 · 路径对照")
    c.text(56, 148, "产能不再稀缺之后，谁在留下内容资产", 52)
    c.text(56, 226, "澎湃报道归纳的三类路径，以及川观智库对15家企业的调研", 26, MUTED, "body")

    cards = [
        ("出海承制", "制作收入：相对稳定", "未必留下可自主开发的内容资产", "globe"),
        ("企业及机构定制", "制作收入：相对稳定", "未必留下可自主开发的内容资产", "building"),
        ("精品剧及自研IP", "投入周期更长、资金与人才要求更高", "有机会通过系列开发和后续发行延长作品价值", "layers"),
    ]
    top, height, gap = 310, 190, 22
    for i, (name, line1, line2, icon) in enumerate(cards):
        y = top + i * (height + gap)
        dark = i == 2
        c.rrect((56, y, 1024, y + height), 16, INK if dark else "#FFFDF7")
        c.rect((56, y + 18, 64, y + height - 18), CORAL if dark else TEAL)
        ix, iy = 122, y + 95
        if icon == "globe":
            globe(c, ix, iy, 46, TEAL)
        elif icon == "building":
            building(c, ix, iy + 4, TEAL)
        else:
            layers(c, ix, iy - 12, PAPER if dark else INK)
        tx = 206
        c.text(tx, y + 28, name, 38, PAPER if dark else INK, region=(tx, y + 26, 1000, y + 78))
        c.text(tx, y + 88, line1, 27, PAPER if dark else TEAL, "body", region=(tx, y + 86, 1000, y + 122))
        c.text(tx, y + 134, line2, 25, "#E7E0D4" if dark else MUTED, "body", region=(tx, y + 132, 1010, y + 172))

    box_y = 956
    c.rrect((56, box_y, 1024, 1245), 16, PALE)
    c.text(84, box_y + 24, "川观智库调研：15家企业中7家选择精品剧及自研IP", 28)
    c.text(84, box_y + 80, "7", 86, CORAL)
    c.text(152, box_y + 128, "/ 15 家", 34)
    c.text(300, box_y + 106, "选择精品剧及自研IP方向", 30)
    c.text(84, box_y + 194, "其余8家的方向分布，报道未披露；样本仅15家，不代表全行业。", 24, MUTED, "body")
    dot_y = box_y + 238
    for k in range(15):
        fill = CORAL if k < 7 else "#FFFDF7"
        c.ellipse((84 + k * 54, dot_y, 84 + k * 54 + 34, dot_y + 34), fill=fill, outline=CORAL, width=2)
    c.line(((56, 1278), (1024, 1278)), CORAL, 2)
    c.text(56, 1296, "来源：澎湃新闻12月23日15:02，记者石子怡；川观智库调研及受访者口径。", 23, MUTED, "body")
    c.text(56, 1338, "前两类未必留下自主开发内容资产；自研IP有机会靠系列开发与后续发行延长价值。", 22, MUTED, "body")
    return c.save(FIG2)


def cover():
    c = Canvas(900, 383, INK)
    heights = [258, 214, 296, 186, 240, 322, 205]
    for i, h in enumerate(heights):
        x = 24 + i * 30
        c.rect((x, 356 - h, x + 20, 356), TEAL if i % 2 == 0 else "#2A9E93")
    c.line(((24, 356), (238, 356)), "#425064", 2)
    small = [36, 22, 44, 18, 30]
    for i, h in enumerate(small):
        x = 674 + i * 40
        c.rect((x, 356 - h, x + 24, 356), CORAL)
    c.line(((662, 356), (882, 356)), "#425064", 2)
    c.rrect((270, 24, 630, 359), 12, PAPER)
    c.rect((270, 40, 278, 343), CORAL)
    safe = (282, 25, 617, 358)
    c.text(450, 48, "一人短剧厂牌", 18, TEAL, align="center", region=safe)
    c.text(450, 94, "数亿播放", 50, INK, align="center", region=safe)
    c.text(450, 154, "难回本", 64, CORAL, align="center", region=safe)
    c.line(((398, 241), (502, 241)), TEAL, 2)
    c.text(450, 256, "AI短剧难在算账和分发", 21, MUTED, "body", align="center", region=safe)
    c.text(450, 308, "2026.12.24", 14, MUTED, "body", align="center", region=safe)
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
    assert "澎湃新闻" in plain[:200] and "12月23日" in plain[:120]
    assert "7.7亿" in md and "1210亿" in md and "400亿" in md and "22.19万部" in md
    assert md.count("## ") == 5 and md.count("**") // 2 == 2
    bad = r"值得注意的是|值得一提的是|事实上|实际上|毫无疑问|众所周知|不难看出|由此可见|综上所述|总而言之|总的来说|换言之|换句话说|在这个.{0,8}时代|随着.{0,12}的发展|让我们|赋能|抓手|闭环|颗粒度|底层逻辑|组合拳|颠覆|引爆|风口|首先|其次|最后|一方面|另一方面"
    assert not re.search(bad, md)
    assert not re.search(r"VOLC_SECRET|ARK_API_KEY|access_token|token=|ticket=|uuid=|__biz=", md + card)
    body = convert(md)
    assets = [
        (FIG1, "新榜数据（澎湃新闻转引）：2026年7—8月、9月底、10月25—31日、11月22—28日、12月前两期，抖音与快手在播短剧热度周榜TOP20中的真人短剧席位变化；原榜未回查。"),
        (FIG2, "澎湃报道归纳的AI漫剧三类路径：出海承制、企业及机构定制、精品剧及自研IP；川观智库调研15家企业中7家选择精品剧及自研IP方向。样本仅15家，不代表全行业。"),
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
*{box-sizing:border-box}body{margin:0;background:#e7e3d8;color:#17212d;font:17px/1.9 -apple-system,BlinkMacSystemFont,'PingFang SC','Microsoft YaHei',sans-serif}
main{max-width:680px;margin:auto;background:#fffdf7;padding:30px clamp(18px,5vw,42px) 55px;border-top:7px solid #17212d}
header{padding-bottom:18px;margin-bottom:25px;border-bottom:1px solid #c9d8d2}small{color:#1e857c;font-size:13px;font-weight:700;letter-spacing:.04em}
h1{font-size:clamp(25px,7vw,34px);line-height:1.45;margin:18px 0 14px;text-wrap:balance}h2{font-size:23px;line-height:1.55;margin:43px 0 18px;border-left:5px solid #e8613c;padding-left:12px}
p{margin:19px 0;overflow-wrap:anywhere}strong{color:#1e857c}figure{margin:29px 0}img{display:block;width:100%;height:auto}
summary{cursor:pointer;color:#596573;font-size:14px}details p,footer p{font-size:14px;color:#596573}footer{margin-top:38px;padding-top:7px;border-top:1px solid #c9d8d2}footer h2{font-size:18px;border:0;padding:0}
a{color:#1e857c;text-decoration:underline;text-underline-offset:3px}@media print{body,main{background:white}details{display:none}figure{break-inside:avoid}img{max-width:400px;margin:auto}h2{break-after:avoid}}
"""
    html = '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>' + escape(title) + '</title><style>' + style + '</style></head><body><main><header><small>一人短剧厂牌 / 2026.12.24</small><h1>' + escape(title) + '</h1><details><summary>本地预览 · 查看摘要</summary><p>' + escape(DESC) + '</p></details></header><article>' + body + '</article></main></body></html>'
    PREVIEW.write_text(html)
    assert PREVIEW.read_text() == html
    han = len(re.findall(r"[\u4e00-\u9fff]", plain))
    ad_count = int(han >= 1500)
    stats = dict(han_characters=han, count_method="不计主标题、图锚点和来源节，含正文小标题", h2_including_sources=5, bold=2, title_characters=len(title), description_characters=len(DESC), boundary_chars=len(boundary), image_count=2)
    record = dict(number=226, title=title, description=DESC, prepared_date="2026-12-24", status=STATUS,
                  article_path="公众号/文章/" + ARTICLE.name, article_sha256=digest(ARTICLE), preview_path="公众号/素材/" + PREVIEW.name,
                  body_stats=stats, images=images,
                  cover=dict(file=COVER.name, size=[900, 383], square_crop=list(CROP), style="数据刻度", sha256=digest(COVER), note="深墨底、青色高条与珊瑚短条对照，中央暖白文字岛；1:1裁切保留品牌、主副题和日期。仅为概念刻度示意，不表示实际数值比例。"),
                  sources=urls, increment_card="公众号/素材/" + CARD.name,
                  source_notes="澎湃新闻2026-12-23 15:02原创新闻（记者石子怡，栏目有戏），单源。文章引用CNNIC第58次报告（央视新闻报道）、2026年南京数字视听产业发展研究报告（安徽网络视听微信公众号图源）、新榜抖音/快手在播短剧热度周榜TOP20、未具名第三方监测（2026上半年抖音端原生上线22.19万部/破亿1055部/不足0.5%）、川观智库15家企业调研（7家选精品剧及自研IP）、腾讯/媒体此前对泫九的采访转述，以及张斌、高太山受访观点。",
                  planned_settings=dict(creation_source="含AI生成内容", original=False, mid_article_ad_count=ad_count, mid_article_ad_position="第二节（热度榜席位）最后一段之后" if ad_count else None, group_notification=False, scheduled=False),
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
    proof = Image.new("RGB", (1360, 1190), "#DDE3DD")
    proof.paste(art, (24, 25))
    proof.paste(art.crop(CROP), (950, 25))
    proof.paste(one.resize((540, 700), Image.Resampling.LANCZOS), (60, 450))
    proof.paste(two.resize((540, 700), Image.Resampling.LANCZOS), (760, 450))
    proof.save(PROOF, optimize=True)
    build_preview()
