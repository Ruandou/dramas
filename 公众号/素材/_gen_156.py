"""Render the Steam interactive-film data graphic for article 156."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


WIDTH, HEIGHT = 1080, 1180
PAPER = "#F2EEE5"
INK = "#1F2A30"
DEEP = "#1D2B33"
ACCENT = "#B84E32"
MUTED = "#667077"
RULE = "#D4C9BA"
BAND = "#E6D8C6"

HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
NOTO = Path("/usr/share/fonts/opentype/noto")
OUTPUT = Path(__file__).with_name("156_图1_四个数_1080.png")


def font(size, *, title=False, bold=False):
    if title and SONGTI.is_file():
        return ImageFont.truetype(str(SONGTI), size, index=0)
    if HIRAGINO.is_file():
        return ImageFont.truetype(str(HIRAGINO), size, index=2 if bold else 0)
    family = "Serif" if title else "Sans"
    weight = "Bold" if title or bold else "Regular"
    return ImageFont.truetype(str(NOTO / f"Noto{family}CJK-{weight}.ttc"), size, index=2)


def main():
    image = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(image)

    draw.rectangle((0, 0, WIDTH, 236), fill=DEEP)
    draw.text((58, 46), "四个数，先别连成一句话", font=font(62, title=True), fill=PAPER, anchor="lt")
    draw.text((62, 150), "Steam 互动影游 · 2026 年前 11 个月", font=font(31), fill="#D9C4AD", anchor="lt")

    rows = [
        ("313 款", "今年前 11 月发行", "DataEye 不完全统计，同比 +21.7%"),
        ("1099 个", "Steam FMV 标签匹配", "截至 11-17，不是今年发行量"),
        ("600 万套", "《盛世天下》全系列", "含 Steam、移动端、WeGame 等"),
        ("166 万套", "同一系列在 Steam", "DataEye 统计，约 94 万 + 72 万"),
    ]
    top = 286
    for index, (number, line1, line2) in enumerate(rows):
        draw.text((58, top), number, font=font(66, bold=True), fill=ACCENT, anchor="lt")
        draw.text((410, top + 6), line1, font=font(33, bold=True), fill=INK, anchor="lt")
        draw.text((410, top + 56), line2, font=font(25), fill=MUTED, anchor="lt")
        if index < len(rows) - 1:
            draw.line((58, top + 128, 1022, top + 128), fill=RULE, width=2)
        top += 150

    draw.rectangle((58, 900, 1022, 1042), fill=BAND)
    draw.text((84, 922), "600 万 ÷ 166 万 ≈ 3.6 倍", font=font(40, bold=True), fill=INK, anchor="lt")
    draw.text((84, 986), "两个数不同日期，3.6 倍只看量级", font=font(31), fill=INK, anchor="lt")

    draw.text((60, 1074), "来源：界面新闻/DataEye 2026-11-25；600 万套另有官方 9-21 公布", font=font(23), fill=MUTED, anchor="lt")
    draw.text((60, 1112), "一人短剧厂牌整理", font=font(23), fill=MUTED, anchor="lt")

    image.save(OUTPUT, optimize=True)


if __name__ == "__main__":
    main()
