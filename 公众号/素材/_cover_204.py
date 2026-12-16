"""204 转发封面。左侧 20 格标尺（前 5 格红）、右侧 15 条分六组的文件示意，中间票签排字。"""
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw, ImageFont

DEST = Path(__file__).resolve().with_name("封面_204_新疆微短剧_900x383.png")
S = 4
INK, PAPER, RED = "#113F41", "#F8F2E3", "#B53421"
DEEP, GOLD, MIST, CREAM, GREY = "#082F34", "#BD934E", "#DCCBA8", "#FFF9EC", "#3E5E5C"
FONTS = Path("/System/Library/Fonts")


def pts(*coords):
    return tuple(round(v*S) for v in coords)


def print_cover():
    im = Image.new("RGB", pts(900, 383), PAPER)
    d = ImageDraw.Draw(im)

    def box(c, k):
        d.rectangle(pts(*c), k)

    def frame(c, w, x0, y0, x1, y1):
        d.rectangle(pts(x0, y0, x1, y1), outline=c, width=round(S*w))

    def shape(k, *p):
        flat = []
        for v in p:
            flat.extend(v) if isinstance(v, (tuple, list)) else flat.append(v)
        d.polygon(pts(*flat), k)

    def stroke(k, w, *p):
        d.line(pts(*p), k, width=round(S*w), joint="curve")

    rng = Random(204)

    # 左侧：20 格标尺（每格 = 1 个工作日），前 5 格红、后 15 格浅色。
    frame(GOLD, 1.4, 40, 56, 196, 330)
    box((44, 60, 192, 326), CREAM)
    for i in range(20):
        y = 76 + i * 12.2
        box((62, y, 174, y + 7.5), RED if i < 5 else MIST)
    box((62, 336, 174, 339), GOLD)

    # 右侧：15 条按 3/4/2/2/2/2 分成六组，最后两条（第 14、15 条）红色。
    frame(GOLD, 1.4, 700, 52, 862, 332)
    box((696, 48, 858, 328), CREAM)
    f_small = ImageFont.truetype(str(FONTS/"Hiragino Sans GB.ttc"), 17*S, index=2)
    l, t, r, b = d.textbbox((0, 0), "15 条措施", font=f_small)
    d.text((round(777*S-(l+r)/2), round(74*S-(t+b)/2)), "15 条措施", INK, font=f_small)
    stroke(GOLD, 1.2, 722, 92, 834, 92)
    groups = (3, 4, 2, 2, 2, 2)
    assert sum(groups) == 15
    y = 104.0
    idx = 0
    for g, n in enumerate(groups):
        for _ in range(n):
            w = 76 + rng.random() * 28
            col = RED if idx >= 13 else (INK if idx % 3 == 0 else GREY)
            box((718, y, 718 + w, y + 5.2), col)
            y += 8.4
            idx += 1
        y += 6.4
    assert y < 322, y

    # 中央票签和题字，完整收在方形转发图（x 259—642）内。
    box((245, 0, 655, 383), PAPER)
    for left, right, y0, y1, weight in [(268, 632, 12, 370, 1.9), (273, 627, 17, 365, .7)]:
        c = 15
        stroke(INK, weight, left+c, y0, right-c, y0, right, y0+c, right, y1-c,
               right-c, y1, left+c, y1, left, y1-c, left, y0+c, left+c, y0)
    for x in (280, 620):
        for y in (24, 358):
            shape(RED, x-4, y, x, y-4, x+4, y, x, y+4)

    def title(txt, x, y, size, color, stroke_px=0, sans=False):
        name = "Hiragino Sans GB.ttc" if sans else "Supplemental/Songti.ttc"
        f = ImageFont.truetype(str(FONTS/name), size*S, index=2 if sans else 0)
        sw = round(stroke_px*S)
        l, t, r, b = d.textbbox((0, 0), txt, font=f, stroke_width=sw)
        xy = (round(x*S-(l+r)/2), round(y*S-(t+b)/2))
        assert 266*S < xy[0]+l and xy[0]+r < 634*S, txt
        d.text(xy, txt, fill=color, font=f, stroke_width=sw)

    box((292, 45, 608, 88), RED)
    title("新疆微短剧 15 条 · 规划备案", 450, 66, 22, PAPER, sans=True)
    title("20 个工作日", 450, 156, 68, INK, .6)
    title("缩到 5 个？", 450, 246, 58, RED, .5)
    for i in [-1, 1]:
        stroke(GOLD, 1.6, 450+149*i, 308, 450+103*i, 308)
        stroke(GOLD, .8, 450+139*i, 312, 450+109*i, 312)
    title("每年重点扶持不少于 3 部", 450, 332, 27, INK, .3)
    return im.resize((900, 383), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    art = print_cover()
    art.save(DEST, optimize=True)
    with Image.open(DEST) as check:
        assert check.size == (900, 383) and check.tobytes() == art.tobytes()
    print(DEST.name, DEST.stat().st_size)
