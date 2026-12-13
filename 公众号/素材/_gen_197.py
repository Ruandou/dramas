"""Render the 100k pool breakdown graphic for article 197."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


WIDTH, HEIGHT = 1080, 1180
PAPER = "#F1EEE6"
INK = "#1C2A2F"
DEEP = "#17333A"
ACCENT = "#B55237"
MUTED = "#667176"
RULE = "#D5CABA"
BAND = "#E7DAC7"

HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
NOTO = Path("/usr/share/fonts/opentype/noto")
OUTPUT = Path(__file__).with_name("197_图1_100万怎么分_1080.png")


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
    draw.text((58, 46), "100万怎么分", font=font(68, title=True), fill=PAPER, anchor="lt")
    draw.text((62, 152), "首届飞兔兔杯 · 35+1个奖项（税前）", font=font(30), fill="#D9C4AD", anchor="lt")

    rows = [
        ("35 个", "单元级推荐", "每个 2.5 万，合计 87.5 万"),
        ("1 个", "组委会特别推荐", "从单元推荐中选出，12.5 万"),
        ("36 个", "奖项合计", "35 个单元 + 1 个特别 = 100 万"),
    ]
    top = 300
    for index, (number, line1, line2) in enumerate(rows):
        draw.text((58, top), number, font=font(70, bold=True), fill=ACCENT, anchor="lt")
        draw.text((410, top + 4), line1, font=font(35, bold=True), fill=INK, anchor="lt")
        draw.text((410, top + 58), line2, font=font(27), fill=MUTED, anchor="lt")
        if index < len(rows) - 1:
            draw.line((58, top + 138, 1022, top + 138), fill=RULE, width=2)
        top += 162

    draw.rectangle((58, 856, 1022, 1008), fill=BAND)
    draw.text((84, 878), "用免费token：版权共有，商业收益 70/30", font=font(29, bold=True), fill=INK, anchor="lt")
    draw.text((84, 934), "不用：版权归你，主办方有全球非独占免费使用权", font=font(24), fill=INK, anchor="lt")

    draw.text((60, 1044), "来源：中国青年报 2026-12-11 公告", font=font(23), fill=MUTED, anchor="lt")
    draw.text((60, 1082), "一人短剧厂牌整理", font=font(23), fill=MUTED, anchor="lt")

    image.save(OUTPUT, optimize=True)


if __name__ == "__main__":
    main()
