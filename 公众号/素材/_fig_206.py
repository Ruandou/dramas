"""206 | 果条。按媒体披露的权限绘图，用假设数字对比投流收支。"""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FIG1 = BASE / "206_图1_投放权限_1080.png"
FIG2 = BASE / "206_图2_投流收支_1080.png"
INK, PAPER, RED, GOLD = "#103E40", "#F9F2E1", "#B53421", "#DAB275"
TEAL, MUTED, TAN, PALE, MINT = "#126052", "#476360", "#D8C9A8", "#FFFDF5", "#DFEDE0"
FONTS = Path("/System/Library/Fonts")
S = 3


@lru_cache(None)
def face(style, size):
    path, idx = {
        "title": ("Supplemental/Songti.ttc", 0),
        "bold": ("Hiragino Sans GB.ttc", 2),
        "body": ("Hiragino Sans GB.ttc", 0),
    }[style]
    return ImageFont.truetype(str(FONTS / path), size*S, index=idx)


def points(xy):
    return tuple(round(x*S) for x in xy)


class Poster:
    def __init__(self, height, section, title, label):
        self.h = height
        self.image = Image.new("RGB", (1080*S, height*S), PAPER)
        self.draw = ImageDraw.Draw(self.image)
        self.box(INK, 0, 0, 1080, 103)
        self.text(64, 52, "一人短剧厂牌    /    果条", 36, PAPER, at="l")
        self.text(1016, 52, section, 36, PAPER, at="r")
        self.box(GOLD, 0, 110, 1080, 114)
        self.text(540, 215, title, 76, INK, "title")
        self.text(540, 311, label, 40, RED)

    def text(self, x, y, s, size, color=INK, style="bold", at="m"):
        font = face(style, size)
        sw = 2 if style == "title" else 0
        l, t, r, b = self.draw.textbbox((0, 0), s, font=font, stroke_width=sw)
        x = round(x*S - {"l": l, "m": (l+r)/2, "r": r}[at])
        y = round(y*S - (t+b)/2)
        assert 39*S <= x+l < x+r <= 1041*S and 0 < y+t < y+b < self.h*S, s
        self.draw.text((x, y), s, color, font=font, stroke_width=sw)

    def box(self, fill, *xy):
        self.draw.rectangle(points(xy), fill)

    def line(self, fill, width, *xy):
        self.draw.line(points(xy), fill, width=round(S*width), joint="curve")

    def dot(self, fill, x, y, r):
        self.draw.ellipse(points((x-r, y-r, x+r, y+r)), fill)

    def finish(self, path, note):
        for x in range(64, 1016, 28):
            self.line(TAN, 3, x, self.h-104, x+15, self.h-104)
        self.text(540, self.h-52, note, 32, MUTED, "body")
        result = self.image.resize((1080, self.h), Image.Resampling.LANCZOS)
        result.save(path, optimize=True)
        with Image.open(path) as saved:
            assert saved.size == result.size and saved.tobytes() == result.tobytes()
        print(path.name, result.size, path.stat().st_size)


def rights():
    p = Poster(1328, "账号权限", "你的账号能投哪种剧？", "仿真人剧归在漫剧这一栏")
    p.box(INK, 54, 382, 1026, 512)
    for x, name in [(249, "账号身份"), (590, "真人短剧"), (880, "漫剧")]:
        p.text(x, 447 if x != 880 else 426, name, 45, PALE)
    p.text(880, 480, "含仿真人剧", 34, PAPER, "body")
    rows = (("个人版权方", "版权人账号", False, True),
            ("版权方机构", "", True, True),
            ("投资出品方机构", "", True, False),
            ("导演、编剧、演员", "", False, False))
    for i, (name, sub, real, comic) in enumerate(rows):
        y = 512 + 131*i
        p.box(PALE, 54, y, 1026, y+131)
        p.text(249, y+(42 if sub else 65), name, 42 if len(name) < 8 else 39)
        if sub:
            p.text(249, y+96, sub, 34, MUTED, "body")
        for x, allowed in [(590, real), (880, comic)]:
            if allowed:
                p.box(MINT, x-145, y, x+145, y+131)
                p.dot(TEAL, x-65, y+65, 23)
                p.line(PALE, 5, x-77, y+65, x-68, y+74, x-52, y+55)
                p.text(x+26, y+65, "可投", 45, TEAL)
            else:
                p.text(x, y+65, "暂不可投", 40, MUTED, "body")
        p.line(TAN, 2, 54, y+131, 1026, y+131)
    for x in (445, 735):
        p.line(TAN, 2, x, 512, x, 1036)
    p.text(540, 1106, "作品须已在红果发布且符合平台规范。", 40)
    p.text(540, 1168, "机构员工号还要有这部剧的管理权限。", 39, MUTED, "body")
    p.finish(FIG1, "据亿邦动力、新榜对果条的介绍整理  ·  2026 年 12 月")


def returns():
    paid, spent, revenue = 100, 60, 80
    refund = paid - spent
    threshold = revenue - spent
    p = Poster(1460, "假设算例", f"分到 {revenue} 元，花了 {spent} 元", "投流多赚了多少，要看不投能分多少")
    p.box(INK, 56, 382, 1024, 516)
    for x, msg in [(210, f"支付 {paid} 元"), (540, f"退回 {refund} 元"), (870, f"实耗 {spent} 元")]:
        p.text(x, 450, msg, 45, PAPER)
    p.line(GOLD, 6, 359, 450, 391, 450)
    for y in (442, 458):
        p.line(GOLD, 6, 690, y, 720, y)
    left, step = 97, 11
    mark = left + step*spent
    for i, (base, color) in enumerate(((50, RED), (10, TEAL))):
        extra = revenue - base
        net = extra - spent
        y = 584 + i*306
        p.text(77, y+14, f"假如不投能分 {base} 元", 47, INK, at="l")
        verdict = "少赚" if net < 0 else "多赚"
        p.text(998, y+14, f"{verdict} {abs(net)} 元", 53, color, at="r")
        p.box("#E9DFC8", left, y+90, left+step*revenue, y+177)
        p.box(color, left, y+90, left+step*extra, y+177)
        p.text(left+147, y+133, f"多分 {extra} 元", 42, PALE)
        p.line(PAPER, 10, mark, y+78, mark, y+191)
        p.line(INK, 5, mark, y+78, mark, y+191)
        p.dot(INK, mark, y+78, 7)
        p.text(mark, y+230, f"投流费 {spent} 元", 37, MUTED, "body")
        p.text(96, y+230, f"{revenue} － {base} = {extra} 元", 38, MUTED, "body", at="l")
        if i == 0:
            p.line(TAN, 2, 64, y+276, 1016, y+276)
    p.line(GOLD, 3, 60, 1178, 1020, 1178)
    p.text(540, 1240, f"不投能分 {threshold} 元，投与不投就打平了。", 44)
    p.text(540, 1304, "两种假设都用同一部剧、同一时段作比较。", 38, MUTED, "body")
    p.finish(FIG2, "本号假设，非实投数据  ·  只计分成与投流费，单位为元")


if __name__ == "__main__":
    rights()
    returns()
