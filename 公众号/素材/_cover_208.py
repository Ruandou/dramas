"""208｜AI短剧培训。左侧直播间手机，右侧判决书与红章，中间票签排问句与数字。"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DEST = Path(__file__).resolve().with_name("封面_208_AI短剧培训_900x383.png")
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

    def poly(c, *xy):
        d.polygon(sc(xy), c)

    def sans(txt, cx, cy, size, c, weight=2):
        f = ImageFont.truetype(str(FONTS/"Hiragino Sans GB.ttc"), round(size*S), index=weight)
        d.text(sc((cx, cy)), txt, c, font=f, anchor="mm")

    # 左：直播手机。屏幕里有播放键、直播标记和「包接单」气泡。
    box(GOLD, 40, 52, 224, 316, 20)
    box(DEEP, 47, 66, 217, 302, 12)
    box(RED, 62, 82, 106, 106, 5)
    sans("直播", 84, 94, 14, PAPER)
    box("#1E5654", 116, 88, 200, 100, 6)
    d.ellipse(sc((62, 148, 126, 212)), outline=GOLD, width=round(S*4))
    poly(PAPER, 82, 163, 82, 197, 110, 180)
    box(PAPER, 60, 232, 206, 262, 8)
    sans("包接单", 133, 247, 19, INK)
    poly(PAPER, 78, 260, 90, 260, 80, 272)
    box(RED, 96, 274, 196, 300, 5)
    sans("月入过万", 146, 287, 16, PAPER)
    sans("短视频里的广告", 132, 342, 19, PAPER, weight=0)
    for x, y, r in ((26, 80, 4), (238, 70, 3), (28, 300, 3), (240, 340, 4)):
        dot(GOLD, x, y, r)

    # 右：判决书，落红章。
    box(GOLD, 668, 62, 876, 300, 8)
    box(PAPER, 674, 68, 870, 294, 5)
    sans("判决书", 772, 94, 18, RED)
    for i, y in enumerate(range(118, 203, 18)):
        w = 160 if i in (1, 4) else 130
        line(TEAL if i < 3 else GOLD, 2, 694, y, 694 + w, y)
    box(RED, 772, 212, 840, 276, 6)
    sans("欺诈", 806, 244, 27, PAPER)
    sans("法院认定", 806, 322, 20, PAPER, weight=0)
    for x, y, r in ((656, 86, 4), (886, 70, 3), (666, 356, 4), (884, 352, 3)):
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
    title("央视调查 · 致富课", 450, 62, 20, PAPER, sans_=True)
    title("月入过万？", 450, 128, 58, RED, stroke=.5)
    title("先看这份判决", 450, 200, 44, INK, stroke=.3)
    for i in (-1, 1):
        line(GOLD, 1.75, 450 + i*22, 240, 450 + i*104, 240)
        dot(GOLD, 450 + i*122, 240, 3.5)
    title("新人月薪 2000—3000 元", 450, 278, 22, INK, sans_=True)
    title("有人交100元　有人交7000元", 450, 326, 21, RED, sans_=True)

    return im.resize((900, 383), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    art = print_cover()
    art.save(DEST, optimize=True)
    with Image.open(DEST) as check:
        assert check.size == (900, 383) and check.tobytes() == art.tobytes()
    print(DEST.name, DEST.stat().st_size)
