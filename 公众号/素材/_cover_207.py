"""207｜红果免广告。左侧带斜杠的广告屏，右侧 30 格日历，中间票签排价格与问句。"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DEST = Path(__file__).resolve().with_name("封面_207_红果免广告_900x383.png")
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

    def ring(c, w, x, y, r):
        d.ellipse(sc((x-r, y-r, x+r, y+r)), outline=c, width=round(w*S))

    def sans(txt, cx, cy, size, c, weight=2, anchor="mm"):
        f = ImageFont.truetype(str(FONTS/"Hiragino Sans GB.ttc"), round(size*S), index=weight)
        d.text(sc((cx, cy)), txt, c, font=f, anchor=anchor)

    # 左：一台小电视，屏上是“AD”，罩着红色禁止圈。
    box(GOLD, 40, 96, 222, 286, 14)
    box(DEEP, 46, 102, 216, 280, 10)
    box(TEAL, 52, 108, 210, 274, 8)
    box(INK, 52, 108, 210, 274, 8)
    for i in range(7):
        line("#1E5654", 1.4, 62, 122 + i*22, 200, 122 + i*22)
    sans("AD", 131, 190, 58, PAPER, weight=2)
    ring(RED, 7.5, 131, 190, 55)
    line(RED, 8, 92, 229, 170, 151)
    box(GOLD, 108, 286, 154, 302)
    box(GOLD, 66, 302, 196, 312, 4)
    sans("刷到广告页", 131, 340, 20, PAPER, weight=0)
    for x, y, r in ((30, 62, 4), (232, 60, 3), (26, 322, 3), (240, 330, 4)):
        dot(GOLD, x, y, r)

    # 右：一个月 30 格日历（6 × 5），第一格标红 = 1 天。
    cw, gap, cols, rows = 22, 5, 6, 5
    gw = cols*cw + (cols-1)*gap
    x0 = 771 - gw/2
    y0 = 104
    for i in range(cols*rows):
        col, row = i % cols, i // cols
        x, y = x0 + col*(cw+gap), y0 + row*(cw+gap)
        box(RED if i == 0 else JADE, x, y, x+cw, y+cw, 3)
    sans("1 格 = 1 天", 771, 262, 21, PAPER, weight=0)
    sans("一个月 30 格", 771, 294, 21, GOLD, weight=2)
    sans("按天买 57 元", 771, 328, 19, PAPER, weight=0)
    for x, y, r in ((676, 70, 5), (866, 64, 4), (884, 350, 5), (664, 340, 3)):
        dot(GOLD, x, y, r)

    # 中央票签：咬口 + 上下装饰线。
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

    box(RED, 368, 42, 532, 82, 4)
    title("红果 · 免广告", 450, 62, 21, PAPER, sans_=True)
    title("1.9元", 450, 136, 84, RED, stroke=.6)
    title("免一天广告", 450, 212, 44, INK, stroke=.3)
    for i in (-1, 1):
        line(GOLD, 1.75, 450 + i*22, 248, 450 + i*104, 248)
        dot(GOLD, 450 + i*122, 248, 3.5)
    title("做剧的能分到吗？", 450, 286, 28, RED, sans_=True, stroke=.2)
    title("按天 57 元　月卡 30 元", 450, 330, 21, INK, sans_=True)

    return im.resize((900, 383), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    art = print_cover()
    art.save(DEST, optimize=True)
    with Image.open(DEST) as check:
        assert check.size == (900, 383) and check.tobytes() == art.tobytes()
    print(DEST.name, DEST.stat().st_size)
