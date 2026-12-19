"""213｜安徽微短剧储备名单。左侧 41 个点里 16 个被选亮，右侧创享会六大板块，中间票签排题字。"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DEST = Path(__file__).resolve().with_name("封面_213_安徽储备_900x383.png")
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

    def sans(txt, cx, cy, size, c, weight=2, anchor="mm"):
        f = ImageFont.truetype(str(FONTS/"Hiragino Sans GB.ttc"), round(size*S), index=weight)
        d.text(sc((cx, cy)), txt, c, font=f, anchor=anchor)

    # 左：41 个点阵，其中 16 个点亮。
    picked = {0, 2, 5, 7, 10, 11, 13, 16, 18, 21, 22, 24, 27, 30, 33, 37}
    for i in range(41):
        r, c = divmod(i, 7)
        x, y = 50 + c*27, 94 + r*27
        if i in picked:
            dot(GOLD, x, y, 6.5)
        else:
            dot(JADE, x, y, 4.5)
    sans("41 个项目报送", 131, 292, 17, PAPER, weight=0)
    sans("16 个入选 · 约四成", 131, 322, 17, GOLD)
    for x, y, r in ((34, 68, 4), (232, 60, 3), (34, 348, 3)):
        dot(GOLD, x, y, r)

    # 右：创享会六大板块。
    sans("创享会 · 六大板块", 771, 96, 17, GOLD)
    items = [("名单发布", 660, 138), ("路演招商", 772, 138),
             ("剧本急诊", 660, 178), ("网文IP速配", 772, 178),
             ("圆桌对话", 660, 218), ("成果回顾", 772, 218)]
    for label, x, y in items:
        box(GOLD, x, y-4, x+6, y+2, 1)
        sans(label, x+16, y-1, 17, PAPER, anchor="lm")
    sans("完整名单 · 扶持金额未公布", 771, 286, 16, PAPER, weight=0)
    sans("2026.12.17 · 合肥", 771, 316, 15, GOLD, weight=0)
    for x, y, r in ((654, 66, 4), (890, 60, 3), (890, 348, 3)):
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
    title("安徽微短剧", 450, 62, 20, PAPER, sans_=True)
    title("41 个项目报送", 450, 128, 42, RED, stroke=.5)
    title("16 个入选储备", 450, 184, 42, RED, stroke=.5)
    for i in (-1, 1):
        line(GOLD, 1.75, 450 + i*22, 224, 450 + i*104, 224)
        dot(GOLD, 450 + i*122, 224, 3.5)
    title("皖美视听 · 微剧星火", 450, 256, 21, INK, sans_=True)
    title("一份储备名单 · 六个板块", 450, 310, 18, INK, sans_=True)

    return im.resize((900, 383), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    art = print_cover()
    art.save(DEST, optimize=True)
    with Image.open(DEST) as check:
        assert check.size == (900, 383) and check.tobytes() == art.tobytes()
    print(DEST.name, DEST.stat().st_size)
