"""205 转发封面。左侧 0.11 / 0.57 元每秒价格条，右侧 45 格标尺，中间票签排字。"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DEST = Path(__file__).resolve().with_name("封面_205_可灵4.5_900x383.png")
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

    # 左侧：每秒价格条（0.11 : 0.57 ≈ 1 : 5.2，横向长度按比例）。
    frame(GOLD, 1.4, 40, 56, 196, 330)
    box((44, 60, 192, 326), CREAM)
    fs = ImageFont.truetype(str(FONTS/"Hiragino Sans GB.ttc"), 16*S, index=2)
    l, t, r, b = d.textbbox((0, 0), "元 / 秒", font=fs)
    d.text((round(118*S-(l+r)/2), round(84*S-(t+b)/2)), "元 / 秒", INK, font=fs)
    stroke(GOLD, 1.2, 62, 102, 174, 102)
    stroke(GREY, 1.0, 62, 136, 62, 290)
    for label, y, value, col in (("480p", 160, 0.11, RED), ("1080p", 246, 0.57, INK)):
        d.text((round(68*S), round((y-24)*S)), label, GREY, font=fs)
        box((62, y, 62 + max(value/0.57*106, 10), y + 20), col)
    fs2 = ImageFont.truetype(str(FONTS/"Hiragino Sans GB.ttc"), 14*S, index=0)
    l, t, r, b = d.textbbox((0, 0), "会员优惠价下限", font=fs2)
    d.text((round(118*S-(l+r)/2), round(308*S-(t+b)/2)), "会员优惠价下限", GREY, font=fs2)

    # 右侧：45 格标尺（每格 = 1 秒，9 × 5）。
    frame(GOLD, 1.4, 700, 52, 862, 332)
    box((696, 48, 858, 328), CREAM)
    l, t, r, b = d.textbbox((0, 0), "45 格 = 45 秒", font=fs)
    d.text((round(777*S-(l+r)/2), round(80*S-(t+b)/2)), "45 格 = 45 秒", INK, font=fs)
    stroke(GOLD, 1.2, 722, 98, 834, 98)
    cw, ch, gx, gy = 12.6, 17, 3.2, 4.6
    x0 = 777 - (9*cw + 8*gx)/2
    y0 = 118.5
    assert 9 * 5 == 45
    for i in range(45):
        col, row = i % 9, i // 9
        x = x0 + col*(cw+gx)
        y = y0 + row*(ch+gy)
        box((x, y, x + cw, y + ch), RED if i == 44 else INK)
    l, t, r, b = d.textbbox((0, 0), "每格 1 秒", font=fs2)
    d.text((round(777*S-(l+r)/2), round(304*S-(t+b)/2)), "每格 1 秒", GREY, font=fs2)

    # 中央票签和题字，完整收在方形转发图（x 259—642）内。
    box((245, 0, 655, 383), PAPER)
    for left, right, y0_, y1_, weight in [(268, 632, 12, 370, 1.9), (273, 627, 17, 365, .7)]:
        c = 15
        stroke(INK, weight, left+c, y0_, right-c, y0_, right, y0_+c, right, y1_-c,
               right-c, y1_, left+c, y1_, left, y1_-c, left, y0_+c, left+c, y0_)
    for x in (280, 620):
        for y in (24, 358):
            shape(RED, x-4, y, x, y-4, x+4, y, x, y+4)

    def title(txt, x, y, size, color, stroke_px=0, sans=False):
        name = "Hiragino Sans GB.ttc" if sans else "Supplemental/Songti.ttc"
        f = ImageFont.truetype(str(FONTS/name), size*S, index=2 if sans else 0)
        sw = round(stroke_px*S)
        l, t, r, b = d.textbbox((0, 0), txt, font=f, stroke_width=sw)
        xy = (round(x*S-(l+r)/2), round(y*S-(t+b)/2))
        assert 266*S < xy[0]+l and xy[0]+r < 634*S, (txt, xy[0]+l, xy[0]+r)
        d.text(xy, txt, fill=color, font=f, stroke_width=sw)

    box((292, 45, 608, 88), RED)
    title("可灵 4.5 预览版 · 会员价", 450, 66, 21, PAPER, sans=True)
    title("480p 低至", 450, 126, 30, INK, .2, sans=True)
    title("0.11 元/秒", 450, 190, 64, RED, .5)
    title("1080p 0.57 元/秒", 450, 252, 36, INK, .3)
    for i in [-1, 1]:
        stroke(GOLD, 1.6, 450+149*i, 286, 450+103*i, 286)
        stroke(GOLD, .8, 450+139*i, 290, 450+109*i, 290)
    title("45 秒直出 · 新增样片模式", 450, 322, 24, INK, .2, sans=True)
    return im.resize((900, 383), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    art = print_cover()
    art.save(DEST, optimize=True)
    with Image.open(DEST) as check:
        assert check.size == (900, 383) and check.tobytes() == art.tobytes()
    print(DEST.name, DEST.stat().st_size)
