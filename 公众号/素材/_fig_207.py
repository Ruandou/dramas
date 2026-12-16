"""207 | 红果免广告。按公开报道的档位折算每天单价，再算按天买与买卡的差额。"""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FIG1 = BASE / "207_图1_各档日价_1080.png"
FIG2 = BASE / "207_图2_按天与买卡_1080.png"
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
        self.text(64, 52, "一人短剧厂牌    /    免广告", 36, PAPER, at="l")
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

    def finish(self, path, note):
        for x in range(64, 1016, 28):
            self.line(TAN, 3, x, self.h-104, x+15, self.h-104)
        self.text(540, self.h-52, note, 32, MUTED, "body")
        result = self.image.resize((1080, self.h), Image.Resampling.LANCZOS)
        result.save(path, optimize=True)
        with Image.open(path) as saved:
            assert saved.size == result.size and saved.tobytes() == result.tobytes()
        print(path.name, result.size, path.stat().st_size)


def daily():
    rows = (
        ("1天 · 标准价", "7.9元", 7.90, "7.90 元/天", RED),
        ("1天 · 优惠价", "1.9元", 1.90, "1.90 元/天", RED),
        ("7天", "8元", 8/7, "≈ 1.14 元/天", TEAL),
        ("1个月", "30元", 30/30, "1.00 元/天", TEAL),
        ("3个月", "78元", 78/90, "≈ 0.87 元/天", TEAL),
        ("12个月", "260元", 260/365, "≈ 0.71 元/天", TEAL),
    )
    p = Poster(1400, "日单价", "各档折合到每天，差多少？", "同样是一天，7.90元 到 0.71元")
    p.box(INK, 54, 378, 1026, 434)
    p.text(80, 406, "档位（售价）", 34, PALE, at="l")
    p.text(1000, 406, "折合每天", 34, PALE, at="r")
    scale, bar_x = 300/7.9, 478
    for i, (name, price, per_day, shown, color) in enumerate(rows):
        y = 434 + 116*i
        p.box(PALE, 54, y, 1026, y+116)
        p.text(80, y+58, f"{name}　{price}", 40, INK, at="l")
        w = max(per_day*scale, 9)
        p.box("#E9DFC8", bar_x, y+38, bar_x+300, y+78)
        p.box(color, bar_x, y+38, bar_x+w, y+78)
        p.text(1000, y+58, shown, 40, color, at="r")
        p.line(TAN, 2, 54, y+116, 1026, y+116)
    p.box(MINT, 54, 1160, 1026, 1262)
    p.text(540, 1211, "四个会员档折算下来，每天 0.71 — 1.14 元", 43, TEAL)
    p.finish(FIG1, "按 30/90/365 天折算  ·  据北京日报、成都日报、IT之家")


def compare():
    p = Poster(1280, "本号算例", "同样天数，按天买贵多少？", "按天均按 1.9 元优惠价折算")
    groups = (
        (382, "买一个月（30 天）", "1.9 × 30", 57, "月卡", 30, 27, "多花 27 元"),
        (742, "买一年（365 天）", "1.9 × 365", 693.5, "年卡", 260, 433.5, "多花 433.5 元"),
    )
    for top, head, calc, daily_cost, card, card_cost, extra, verdict in groups:
        p.text(80, top, head, 46, INK, at="l")
        p.text(1000, top, verdict, 48, RED, at="r")
        top_w = 300/max(daily_cost, card_cost)
        for j, (name, amount, color) in enumerate(((f"按天买　{calc}", daily_cost, RED), (card, card_cost, TEAL))):
            y = top + 62 + 92*j
            p.text(80, y+30, name, 38, INK, at="l")
            p.box(color, 474, y, 474 + amount*top_w, y+60)
            p.text(1000, y+30, f"{amount:g} 元", 42, color, at="r")
        p.line(TAN, 2, 64, top+246, 1016, top+246)
    p.text(540, 1016, "两组分别按本组最大值画条，不作跨组比较。", 36, MUTED, "body")
    p.text(540, 1076, "差价为：57 - 30 = 27；693.5 - 260 = 433.5 元", 34, MUTED, "body")
    p.finish(FIG2, "本号按报道价格折算  ·  未算 7.9 元标准价")


if __name__ == "__main__":
    daily()
    compare()
