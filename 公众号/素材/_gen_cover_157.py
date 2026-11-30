"""Render the 900x383 cover for article 157."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


WIDTH, HEIGHT = 900, 383
TOP = (27, 39, 46)
BOTTOM = (42, 56, 63)
CREAM = (242, 236, 226)
ACCENT = (190, 82, 52)
LABEL = (211, 190, 166)
MUTED = (158, 166, 168)
WARM = (227, 164, 92)
FRAME = (110, 124, 128)
DARK = (49, 65, 74)

HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
NOTO = Path("/usr/share/fonts/opentype/noto")
OUTPUT = Path(__file__).with_name("封面_157_空楼与收购_20261130_900x383.png")


def font(size, *, title=False, bold=False):
    if title and SONGTI.is_file():
        return ImageFont.truetype(str(SONGTI), size, index=0)
    if HIRAGINO.is_file():
        return ImageFont.truetype(str(HIRAGINO), size, index=2 if bold else 0)
    family = "Serif" if title else "Sans"
    weight = "Bold" if title or bold else "Regular"
    return ImageFont.truetype(str(NOTO / f"Noto{family}CJK-{weight}.ttc"), size, index=2)


def draw_building(draw, x, y_top, *, warm):
    width, floor_h, floors = 120, 36, 7
    x1 = x + width
    y_bottom = y_top + floor_h * floors
    draw.rectangle((x, y_top, x1, y_bottom), fill=(36, 49, 57), outline=FRAME, width=2)
    draw.rectangle((x - 4, y_top - 4, x1 + 4, y_top), fill=FRAME)
    draw.line((x + width // 2, y_top - 22, x + width // 2, y_top - 4), fill=FRAME, width=2)
    draw.line((x + width // 2 - 9, y_top - 16, x + width // 2 + 9, y_top - 16), fill=FRAME, width=2)

    window_w, window_h = 40, 19
    window_xs = (x + 14, x + 66)
    for floor in range(floors):
        fy = y_top + floor * floor_h
        draw.line((x, fy, x1, fy), fill=FRAME, width=1)
        for w_index, wx in enumerate(window_xs):
            wy = fy + 9
            lit = warm or (floor, w_index) in {(0, 0), (3, 1)}
            if lit:
                draw.rectangle((wx, wy, wx + window_w, wy + window_h), fill=WARM)
                draw.line((wx + 4, wy + 5, wx + window_w - 4, wy + 5), fill=(240, 201, 140), width=1)
            else:
                draw.rectangle((wx, wy, wx + window_w, wy + window_h), fill=DARK, outline=(44, 59, 68), width=1)
                draw.line((wx + 5, wy + window_h - 5, wx + window_w - 5, wy + window_h - 5), fill=(58, 76, 85), width=1)

    draw.text((x + width // 2, y_bottom + 10), "2023" if warm else "2026.2", font=font(12), fill=LABEL if warm else MUTED, anchor="mt")


def main():
    image = Image.new("RGB", (WIDTH, HEIGHT), TOP)
    draw = ImageDraw.Draw(image)
    for y in range(HEIGHT):
        ratio = y / (HEIGHT - 1)
        color = tuple(round(TOP[i] + (BOTTOM[i] - TOP[i]) * ratio) for i in range(3))
        draw.line((0, y, WIDTH, y), fill=color)

    # Floor-line motif
    for y in range(62, 340, 38):
        draw.line((0, y, WIDTH, y), fill=(48, 63, 71), width=1)

    draw_building(draw, 30, 84, warm=True)
    draw_building(draw, 750, 84, warm=False)

    draw.text((450, 42), "横店 · 2026", font=font(17), fill=LABEL, anchor="mm")
    draw.text((450, 90), "一栋7层楼空了", font=font(54, title=True), fill=CREAM, anchor="mm")
    draw.line((382, 148, 518, 148), fill=ACCENT, width=3)
    draw.text((450, 182), "有人还在收购短剧公司", font=font(27), fill=CREAM, anchor="mm")
    draw.text((450, 226), "从一天十几组，到有时等不来一个组", font=font(18), fill=MUTED, anchor="mm")

    draw.text((450, 354), "一人短剧厂牌｜示意图", font=font(14), fill=LABEL, anchor="mm")
    draw.rectangle((0, 377, WIDTH, 383), fill=ACCENT)

    image.save(OUTPUT, optimize=True)

    check = ImageDraw.Draw(image)
    for text, f, limit in [
        ("一栋7层楼空了", font(54, title=True), 380),
        ("有人还在收购短剧公司", font(27), 380),
        ("从一天十几组，到有时等不来一个组", font(18), 380),
    ]:
        width = check.textlength(text, font=f)
        print(f"{width:7.1f} / {limit}  {text}")
        assert width <= limit, text


if __name__ == "__main__":
    main()
