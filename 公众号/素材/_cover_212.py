"""212｜微短剧侵权赔偿。左侧被改名搬运的两格短剧，右侧天平倾向「价值」，中间票签排题字。"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DEST = Path(__file__).resolve().with_name("封面_212_侵权赔偿_900x383.png")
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

    # 左：两格短剧，右格显示被改名搬运。
    for x0, tag in ((40, "47集"), (138, "改名")):
        box(GOLD, x0, 108, x0+82, 292, 10)
        box(DEEP, x0+4, 112, x0+78, 288, 7)
        d.polygon([sc(q) for q in ((x0+29, 158), (x0+55, 174), (x0+29, 190))], fill=GOLD)
        sans(tag, x0+41, 232, 19, PAPER)
    sans("上线一天 被改名搬运", 131, 326, 17, PAPER, weight=0)
    for x, y, r in ((26, 72, 4), (236, 64, 3), (26, 286, 3), (236, 300, 4)):
        dot(GOLD, x, y, r)

    # 右：天平，右盘（价值）更低。
    box(GOLD, 700, 316, 846, 324, 4)
    box(GOLD, 768, 118, 778, 316)
    dot(GOLD, 773, 110, 9)
    line(GOLD, 4, 690, 146, 856, 164)
    for ex, ey, px in ((690, 146, 688), (856, 164, 848)):
        line(GOLD, 2, ex, ey, px-20, 206 if ey == 146 else 226)
        line(GOLD, 2, ex, ey, px+20, 206 if ey == 146 else 226)
    box(GOLD, 654, 204, 722, 216, 5)
    box(GOLD, 814, 224, 882, 236, 5)
    sans("成本", 688, 240, 20, PAPER)
    sans("价值", 848, 260, 20, GOLD)
    sans("从按成本定价到按价值定价", 770, 326, 17, PAPER, weight=0)
    for x, y, r in ((656, 86, 4), (886, 74, 3)):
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

    box(RED, 366, 42, 534, 82, 4)
    title("微短剧侵权赔偿", 450, 62, 20, PAPER, sans_=True)
    title("微短剧被搬运", 450, 130, 46, RED, stroke=.5)
    title("判赔为何多在", 450, 184, 26, INK, sans_=True)
    title("10万元以下", 450, 236, 42, RED, stroke=.5)
    for i in (-1, 1):
        line(GOLD, 1.75, 450 + i*22, 276, 450 + i*104, 276)
        dot(GOLD, 450 + i*122, 276, 3.5)
    title("三起判例 · 一份赔偿标准研究", 450, 310, 18, INK, sans_=True)

    return im.resize((900, 383), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    art = print_cover()
    art.save(DEST, optimize=True)
    with Image.open(DEST) as check:
        assert check.size == (900, 383) and check.tobytes() == art.tobytes()
    print(DEST.name, DEST.stat().st_size)
