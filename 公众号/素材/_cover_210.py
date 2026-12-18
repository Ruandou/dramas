"""210｜Meta Muse Video 2。左侧带声波的视频屏，右侧四格关键帧，中间票签排题字。"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DEST = Path(__file__).resolve().with_name("封面_210_Meta新模型_900x383.png")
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

    # 左：视频屏 + 声波条。
    box(GOLD, 40, 48, 222, 306, 16)
    box(DEEP, 47, 60, 215, 294, 10)
    d.ellipse(sc((88, 118, 176, 206)), outline=GOLD, width=round(S*4))
    d.polygon(sc((124, 138, 124, 186, 160, 162)), PAPER)
    heights = (16, 34, 22, 46, 28, 38, 20, 30, 14)
    for i, h in enumerate(heights):
        x = 64 + i*16
        box(GOLD if i % 2 else PAPER, x, 232 - h/2, x + 8, 232 + h/2, 3)
    sans("30 秒 · 音画同步", 131, 336, 19, PAPER, weight=0)
    for x, y, r in ((26, 72, 4), (236, 64, 3), (26, 286, 3), (236, 300, 4)):
        dot(GOLD, x, y, r)

    # 右：四格关键帧，第三格标红。
    x0, y0, cw, ch, gap = 668, 148, 46, 58, 10
    for i in range(4):
        x = x0 + i*(cw+gap)
        box(GOLD, x-2, y0-2, x+cw+2, y0+ch+2, 5)
        box(RED if i == 2 else JADE, x, y0, x+cw, y0+ch, 3)
        if i == 2:
            dot(PAPER, x+cw/2, y0+ch/2, 7)
    box(RED, 734, 226, 848, 262, 5)
    sans("改这一帧", 791, 244, 19, PAPER)
    sans("关键帧编辑", 771, 292, 19, GOLD, weight=2)
    sans("Meta Muse Video 2", 771, 74, 18, PAPER, weight=0)
    for x, y, r in ((656, 100, 4), (886, 86, 3), (664, 334, 4), (884, 330, 3)):
        dot(GOLD, x, y, r)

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

    box(RED, 318, 42, 582, 82, 4)
    title("Meta · Muse Video 2", 450, 62, 18, PAPER, sans_=True)
    title("30秒音画同步", 450, 134, 46, RED, stroke=.4)
    title("还能改关键帧", 450, 204, 44, INK, stroke=.3)
    for i in (-1, 1):
        line(GOLD, 1.75, 450 + i*22, 246, 450 + i*104, 246)
        dot(GOLD, 450 + i*122, 246, 3.5)
    title("对做短剧有什么用？", 450, 288, 26, RED, sans_=True, stroke=.2)
    title("API 已开放 · 定价未公布", 450, 330, 20, INK, sans_=True)

    return im.resize((900, 383), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    art = print_cover()
    art.save(DEST, optimize=True)
    with Image.open(DEST) as check:
        assert check.size == (900, 383) and check.tobytes() == art.tobytes()
    print(DEST.name, DEST.stat().st_size)
