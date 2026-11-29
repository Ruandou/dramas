"""Render the branded-drama deliverables graphic for article 151."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


WIDTH, HEIGHT = 1080, 1120
PAPER = "#FFF5E5"
INK = "#35221D"
WINE = "#60271F"
MUTED = "#6E4E42"
ACCENT = "#F8DFC2"
RULE = "#CDB197"

HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
NOTO = Path("/usr/share/fonts/opentype/noto")
OUTPUT = Path(__file__).with_name("151_图1_品牌短剧交付_1080.png")


def font(size, *, title=False, bold=False):
    if title and SONGTI.is_file():
        return ImageFont.truetype(str(SONGTI), size, index=0)
    if HIRAGINO.is_file():
        return ImageFont.truetype(str(HIRAGINO), size, index=2 if bold else 0)
    family = "Serif" if title else "Sans"
    weight = "Bold" if title or bold else "Regular"
    return ImageFont.truetype(str(NOTO / f"Noto{family}CJK-{weight}.ttc"), size, index=2)


def draw_row(draw, *, top, labels, items):
    draw.line((61, top, 1019, top), fill=RULE, width=2)
    for index, label in enumerate(labels):
        draw.text((61, top + 50 + 54 * index), label, font=font(46, bold=True), fill=WINE, anchor="lt")
    for index, item in enumerate(items):
        draw.text((423, top + 49 + 61 * index), item, font=font(42), fill=INK, anchor="lt")


def main():
    image = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(image)

    draw.rectangle((0, 0, WIDTH, 277), fill=WINE)
    draw.text((59, 65), "品牌短剧怎么列交付", font=font(83, title=True), fill=PAPER, anchor="lt")
    draw.text((64, 177), "报价讨论示意", font=font(38), fill=ACCENT, anchor="lt")

    draw.text((61, 322), "合作方式", font=font(35, bold=True), fill=MUTED, anchor="lt")
    draw.text((423, 322), "写进交付单", font=font(35, bold=True), fill=MUTED, anchor="lt")
    draw_row(
        draw, top=382, labels=("片中广告",),
        items=("约定广告播放位置", "写明次数与渠道"),
    )
    draw_row(
        draw, top=557, labels=("剧情植入",),
        items=("约定产品在哪场戏", "另列要交的重剪版本"),
    )
    draw_row(
        draw, top=732, labels=("品牌定制", "或共创 IP"),
        items=("列剧本、正片和宣发素材", "播出与后续使用权另谈"),
    )
    draw.line((61, 917, 1019, 917), fill=RULE, width=2)

    draw.text((61, 958), "一人短剧厂牌整理", font=font(33, bold=True), fill=WINE, anchor="lt")
    draw.text(
        (61, 1016), "参考 BULLET Microdrama 访谈（2026-11-27）",
        font=font(31), fill=MUTED, anchor="lt",
    )

    image.save(OUTPUT, optimize=True)


if __name__ == "__main__":
    main()
