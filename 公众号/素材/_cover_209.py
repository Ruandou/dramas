"""209｜支付宝乐布丁。左侧首页图标格，右侧布丁币与三种权益，中间票签排题字。"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DEST = Path(__file__).resolve().with_name("封面_209_支付宝乐布丁_900x383.png")
FONTS = Path("/System/Library/Fonts")
S = 4
INK, DEEP, JADE, TEAL = "#113F41", "#072E32", "#39746D", "#235553"
GOLD, PAPER, RED, RUST = "#DAB275", "#F9F2E1", "#B53421", "#E15436"


def print_cover():
    im = Image.new("RGB", (900*S, 383*S), INK)
    d = ImageDraw.Draw(im)

    def sc(xy):
        return tuple(round(v*S) for v in xy)

    def box(c, x, y, x1, y1, radius=0):
        d.rounded_rectangle(sc((x, y, x1, y1)), round(radius*S), fill=c)

    def line(c, w, *xy):
        d.line(sc(xy), c, width=round(w*S), joint="curve")

    def dot(c, x, y, r):
        d.ellipse(sc((x-r, y-r, x+r, y+r)), fill=c)

    def sans(txt, cx, cy, size, c, weight=2):
        f = ImageFont.truetype(str(FONTS/"Hiragino Sans GB.ttc"), round(size*S), index=weight)
        d.text(sc((cx, cy)), txt, c, font=f, anchor="mm")

    # 左：支付宝首页常用栏，九宫格里亮出「乐」图标。
    box(GOLD, 42, 46, 222, 314, 18)
    box(DEEP, 49, 58, 215, 302, 10)
    sans("支付宝首页", 132, 342, 19, PAPER, weight=0)
    cw, gap, x0, y0 = 34, 12, 78, 84
    for i in range(9):
        col, row = i % 3, i // 3
        x, y = x0 + col*(cw+gap), y0 + row*(cw+gap)
        if i == 4:
            box(RED, x, y, x+cw, y+cw, 7)
            sans("乐", x+cw/2, y+cw/2, 18, PAPER)
        else:
            box(JADE if i % 2 else TEAL, x, y, x+cw, y+cw, 7)
    for x, y, r in ((28, 70, 4), (238, 62, 3), (26, 300, 3), (238, 318, 4)):
        dot(GOLD, x, y, r)

    # 右：布丁币一枚，下面三种可兑换权益。
    dot(GOLD, 760, 124, 52)
    dot(PAPER, 760, 124, 44)
    sans("布丁币", 760, 124, 19, RED)
    for i, label in enumerate(("外卖红包", "公交地铁", "影视季卡")):
        y = 206 + i*48
        line(GOLD, 1.5, 760, 176, 760, y-8)
        box(JADE, 672, y, 848, y+34, 6)
        sans(label, 760, y+17, 17, PAPER)
    sans("签到 / 看剧攒币", 760, 356, 16, GOLD, weight=0)

    # 中央票签。
    box(PAPER, 259, 0, 642, 383)
    for x in (259, 642):
        for y in range(11, 383, 18):
            dot(INK, x, y, 4)
    for y in (19, 364):
        line(INK, 2, 277, y, 624, y)
        line(GOLD, 1.25, 277, y + (4 if y == 19 else -4), 624, y + (4 if y == 19 else -4))

    def title(txt, cx, cy, size, c, sans_=False, stroke=0):
        path = FONTS / ("Hiragino Sans GB.ttc" if sans_ else "Supplemental/Songti.ttc")
        font = ImageFont.truetype(str(path), round(size*S), index=2 if sans_ else 0)
        sw = round(stroke*S)
        l, t, r, b = d.textbbox((0, 0), txt, font=font, stroke_width=sw)
        x, y = round(cx*S-(l+r)/2), round(cy*S-(t+b)/2)
        assert 275*S < x+l and x+r < 626*S and 24*S < y+t and y+b < 359*S, (txt, x+l, x+r, y+t, y+b)
        d.text((x, y), txt, font=font, fill=c, stroke_width=sw)

    box(RED, 366, 42, 534, 82, 4)
    title("支付宝 · 乐布丁", 450, 62, 20, PAPER, sans_=True)
    title("看剧攒币", 450, 134, 58, RED, stroke=.5)
    title("换外卖红包", 450, 208, 44, INK, stroke=.3)
    for i in (-1, 1):
        line(GOLD, 1.75, 450 + i*22, 248, 450 + i*104, 248)
        dot(GOLD, 450 + i*122, 248, 3.5)
    title("做剧的先看什么？", 450, 288, 28, RED, sans_=True, stroke=.2)
    title("首页常用栏 · 免费短剧", 450, 330, 21, INK, sans_=True)

    return im.resize((900, 383), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    art = print_cover()
    art.save(DEST, optimize=True)
    with Image.open(DEST) as check:
        assert check.size == (900, 383) and check.tobytes() == art.tobytes()
    print(DEST.name, DEST.stat().st_size)
