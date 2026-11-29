"""Render the Beijing microdrama report figures for article 152."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


WIDTH, HEIGHT = 1080, 1180
PAPER = "#F6F1E7"
INK = "#22272B"
DEEP = "#243A45"
MUTED = "#5C6A70"
ACCENT = "#D9A05B"
RULE = "#C9BFB1"

HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
NOTO = Path("/usr/share/fonts/opentype/noto")
OUTPUT = Path(__file__).with_name("152_图1_北京三个数_1080.png")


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

    draw.rectangle((0, 0, WIDTH, 252), fill=DEEP)
    draw.text((58, 58), "报告里的三个数", font=font(76, title=True), fill=PAPER, anchor="lt")
    draw.text((62, 166), "口径不同，不能相加", font=font(36), fill="#E8D3B4", anchor="lt")

    rows = [
        ("700 亿元", "2026 年北京市场规模", "报告预估，不是已经到账的产值", ACCENT),
        ("六成左右", "2025 年北京产值占全国", "年增速 74.2%；6 月报告 585.7 亿元", DEEP),
        ("90% 以上", "AI 微短剧占全国上线量", "2026 年前三季度，全国 49 万部", DEEP),
    ]
    top = 302
    for index, (number, label, note, color) in enumerate(rows):
        draw.text((58, top), number, font=font(82, bold=True), fill=color, anchor="lt")
        draw.text((60, top + 100), label, font=font(40), fill=INK, anchor="lt")
        draw.text((60, top + 156), note, font=font(31), fill=MUTED, anchor="lt")
        if index < len(rows) - 1:
            draw.line((58, top + 218, 1022, top + 218), fill=RULE, width=2)
        top += 248

    draw.rectangle((58, 1006, 1022, 1100), fill="#EBDCC6")
    draw.text((82, 1022), "精品入选：6 部（五个一批）", font=font(31, bold=True), fill=INK, anchor="lt")
    draw.text((82, 1062), "11 部（Q2 优秀网络视听，占全国 28%）", font=font(31, bold=True), fill=INK, anchor="lt")

    draw.text(
        (60, 1120), "来源：北京市微短剧产业发展报告（2026-11-26）",
        font=font(27), fill=MUTED, anchor="lt",
    )
    draw.text(
        (60, 1152), "北京日报 11-27 ｜ 北京市广电局 06-25 ｜ 一人短剧厂牌整理",
        font=font(24), fill=MUTED, anchor="lt",
    )

    image.save(OUTPUT, optimize=True)


if __name__ == "__main__":
    main()
