"""Render the 900x383 cover for article 197."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


WIDTH, HEIGHT = 900, 383
TOP = (26, 51, 58)
BOTTOM = (38, 70, 76)
CREAM = (243, 237, 226)
ACCENT = (196, 91, 58)
LABEL = (214, 194, 170)
MUTED = (160, 172, 172)

HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
NOTO = Path("/usr/share/fonts/opentype/noto")
OUTPUT = Path(__file__).with_name("封面_197_35加1奖项_20261213_900x383.png")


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
    for radius in (118, 192, 266):
        ring_draw.ellipse(
            (450 - radius, 188 - radius, 450 + radius, 188 + radius),
            outline=(196, 91, 58, 24), width=2,
        )
    image = Image.alpha_composite(image.convert("RGBA"), ring).convert("RGB")
    draw = ImageDraw.Draw(image)

    draw.text((450, 44), "首届飞兔兔杯 · AI短剧扶持", font=font(17), fill=LABEL, anchor="mm")
    draw.text((450, 108), "100万", font=font(64, bold=True), fill=ACCENT, anchor="mm")
    draw.text((450, 172), "35+1个奖项", font=font(38, bold=True), fill=CREAM, anchor="mm")
    draw.line((372, 210, 528, 210), fill=ACCENT, width=2)
    draw.text((450, 248), "不是一笔一等奖", font=font(22), fill=CREAM, anchor="mm")
    draw.text((450, 292), "用免费token：版权共有", font=font(19), fill=MUTED, anchor="mm")
    draw.text((450, 342), "截止 2027-01-31", font=font(15), fill=LABEL, anchor="mm")

    image.save(OUTPUT, optimize=True)


if __name__ == "__main__":
    main()
