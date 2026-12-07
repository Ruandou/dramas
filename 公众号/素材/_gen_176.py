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
OUTPUT = Path(__file__).with_name("176_图1_产线三段_1080.png")
COVER = Path(__file__).with_name("封面_176_可灵长片_900x383.png")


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


def arrow(draw, cx, top, bottom):
    mid = (top + bottom) // 2
    draw.line((cx, top, cx, bottom - 10), fill=ACCENT, width=3)
    draw.polygon(
        ((cx - 9, bottom - 16), (cx + 9, bottom - 16), (cx, bottom)),
        fill=ACCENT,
    )


def main():
    image = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(image)
    full = (0, 0, WIDTH, HEIGHT)
    draw.rectangle((0, 0, WIDTH, 230), fill=DEEP)
    draw.rectangle((0, 0, WIDTH, 7), fill=ACCENT)
    text(draw, (64, 32), "一人短剧厂牌 · 产线拆解", 24, LABEL, bounds=full)
    text(draw, (1016, 34), "2026.12.05", 24, LABEL, bounds=full, anchor="rt")
    text(draw, (64, 88), "一部 AI 长片的 19 个月", 58, PAPER, bounds=full, title=True)
    text(draw, (64, 170), "AI 主要替换了中期一段", 30, LABEL, bounds=full)

    draw.rounded_rectangle((64, 264, 1016, 444), radius=14, outline=RULE, width=2)
    text(draw, (88, 284), "前期 · 传统工序", 28, INK, bounds=full, bold=True)
    text(draw, (992, 284), "开发 6 个月", 34, ACCENT, bounds=full, anchor="rt", bold=True)
    text(draw, (88, 334), "概念设计 · 手绘分镜 · 三维 Layout", 24, MUTED, bounds=full)
    text(draw, (88, 378), "重场戏分镜由导演亲自画；多人调度先做三维预演", 22, MUTED, bounds=full)

    arrow(draw, 540, 452, 490)

    draw.rounded_rectangle((64, 498, 1016, 706), radius=14, fill=DEEP, outline=ACCENT, width=3)
    text(draw, (88, 518), "中期 · AI 参与", 28, PAPER, bounds=full, bold=True)
    text(draw, (992, 522), "可灵 3.0 / 4.0 系列", 22, SOFT, bounds=full, anchor="rt")
    text(draw, (88, 568), "图片生成 · 视频生成 · 筛选与返工", 24, PAPER, bounds=full)
    text(draw, (88, 612), "2300 多个分镜 → 10 万+ 生成镜头", 24, SOFT, bounds=full)
    text(draw, (88, 658), "成片镜头数与生成采用比例，片方未披露", 21, LABEL, bounds=full)

    arrow(draw, 540, 714, 752)

    draw.rounded_rectangle((64, 760, 1016, 940), radius=14, outline=RULE, width=2)
    text(draw, (88, 780), "后期 · 传统工序", 28, INK, bounds=full, bold=True)
    text(draw, (992, 780), "专业团队", 26, MUTED, bounds=full, anchor="rt", bold=True)
    text(draw, (88, 830), "超分 · 剪辑 · 合成 · 调色", 24, MUTED, bounds=full)
    text(draw, (88, 874), "配音、配乐、音效由专业团队完成", 22, MUTED, bounds=full)

    draw.rectangle((0, 986, WIDTH, 1234), fill=DEEP)
    text(draw, (64, 1014), "19 个月 = 剧本开发 6 + 视频制作 13", 34, PAPER, bounds=full, bold=True)
    text(draw, (1016, 1022), "团队 100 余人，核心数十人", 24, LABEL, bounds=full, anchor="rt")
    text(draw, (64, 1076), "10 万+ 是生成量，不是成片量", 30, SOFT, bounds=full, bold=True)
    text(draw, (64, 1132), "与「月产 200 部」不是同一条产线（见本号 175）", 24, LABEL, bounds=full)
    text(draw, (64, 1180), "口径：片方披露与受访者说法，本号未实测", 24, LABEL, bounds=full)

    text(draw, (64, 1256), "数据：每日经济新闻 2026-12-05；智东西 2026-12-04", 21, MUTED, bounds=full)
    text(draw, (64, 1296), "角色设计数两稿不一（150 余 / 100 多），未统一", 21, MUTED, bounds=full)

    cover = Image.new("RGB", (900, 383), DEEP)
    cd = ImageDraw.Draw(cover)
    cd.rectangle((0, 0, 900, 6), fill=ACCENT)
    for y in (132, 190):
        cd.rounded_rectangle((60, y, 190, y + 40), radius=6, outline=GRID, width=2)
        cd.line((125, y + 40, 125, y + 58), fill=GRID, width=2)
    for index, y in enumerate((112, 160, 208, 256)):
        length = (60, 110, 150, 162)[index]
        cd.rounded_rectangle((690, y, 690 + length, y + 22), radius=6, fill=GRID)
    safe = (259, 0, 641, 383)
    text(cd, (450, 27), "一人短剧厂牌 · 产线拆解", 19, LABEL, bounds=safe, anchor="mt")
    text(cd, (450, 73), "10万生成镜头", 56, PAPER, bounds=safe, title=True, anchor="mt")
    text(cd, (450, 153), "磨了19个月", 43, SOFT, bounds=safe, title=True, anchor="mt")
    cd.line((330, 219, 570, 219), fill=ACCENT, width=2)
    text(cd, (450, 238), "AI 主要替换了中期一段", 24, PAPER, bounds=safe, anchor="mt")
    text(cd, (450, 291), "10万+ 是生成量，不是成片量", 20, LABEL, bounds=safe, anchor="mt")
    text(cd, (450, 344), "2026.12.05", 18, LABEL, bounds=safe, anchor="mt")

    image.save(OUTPUT, optimize=True)
    cover.save(COVER, optimize=True)
    assert Image.open(OUTPUT).size == (1080, 1350)
    assert Image.open(COVER).size == (900, 383)
    print(f"saved {OUTPUT.name} {image.size}; all text bounds passed")
    print(f"saved {COVER.name} {cover.size}; all cover text inside central 382px")


if __name__ == "__main__":
    main()
