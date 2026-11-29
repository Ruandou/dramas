"""Render the AI feature-film rework cost graphic for article 155."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


WIDTH, HEIGHT = 1080, 1120
PAPER = "#F3EEE6"
INK = "#241F1B"
DEEP = "#2A211C"
ACCENT = "#B4472F"
MUTED = "#6E5B4E"
RULE = "#D3C1B2"

HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
NOTO = Path("/usr/share/fonts/opentype/noto")
OUTPUT = Path(__file__).with_name("155_图1_返工账_1080.png")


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

    draw.rectangle((0, 0, WIDTH, 248), fill=DEEP)
    draw.text((58, 50), "AI长片的钱，花在返工上", font=font(70, title=True), fill=PAPER, anchor="lt")
    draw.text((62, 156), "《三星堆：未来往事》", font=font(33), fill="#D8BFA8", anchor="lt")

    rows = [
        ("2.5 年", "制作周期"),
        ("5 次", "大改，全部推翻重来"),
        ("100+ 次", "小改"),
        ("千万级", "投资"),
    ]
    top = 292
    for index, (number, label) in enumerate(rows):
        draw.text((58, top), number, font=font(78, bold=True), fill=ACCENT, anchor="lt")
        draw.text((440, top + 22), label, font=font(36), fill=INK, anchor="lt")
        if index < len(rows) - 1:
            draw.line((58, top + 145, 1022, top + 145), fill=RULE, width=2)
        top += 165

    draw.rectangle((58, 890, 1022, 996), fill="#EAD9C9")
    draw.text((84, 912), "模型一个月迭代两次，", font=font(32, bold=True), fill=INK, anchor="lt")
    draw.text((84, 958), "片子做完已落后三个月", font=font(32, bold=True), fill=INK, anchor="lt")

    draw.text((60, 1018), "片长按 100 分钟粗算，约 10 万元/分钟", font=font(25), fill=MUTED, anchor="lt")
    draw.text((60, 1054), "来源：新京报 / 财联社 / 上观 / 钛媒体 ｜ 一人短剧厂牌整理", font=font(23), fill=MUTED, anchor="lt")

    image.save(OUTPUT, optimize=True)


if __name__ == "__main__":
    main()
