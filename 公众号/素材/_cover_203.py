"""203 转发封面。左边获奖证书、右边营业执照，中间票签排字保留居中方裁。"""
from math import cos, sin, radians
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw, ImageFont


DEST = Path(__file__).resolve().with_name("封面_203_江西AI短剧_900x383.png")
S = 4
INK, PAPER, RED = "#113F41", "#F8F2E3", "#B53421"
DEEP, GOLD, MIST = "#082F34", "#BD934E", "#DCCBA8"
CREAM, GREY = "#FFF9EC", "#3E5E5C"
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

    def circle(x, y, radius, k, border=None, w=1):
        d.ellipse(pts(x-radius, y-radius, x+radius, y+radius), k,
                  outline=border, width=round(w*S))

    rng = Random(203)

    # 左侧：获奖证书。纸面、红头横幅、正文线、金色边框与红色印章。
    box((38, 66, 240, 330), GOLD)
    box((34, 60, 236, 326), CREAM)
    frame(GOLD, 1.4, 43, 69, 227, 317)
    box((52, 84, 218, 128), RED)
    f = ImageFont.truetype(str(FONTS/"Supplemental/Songti.ttc"), 27*S, index=0)
    l, t, r, b = d.textbbox((0, 0), "获奖证书", font=f)
    d.text((round(135*S-(l+r)/2), round(106*S-(t+b)/2)), "获奖证书", PAPER, font=f)
    for i, (x0, x1) in enumerate([(62, 208), (62, 196), (62, 204), (62, 150)]):
        box((x0, 158+20*i, x1, 165+20*i), GREY if i else INK)
    circle(190, 278, 31, RED)
    circle(190, 278, 24, CREAM)
    circle(190, 278, 22, RED, border=RED, w=2)
    star = []
    for i in range(10):
        ang = -90 + i*36
        rad = 13 if i % 2 == 0 else 5.5
        star.append((190+rad*cos(radians(ang)), 278+rad*sin(radians(ang))))
    shape(PAPER, *star)
    box((60, 250, 118, 257), INK)
    box((60, 268, 104, 275), GREY)
    # 证书丝带结
    shape(GOLD, 52, 60, 86, 42, 112, 40, 104, 66, 86, 78, 70, 66)
    shape("#A67C3B", 86, 42, 112, 40, 104, 66, 92, 58)
    circle(84, 54, 8, INK)

    # 右侧：营业执照。抬头、条目线、二维码占位与红色印章。
    box((668, 62, 870, 334), GOLD)
    box((664, 56, 866, 328), CREAM)
    frame(INK, 1.4, 673, 65, 857, 319)
    f2 = ImageFont.truetype(str(FONTS/"Supplemental/Songti.ttc"), 26*S, index=0)
    l, t, r, b = d.textbbox((0, 0), "营业执照", font=f2)
    d.text((round(765*S-(l+r)/2), round(90*S-(t+b)/2)), "营业执照", INK, font=f2)
    stroke(GOLD, 1.4, 700, 112, 830, 112)
    for i, (x0, x1) in enumerate([(686, 812), (686, 822), (686, 800), (686, 818)]):
        box((x0, 136+22*i, x1, 143+22*i), GREY if i else INK)
    for r_ in range(4):
        for c_ in range(4):
            if rng.random() > .32:
                box((696+12*c_, 250+12*r_, 705+12*c_, 259+12*r_), INK)
    circle(820, 280, 29, RED)
    circle(820, 280, 22, CREAM)
    circle(820, 280, 20, RED, border=RED, w=2)
    shape(PAPER, 820, 267, 824, 276, 833, 276, 826, 282, 829, 291,
          820, 286, 811, 291, 814, 282, 807, 276, 816, 276)
    box((686, 286, 740, 293), INK)
    box((686, 300, 722, 306), GREY)

    # 中央票签和题字，四角与边线完整收在方形转发图内。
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
        assert 274*S < xy[0]+l and xy[0]+r < 627*S, txt
        d.text(xy, txt, fill=color, font=f, stroke_width=sw)

    box((320, 45, 580, 88), RED)
    title("江西 AI 短剧大赛", 450, 66, 28, PAPER, sans=True)
    title("领奖金前", 450, 155, 80, INK, .65)
    title("先注册公司？", 450, 242, 55, RED, .5)
    for i in [-1, 1]:
        stroke(GOLD, 1.6, 450+149*i, 312, 450+103*i, 312)
        stroke(GOLD, .8, 450+139*i, 316, 450+109*i, 316)
    title("163 部作品 · 16 个奖", 450, 330, 27, INK, .3)
    return im.resize((900, 383), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    art = print_cover()
    art.save(DEST, optimize=True)
    with Image.open(DEST) as check:
        assert check.size == (900, 383) and check.tobytes() == art.tobytes()
    print(DEST.name, DEST.stat().st_size)
