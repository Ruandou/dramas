from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 900, 383
DEEP = "#18262D"
ACCENT = "#A84730"
PAPER = "#F3EFE6"
LABEL = "#D8C5AF"
GRID = "#33454B"
ACCENT_SOFT = "#E7A78F"
HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
COVER = Path(__file__).with_name("封面_173_上海拟扶持_900x383.png")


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
    cover = Image.new("RGB", (WIDTH, HEIGHT), DEEP)
    cd = ImageDraw.Draw(cover)

    cd.rectangle((0, 0, WIDTH, 6), fill=ACCENT)

    # 左侧：公示文件（叠页 + 行线 + 红印章点）
    for dx, dy in ((0, 0), (13, 12), (26, 24)):
        cd.rounded_rectangle((46 + dx, 83 + dy, 195 + dx, 277 + dy), radius=5,
                             outline=GRID, width=2)
    cd.rectangle((93, 133, 187, 139), fill=GRID)
    for y in (163, 187, 211):
        cd.line((93, y, 177, y), fill=GRID, width=2)
    cd.ellipse((158, 232, 178, 252), outline=ACCENT, width=3)
    cd.ellipse((165, 239, 171, 245), fill=ACCENT)

    # 右侧：7 类项目数条形（3/1/11/4/3/1/3，最长一条标红）
    counts = [3, 1, 11, 4, 3, 1, 3]
    x0, y0, step, max_len = 690, 96, 27, 160
    for i, c in enumerate(counts):
        y = y0 + i * step
        length = max(8, round(c / max(counts) * max_len))
        color = ACCENT if c == max(counts) else GRID
        cd.rounded_rectangle((x0, y, x0 + length, y + 12), radius=6, fill=color)

    safe = (259, 0, 641, 383)
    text(cd, (450, 24), "一人短剧厂牌 · 政策观察", 19, LABEL, bounds=safe, anchor="mt")
    text(cd, (450, 60), "上海微短剧", 46, PAPER, bounds=safe, title=True, anchor="mt")
    text(cd, (450, 118), "拟扶持名单", 46, PAPER, bounds=safe, title=True, anchor="mt")
    text(cd, (450, 188), "26项 · 7类", 40, ACCENT_SOFT, bounds=safe, title=True, anchor="mt")
    cd.line((330, 246, 570, 246), fill=ACCENT, width=2)
    text(cd, (450, 258), "厂牌、资产库、培训也在列", 24, PAPER, bounds=safe, anchor="mt")
    text(cd, (450, 300), "官方公示 · 拟支持非已拨款", 21, LABEL, bounds=safe, anchor="mt")
    text(cd, (450, 340), "2026.12.04", 18, LABEL, bounds=safe, anchor="mt")

    cover.save(COVER, optimize=True)
    assert Image.open(COVER).size == (900, 383)
    print(f"saved {COVER.name} {cover.size}; all cover text inside central 382px")


if __name__ == "__main__":
    main()
