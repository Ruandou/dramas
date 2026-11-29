"""Render the 900x383 cover for article 154."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


WIDTH, HEIGHT = 900, 383
TOP = (42, 29, 24)
BOTTOM = (59, 42, 34)
CREAM = (245, 235, 220)
ACCENT = (182, 90, 53)
LABEL = (217, 190, 157)
MUTED = (166, 140, 117)

HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
NOTO = Path("/usr/share/fonts/opentype/noto")
OUTPUT = Path(__file__).with_name("封面_154_救女之后_20261129_900x383.png")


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
    for radius in (128, 210, 292):
        ring_draw.ellipse(
            (450 - radius, 188 - radius, 450 + radius, 188 + radius),
            outline=(182, 90, 53, 28), width=2,
        )
    image = Image.alpha_composite(image.convert("RGBA"), ring).convert("RGB")
    draw = ImageDraw.Draw(image)

    draw.text((450, 58), "《天地男儿》第 4–6 集", font=font(18), fill=LABEL, anchor="mm")
    draw.text((450, 132), "救女之后", font=font(52, bold=True), fill=CREAM, anchor="mm")
    draw.text((450, 198), "古臻父母又死了", font=font(46, bold=True), fill=ACCENT, anchor="mm")
    draw.line((385, 238, 515, 238), fill=ACCENT, width=2)
    draw.text((450, 286), "每次改命，换一个人付账", font=font(20), fill=MUTED, anchor="mm")
    draw.text((450, 340), "按官方分集剧情拆结构", font=font(17), fill=LABEL, anchor="mm")

    image.save(OUTPUT, optimize=True)


if __name__ == "__main__":
    main()
