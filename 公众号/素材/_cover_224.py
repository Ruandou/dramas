"""224 | 报纸头版风格封面（900×383，1:1 居中裁切 [259,0,642,383]）。"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
DEST = BASE / "封面_224_AIPPI典型案_900x383.png"
FONTS = Path("/System/Library/Fonts")
S = 4
PAPER = "#F5EFE0"
INK = "#1B1D1A"
RED = "#B53421"
MUTED = "#6E6656"
HAIR = "#B9AE96"


def print_cover():
    im = Image.new("RGB", (900 * S, 383 * S), PAPER)
    d = ImageDraw.Draw(im)

    def sc(xy):
        return tuple(round(v * S) for v in xy)

    def box(c, x, y, x1, y1):
        d.rectangle(sc((x, y, x1, y1)), fill=c)

    def line(c, w, x1, y1, x2, y2):
        d.line(sc((x1, y1, x2, y2)), fill=c, width=max(1, round(w * S)))

    def frame(c, w, x, y, x1, y1):
        line(c, w, x, y, x1, y)
        line(c, w, x, y1, x1, y1)
        line(c, w, x, y, x, y1)
        line(c, w, x1, y, x1, y1)

    def text(txt, x, y, size, color=INK, kind="sans", weight=2, at="m", stroke=0):
        if kind == "song":
            font = ImageFont.truetype(str(FONTS / "Supplemental/Songti.ttc"), round(size * S), index=0)
        else:
            font = ImageFont.truetype(str(FONTS / "Hiragino Sans GB.ttc"), round(size * S), index=weight)
        sw = round(stroke * S)
        l, t, r, b = d.textbbox((0, 0), txt, font=font, stroke_width=sw)
        px = round(x * S - {"l": l, "m": (l + r) / 2, "r": r}[at])
        py = round(y * S - (t + b) / 2)
        d.text((px, py), txt, color, font=font, stroke_width=sw)
        return (px + l) / S, (px + r) / S, (py + t) / S, (py + b) / S

    # 双线报框
    frame("#141613", 1.6, 14, 12, 886, 371)
    frame("#141613", 0.6, 19.5, 17.5, 880.5, 365.5)

    # 报头
    text("2026.12.24", 40, 43, 10.5, MUTED, weight=0, at="l")
    text("微短剧 · 版权", 860, 43, 10.5, MUTED, weight=0, at="r")
    bl, br, _, _ = text("一人短剧厂牌", 450, 43, 27, INK, kind="song", stroke=0.6)
    assert 356 < bl and br < 544, (bl, br)
    for x in (352, 548):
        box(RED, x - 2.5, 43 - 2.5, x + 2.5, 43 + 2.5)
    line(INK, 1.4, 36, 63, 864, 63)
    line(INK, 0.6, 36, 67, 864, 67)

    # 竖栏线
    line(INK, 0.7, 251.5, 82, 251.5, 348)
    line(INK, 0.7, 648.5, 82, 648.5, 348)

    # 左栏：判例
    text("01 / 判例", 40, 98, 12, RED, weight=2, at="l")
    line(INK, 0.6, 40, 112, 234, 112)
    for i, (num, label) in enumerate([
        ("36万", "AI二创《甄嬛传》· 一审"),
        ("30万", "短剧改网文《阮阮》· 终审"),
        ("LoRA", "不构成作品 · 相似仍侵权"),
    ]):
        top = 132 + i * 66
        text(num, 40, top, 35, INK, kind="song", stroke=0.3, at="l")
        xl, xr, _, _ = text(label, 40, top + 28, 11.5, MUTED, weight=0, at="l")
        assert xr < 247, (label, xr)
        if i < 2:
            line(HAIR, 0.6, 40, top + 49, 234, top + 49)
    text("案读 · 4 件涉短剧与 AI 案", 40, 330, 10, MUTED, weight=0, at="l")

    # 中栏：头条（1:1 裁切安全区 281 < xl and xr < 619）
    xl, xr, _, _ = text("案读 · AIPPI 2026 版权典型案", 450, 104, 13, RED, weight=2)
    assert 281 < xl and xr < 619, (xl, xr)
    xl, xr, _, _ = text("甄嬛传AI二创赔36万", 450, 156, 35, INK, kind="song", stroke=0.45)
    assert 281 < xl and xr < 619, (xl, xr)
    xl, xr, _, _ = text("短剧改小说赔30万", 450, 207, 37, INK, kind="song", stroke=0.45)
    assert 281 < xl and xr < 619, (xl, xr)
    # 花饰线
    line(INK, 1.0, 402, 240, 438, 240)
    line(INK, 1.0, 462, 240, 498, 240)
    d.polygon(sc((450, 235.5, 454.5, 240, 450, 244.5, 445.5, 240)), fill=RED)
    xl, xr, _, _ = text("换名加支线仍侵权 · 商用二创越线", 450, 263, 15, INK, weight=2)
    assert 281 < xl and xr < 619, (xl, xr)
    xl, xr, _, _ = text("据知产财经网 · 12月22日发布", 450, 299, 10.5, MUTED, weight=0)
    assert 281 < xl and xr < 619, (xl, xr)

    # 右栏：划界
    text("02 / 划界", 656, 98, 12, RED, weight=2, at="l")
    line(INK, 0.6, 656, 112, 860, 112)
    for i, s in enumerate([
        "12-22 为发布日，非宣判日",
        "二创片单仅限非商业用途",
        "AI 是工具，未授权才踩线",
        "承制、MCN、接手方都担责",
        "LoRA 案摘要未写判赔额",
    ]):
        yy = 132 + i * 28
        box(RED, 659, yy - 3, 665, yy + 3)
        xl, xr, _, _ = text(s, 674, yy, 12, INK, weight=0, at="l")
        assert xr < 860, (s, xr)

    # 旋转红印章
    st = Image.new("RGBA", (90 * S, 90 * S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    c = 45

    def ring(r, w, color):
        sd.ellipse(sc((c - r, c - r, c + r, c + r)), outline=color, width=round(w * S))

    ring(33, 1.9, RED)
    ring(28.5, 0.7, RED)
    f1 = ImageFont.truetype(str(FONTS / "Supplemental/Songti.ttc"), round(18 * S), index=0)
    sd.text(sc((c, c - 4)), "案读", fill=RED, font=f1, anchor="mm")
    f2 = ImageFont.truetype(str(FONTS / "Hiragino Sans GB.ttc"), round(8.5 * S), index=0)
    sd.text(sc((c, c + 18)), "12·24", fill=RED, font=f2, anchor="mm")
    st = st.rotate(-8, resample=Image.Resampling.BICUBIC)
    im.paste(st, (round((788 - 45) * S), round((316 - 45) * S)), st)

    return im.resize((900, 383), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    art = print_cover()
    art.save(DEST, optimize=True)
    with Image.open(DEST) as check:
        assert check.size == (900, 383) and check.tobytes() == art.tobytes()
    print(DEST.name, DEST.stat().st_size)
