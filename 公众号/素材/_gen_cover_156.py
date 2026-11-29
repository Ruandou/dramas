"""Render the 900x383 cover for article 156."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


WIDTH, HEIGHT = 900, 383
TOP = (27, 39, 46)
BOTTOM = (42, 56, 63)
CREAM = (242, 236, 226)
ACCENT = (190, 82, 52)
LABEL = (211, 190, 166)
MUTED = (158, 166, 168)

HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
NOTO = Path("/usr/share/fonts/opentype/noto")
OUTPUT = Path(__file__).with_name("封面_156_三个数_20261129_900x383.png")


def font(size, *, title=False, bold=False):
    if title and SONGTI.is_file():
        return ImageFont.truetype(str(SONGTI), size, index=0)
    if HIRAGINO.is_file():
        return ImageFont.truetype(str(HIRAGINO), size, index=2 if bold else 0)
    family = "Serif" if title else "Sans"
    weight = "Bold" if title or bold else "Regular"
    return ImageFont.truetype(str(NOTO / f"Noto{family}CJK-{weight}.ttc"), size, index=2)


def main():
    image = Image.new("RGB", (WIDTH, HEIGHT), TOP)
    draw = ImageDraw.Draw(image)
    for y in range(HEIGHT):
        ratio = y / (HEIGHT - 1)
        color = tuple(round(TOP[i] + (BOTTOM[i] - TOP[i]) * ratio) for i in range(3))
        draw.line((0, y, WIDTH, y), fill=color)

    ring = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    ring_draw = ImageDraw.Draw(ring)
    for radius in (120, 196, 272):
        ring_draw.ellipse(
            (450 - radius, 188 - radius, 450 + radius, 188 + radius),
            outline=(190, 82, 52, 24), width=2,
        )
    image = Image.alpha_composite(image.convert("RGBA"), ring).convert("RGB")
    draw = ImageDraw.Draw(image)

    draw.text((450, 46), "Steam 互动影游 · 2026 前 11 月", font=font(17), fill=LABEL, anchor="mm")
    draw.text((450, 108), "313 款", font=font(58, bold=True), fill=ACCENT, anchor="mm")
    draw.text((450, 174), "600万套 ≠ Steam", font=font(38, bold=True), fill=CREAM, anchor="mm")
    draw.line((362, 212, 538, 212), fill=ACCENT, width=2)
    draw.text((450, 252), "全平台 600 万，Steam 166 万", font=font(21), fill=CREAM, anchor="mm")
    draw.text((450, 298), "三个口径，先别相加", font=font(19), fill=MUTED, anchor="mm")
    draw.text((450, 344), "DataEye 2026-11-25｜一人短剧厂牌", font=font(15), fill=LABEL, anchor="mm")

    image.save(OUTPUT, optimize=True)


if __name__ == "__main__":
    main()
