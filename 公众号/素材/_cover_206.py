"""206｜红果投流。电影摄影机、漫画分格和中央的电影票。"""
from math import cos, radians, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DEST = Path(__file__).resolve().with_name("封面_206_红果投流_900x383.png")
FONTS = Path("/System/Library/Fonts")
S = 4
INK, DEEP, JADE, TEAL = "#113F41", "#072E32", "#39746D", "#235553"
GOLD, PAPER, RED, RUST = "#DAB275", "#F9F2E1", "#B53421", "#E15436"


def print_cover():
    im = Image.new("RGB", (900*S, 383*S), INK)
    d = ImageDraw.Draw(im)

    def scaled(xy):
        return tuple(round(v*S) for v in xy)

    def poly(c, *xy):
        d.polygon(scaled(xy), c)

    def line(c, w, *xy):
        d.line(scaled(xy), c, width=round(w*S), joint="curve")

    def box(c, x, y, x1, y1, radius=0):
        d.rounded_rectangle(scaled((x, y, x1, y1)), round(radius*S), fill=c)

    def dot(c, x, y, r):
        d.ellipse(scaled((x-r, y-r, x+r, y+r)), fill=c)

    def shine(x, y, r, c=GOLD):
        poly(c, x, y-r, x+r*.21, y-r*.18, x+r*.8, y,
             x+r*.21, y+r*.18, x, y+r, x-r*.21, y+r*.18,
             x-r*.8, y, x-r*.21, y-r*.18)

    # 两端各自向外延伸的放射纹，中央让给票面。
    for cx in (120, 789):
        for angle in range(0, 360, 18):
            a, b = radians(angle), radians(angle+8)
            poly(TEAL, cx, 194, cx+320*cos(a), 194+320*sin(a),
                 cx+320*cos(b), 194+320*sin(b))

    # 老式双盘摄影机。镜头右侧有一束投到票面的光。
    poly(JADE, 217, 175, 264, 139, 264, 271, 217, 233)
    line(GOLD, 1.5, 215, 184, 263, 158)
    line(GOLD, 1.5, 215, 224, 263, 248)
    for x, x1 in ((80, 12), (108, 108), (136, 204)):
        line(DEEP, 18, x, 255, x1, 396)
        line(GOLD, 2.0, x+5, 255, x1+5, 396)
    box(GOLD, 69, 247, 146, 277, 6)
    box(DEEP, 72, 249, 143, 272, 4)
    box(RED, 0, 177, 26, 217, 4)
    box(GOLD, 9, 184, 26, 210)
    box(GOLD, 155, 176, 203, 225, 4)
    box(DEEP, 157, 180, 200, 221)
    for x in (173, 179, 185):
        line(JADE, 2, x, 181, x, 220)
    poly(GOLD, 191, 175, 221, 157, 221, 244, 191, 226)
    poly(DEEP, 194, 177, 218, 162, 218, 239, 194, 224)
    box(RUST, 215, 155, 224, 246, 2)
    box(GOLD, 20, 142, 168, 254, 10)
    box(DEEP, 23, 145, 165, 251, 8)
    box(TEAL, 29, 154, 159, 240, 5)
    box(INK, 29, 171, 159, 240, 5)
    dot(RUST, 55, 199, 12)
    dot(PAPER, 53, 197, 4)
    for y in range(184, 222, 7):
        line(GOLD, 2, 87, y, 145, y)
    for x, y, r in ((154, 113, 43), (62, 106, 52)):
        for frac, c in ((1, GOLD), (.95, DEEP), (.85, JADE), (.80, PAPER)):
            dot(c, x, y, r*frac)
        for k in range(5):
            a = radians(72*k - (60 if x == 62 else 95))
            dot(DEEP, x+r*.51*cos(a), y+r*.51*sin(a), r*.216)
        dot(RED, x, y, r*.15)
        dot(GOLD, x, y, r*.054)
    shine(131, 39, 10, PAPER)
    shine(221, 69, 20)
    shine(233, 51, 7)
    shine(46, 290, 8, PAPER)

    # 漫画页、半调网点、对白框与分镜的速度线。
    poly(DEEP, 696, 98, 869, 57, 921, 296, 748, 335)
    poly(GOLD, 686, 94, 867, 52, 920, 290, 738, 330)
    poly(DEEP, 682, 78, 862, 42, 913, 282, 731, 320)
    poly(PAPER, 676, 73, 859, 36, 910, 276, 726, 314)
    poly(INK, 689, 82, 850, 50, 877, 171, 716, 207)
    poly(RUST, 693, 85, 847, 54, 872, 168, 719, 202)
    for i in range(24):
        for j in range(16):
            x = 698 + 6.3*i + 1.42*j
            y = 91 - 1.28*i + 6.6*j
            dot(RED, x, y, 1.65)
    poly(INK, 717, 217, 769, 206, 785, 289, 734, 300)
    for x in range(729, 769, 9):
        line(GOLD, 2.5, x, 218, 771, 278)
    poly(INK, 777, 204, 878, 181, 895, 266, 794, 288)
    poly(JADE, 782, 206, 876, 185, 891, 263, 797, 283)
    for x, y in ((794, 209), (865, 192), (883, 251), (806, 273)):
        line(INK, 2, x, y, 836, 235)
    box(DEEP, 795, 206, 875, 249, 19)
    poly(DEEP, 834, 245, 846, 264, 850, 246)
    box(PAPER, 798, 209, 872, 246, 16)
    poly(PAPER, 836, 242, 845, 256, 848, 242)
    for x in (820, 835, 850):
        dot(INK, x, 228, 4)
    # 右上格的爆炸形气泡。
    for radius, c in ((1, DEEP), (.88, PAPER)):
        pts = []
        for k in range(24):
            a = radians(k*15-5)
            r = radius * (.63 if k % 2 else 1)
            pts.extend((778+94*cos(a)*r, 126+83*sin(a)*r))
        poly(c, *pts)
    poly(DEEP, 757, 97, 778, 92, 782, 135, 771, 137)
    dot(RED, 780, 150, 7.5)
    poly(DEEP, 793, 94, 811, 98, 799, 133, 790, 131)
    dot(RED, 792, 144, 6)
    shine(674, 287, 18)
    shine(695, 307, 7, PAPER)
    shine(884, 74, 10, PAPER)
    shine(798, 351, 11)

    # 票面两边的咬口。中心裁切保留全部字形和装饰分隔。
    box(PAPER, 259, 0, 642, 383)
    for x in (259, 642):
        for y in range(11, 383, 18):
            dot(INK, x, y, 4)
    for y in (19, 364):
        line(INK, 2, 277, y, 624, y)
        line(GOLD, 1.25, 277, y+4 if y == 19 else y-4, 624, y+4 if y == 19 else y-4)

    def title(txt, cx, cy, size, c, sans=False, stroke=0):
        path = FONTS / ("Hiragino Sans GB.ttc" if sans else "Supplemental/Songti.ttc")
        font = ImageFont.truetype(str(path), round(size*S), index=2 if sans else 0)
        sw = round(stroke*S)
        l, t, r, b = d.textbbox((0, 0), txt, font=font, stroke_width=sw)
        x, y = round(cx*S-(l+r)/2), round(cy*S-(t+b)/2)
        assert 275*S < x+l and x+r < 626*S and 24*S < y+t and y+b < 359*S
        d.text((x, y), txt, font=font, fill=c, stroke_width=sw)

    box(RED, 396, 43, 505, 87, 3)
    title("果 条", 450, 65, 26, PAPER, sans=True)
    for i in (-1, 1):
        shine(450+i*79, 65, 9, RED)
        line(GOLD, 1.75, 450+i*96, 65, 450+i*156, 65)
    title("红果投流", 450, 150, 81, INK, stroke=1.0)
    title("个人能投啥？", 456, 241, 55, RED, stroke=.6)
    title("真人短剧  /  漫剧", 450, 317, 25, INK, sans=True)
    for i in (-1, 1):
        line(GOLD, 2, 450+i*118, 317, 450+i*154, 317)
    return im.resize((900, 383), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    art = print_cover()
    art.save(DEST, optimize=True)
    with Image.open(DEST) as check:
        assert check.size == (900, 383) and check.tobytes() == art.tobytes()
    print(DEST.name, DEST.stat().st_size)
