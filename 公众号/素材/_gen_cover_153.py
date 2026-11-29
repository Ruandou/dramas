"""Render the 900x383 cover for article 153 (local fallback)."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


WIDTH, HEIGHT = 900, 383
TOP = (24, 44, 43)
BOTTOM = (39, 70, 67)
AMBER = (201, 138, 62)
CREAM = (240, 238, 230)
LABEL = (217, 199, 169)
MUTED = (160, 181, 176)

HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
NOTO = Path("/usr/share/fonts/opentype/noto")
OUTPUT = Path(__file__).with_name("封面_153_异步记忆_20261129_900x383.png")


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

    frame = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    frame_draw = ImageDraw.Draw(frame)
    for radius in (126, 206, 286):
        frame_draw.ellipse(
            (450 - radius, 150 - radius, 450 + radius, 150 + radius),
            outline=(201, 138, 62, 30), width=2,
        )
    image = Image.alpha_composite(image.convert("RGBA"), frame).convert("RGB")
    draw = ImageDraw.Draw(image)

    draw.text((450, 62), "Agentic LongLive · 论文解读", font=font(18), fill=LABEL, anchor="mm")
    draw.text((450, 140), "AI长剧总变脸", font=font(50, bold=True), fill=CREAM, anchor="mm")
    draw.line((385, 180, 515, 180), fill=AMBER, width=2)
    draw.text((450, 216), "论文把记忆挪出生成回路", font=font(26), fill=AMBER, anchor="mm")
    draw.text(
        (450, 278), "状态 38.2→64.5　主角 44.1→89.0",
        font=font(17), fill=MUTED, anchor="mm",
    )
    draw.text((450, 336), "H100 上只多花约 1% 生成时间", font=font(18, bold=True), fill=LABEL, anchor="mm")

    image.save(OUTPUT, optimize=True)


if __name__ == "__main__":
    main()
