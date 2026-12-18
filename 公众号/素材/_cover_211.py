"""211｜广州光影花城。左侧粤剧幕布，右侧 AI 芯片，中间票签排题字。"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DEST = Path(__file__).resolve().with_name("封面_211_光影花城_900x383.png")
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

    # 左：粤剧幕布（金边 + 红色竖褶 + 上檐）。
    box(GOLD, 40, 48, 222, 306, 8)
    box(RED, 46, 54, 216, 300)
    for i in range(8):
        x = 46 + i*22
        d.rectangle(sc((x, 54, x+11, 300)), fill="#8F2A1B")
    box(GOLD, 46, 54, 216, 92)
    for i in range(8):
        x = 46 + i*22
        dot(GOLD, x + 11, 96, 8)
    box(RED, 46, 92, 216, 118)
    sans("粤 剧", 131, 194, 40, PAPER)
    sans("粤剧舞台版衍生", 131, 336, 19, PAPER, weight=0)
    for x, y, r in ((26, 72, 4), (236, 64, 3), (26, 286, 3), (236, 300, 4)):
        dot(GOLD, x, y, r)

    # 右：AI 芯片。
    box(GOLD, 691, 96, 851, 256, 14)
    box(DEEP, 700, 105, 842, 247, 9)
    sans("AI", 771, 176, 58, PAPER)
    for k in range(4):
        line(GOLD, 3, 720 + k*34, 70, 720 + k*34, 96)
        line(GOLD, 3, 720 + k*34, 256, 720 + k*34, 282)
        line(GOLD, 3, 665, 126 + k*34, 691, 126 + k*34)
        line(GOLD, 3, 851, 126 + k*34, 877, 126 + k*34)
    sans("真人实拍 + AI 延展", 771, 318, 18, GOLD, weight=0)
    for x, y, r in ((656, 86, 4), (886, 74, 3), (664, 342, 4), (884, 336, 3)):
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

    box(RED, 356, 42, 544, 82, 4)
    title("广州 · 光影花城", 450, 62, 20, PAPER, sans_=True)
    title("《焚香记》", 450, 134, 60, RED, stroke=.5)
    title("粤剧 × AI", 450, 206, 42, INK, stroke=.3)
    for i in (-1, 1):
        line(GOLD, 1.75, 450 + i*22, 248, 450 + i*104, 248)
        dot(GOLD, 450 + i*122, 248, 3.5)
    title("12月25日首播", 450, 290, 28, RED, sans_=True, stroke=.2)
    title("五大AIGC创意中心签约", 450, 330, 20, INK, sans_=True)

    return im.resize((900, 383), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    art = print_cover()
    art.save(DEST, optimize=True)
    with Image.open(DEST) as check:
        assert check.size == (900, 383) and check.tobytes() == art.tobytes()
    print(DEST.name, DEST.stat().st_size)
