"""Render the 900x383 cover for article 152 (local fallback)."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


WIDTH, HEIGHT = 900, 383
TOP = (26, 44, 53)
BOTTOM = (42, 70, 82)
AMBER = (224, 167, 95)
CREAM = (244, 238, 226)
LABEL = (199, 179, 147)
MUTED = (159, 179, 175)

HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
NOTO = Path("/usr/share/fonts/opentype/noto")
OUTPUT = Path(__file__).with_name("封面_152_北京三个数_20261129_900x383.png")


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
    for radius in (150, 232, 314):
        ring_draw.ellipse(
            (450 - radius, 191 - radius, 450 + radius, 191 + radius),
            outline=(224, 167, 95, 30), width=2,
        )
    image = Image.alpha_composite(image.convert("RGBA"), ring).convert("RGB")
    draw = ImageDraw.Draw(image)

    draw.text((450, 62), "北京市微短剧产业发展报告", font=font(19), fill=LABEL, anchor="mm")
    draw.text((450, 142), "700 亿元", font=font(70, bold=True), fill=AMBER, anchor="mm")
    draw.line((390, 190, 510, 190), fill=(224, 167, 95), width=2)
    draw.text((450, 226), "是 2026 年市场预估", font=font(31), fill=CREAM, anchor="mm")
    draw.text(
        (450, 286), "六成是北京产值占比　九成是 AI 上线占比",
        font=font(17), fill=MUTED, anchor="mm",
    )
    draw.text((450, 342), "三个口径，不能相加", font=font(19, bold=True), fill=LABEL, anchor="mm")

    image.save(OUTPUT, optimize=True)


if __name__ == "__main__":
    main()
