from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


WIDTH, HEIGHT = 1080, 1350
PAPER = "#F3EFE6"
INK = "#1E2A30"
DEEP = "#18262D"
ACCENT = "#A84730"
TEAL = "#2F6F6A"
MUTED = "#59676A"
RULE = "#D5CABC"
LABEL = "#D8C5AF"
GRID = "#33454B"
SOFT = "#E7A78F"
HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
OUTPUT = Path(__file__).with_name("174_图1_Seedance官方单价_1080.png")
COVER = Path(__file__).with_name("封面_174_火山引擎点名_900x383.png")

ROWS = (("480p", 0.67), ("720p", 1.51), ("1080p", 3.74), ("4K", 6.03))


def font(size, *, title=False, bold=False):
    if title and SONGTI.is_file():
        return ImageFont.truetype(str(SONGTI), size, index=0)
    return ImageFont.truetype(str(HIRAGINO), size, index=2 if bold else 0)


def text(draw, xy, value, size, color, *, bounds, title=False, bold=False, anchor="lt"):
    face = font(size, title=title, bold=bold)
    box = draw.textbbox(xy, value, font=face, anchor=anchor)
    left, top, right, bottom = bounds
    assert left <= box[0] <= box[2] <= right, (value, box, bounds)
    assert top <= box[1] <= box[3] <= bottom, (value, box, bounds)
    draw.text(xy, value, font=face, fill=color, anchor=anchor)


def main():
    image = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(image)
    full = (0, 0, WIDTH, HEIGHT)
    draw.rectangle((0, 0, WIDTH, 220), fill=DEEP)
    draw.rectangle((0, 0, WIDTH, 7), fill=ACCENT)
    text(draw, (64, 32), "一人短剧厂牌 · 行业观察", 24, LABEL, bounds=full)
    text(draw, (1016, 34), "2026.12.04", 24, LABEL, bounds=full, anchor="rt")
    text(draw, (64, 84), "Seedance 2.5 官方单价", 58, PAPER, bounds=full, title=True)
    text(draw, (64, 166), "输入不含视频 · 16:9 · 输出 5 秒估算", 30, LABEL, bounds=full)

    text(draw, (64, 256), "折合单价（元/秒）", 36, TEAL, bounds=full, bold=True)
    top = 330
    for index, (label, price) in enumerate(ROWS):
        y = top + index * 90
        length = price / 6.03 * 700
        color = ACCENT if label == "1080p" else TEAL
        text(draw, (64, y + 2), label, 30, INK, bounds=full)
        draw.rounded_rectangle((210, y, 210 + length, y + 40), radius=12, fill=color)
        text(draw, (1016, y), f"{price:.2f}", 34, color, bounds=full, anchor="rt",
             bold=label == "1080p")

    draw.line((64, 695, 1016, 695), fill=RULE, width=2)
    text(draw, (64, 721), "80 分钟一次生成（按官方单价复算）", 34, TEAL, bounds=full, bold=True)
    draw.line((540, 786, 540, 1010), fill=RULE, width=2)
    left = (64, 786, 516, 1020)
    right = (574, 786, 1016, 1020)
    text(draw, (64, 792), "1080p", 30, INK, bounds=left)
    text(draw, (64, 843), "约 1.8 万元", 62, ACCENT, bounds=left, title=True)
    text(draw, (64, 934), "4800 秒 × 3.74 元/秒", 26, INK, bounds=left)
    text(draw, (64, 974), "未计返工，非本文实测", 26, MUTED, bounds=left)
    text(draw, (574, 792), "720p", 30, INK, bounds=right)
    text(draw, (574, 843), "约 7248 元", 62, ACCENT, bounds=right, title=True)
    text(draw, (574, 934), "4800 秒 × 1.51 元/秒", 26, INK, bounds=right)
    text(draw, (574, 974), "1080p 约为 720p 的 2.5 倍", 26, MUTED, bounds=right)

    draw.rectangle((0, 1054, WIDTH, HEIGHT), fill=DEEP)
    text(draw, (64, 1090), "3.74 元/秒只对这一格成立", 40, PAPER, bounds=full)
    text(draw, (64, 1156), "含输入视频、720p 单价不同，竖屏只能当参考", 34, PAPER, bounds=full)
    text(draw, (64, 1236), "数据：火山方舟模型价格页 2026-12-04 读取", 24, LABEL, bounds=full)
    text(draw, (64, 1284), "准确用量以 usage.completion_tokens 为准", 24, LABEL, bounds=full)

    cover = Image.new("RGB", (900, 383), DEEP)
    cd = ImageDraw.Draw(cover)
    cd.rectangle((0, 0, 900, 6), fill=ACCENT)
    for index, y in enumerate((104, 162, 220)):
        cd.rounded_rectangle((60, y, 190, y + 40), radius=6, outline=GRID, width=2)
        cd.line((125, y + 40, 125, y + 58), fill=GRID, width=2)
    for index, y in enumerate((112, 160, 208, 256)):
        length = (60, 110, 150, 162)[index]
        cd.rounded_rectangle((690, y, 690 + length, y + 22), radius=6, fill=GRID)
    safe = (259, 0, 641, 383)
    text(cd, (450, 27), "一人短剧厂牌 · 行业观察", 19, LABEL, bounds=safe, anchor="mt")
    text(cd, (450, 73), "火山引擎点名", 56, PAPER, bounds=safe, title=True, anchor="mt")
    text(cd, (450, 153), "5家转售公司", 43, SOFT, bounds=safe, title=True, anchor="mt")
    cd.line((330, 219, 570, 219), fill=ACCENT, width=2)
    text(cd, (450, 238), "官方渠道唯一合法途径", 24, PAPER, bounds=safe, anchor="mt")
    text(cd, (450, 291), "3.74元/秒有官方口径", 22, LABEL, bounds=safe, anchor="mt")
    text(cd, (450, 344), "2026.12.04", 18, LABEL, bounds=safe, anchor="mt")

    image.save(OUTPUT, optimize=True)
    cover.save(COVER, optimize=True)
    assert Image.open(OUTPUT).size == (1080, 1350)
    assert Image.open(COVER).size == (900, 383)
    print(f"saved {OUTPUT.name} {image.size}; all text bounds passed")
    print(f"saved {COVER.name} {cover.size}; all cover text inside central 382px")


if __name__ == "__main__":
    main()
