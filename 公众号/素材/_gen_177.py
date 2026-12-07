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
OUTPUT = Path(__file__).with_name("177_图1_八个一清单_1080.png")
COVER = Path(__file__).with_name("封面_177_江苏八个一_900x383.png")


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
    text(draw, (64, 32), "一人短剧厂牌 · 政策拆解", 24, LABEL, bounds=full)
    text(draw, (1016, 34), "2026.12.07", 24, LABEL, bounds=full, anchor="rt")
    text(draw, (64, 88), "八个一拆成三张清单", 58, PAPER, bounds=full, title=True)
    text(draw, (64, 170), "钱是什么钱，资源谁能用，入口在哪", 30, LABEL, bounds=full)

    draw.rounded_rectangle((64, 264, 1016, 520), radius=14, outline=RULE, width=2)
    text(draw, (88, 284), "钱 · 三种性质", 28, INK, bounds=full, bold=True)
    rows = (
        ("50 亿 · 紫金基金", "股权投资", "首期 20 亿 · 三级国有资本 · 投早投小"),
        ("中国银行 · 文旅创意贷", "银行贷款", "纯信用、知识产权质押等融资模式"),
        ("100 万 · 最高奖励", "比赛奖金", "黑客松挑战赛组委会特别大奖"),
    )
    for index, (main, tag, sub) in enumerate(rows):
        y = 340 + index * 62
        text(draw, (88, y), main, 26, INK, bounds=full, bold=True)
        text(draw, (992, y), tag, 24, ACCENT, bounds=full, anchor="rt", bold=True)
        text(draw, (88, y + 28), sub, 21, MUTED, bounds=full)

    arrow(draw, 540, 528, 562)

    draw.rounded_rectangle((64, 566, 1016, 960), radius=14, outline=RULE, width=2)
    text(draw, (88, 586), "资源 · 六个资源项", 28, INK, bounds=full, bold=True)
    cells = (
        (88, 648, "47 家词元工厂", "规模化、低成本词元供给"),
        (560, 648, "20 项模型工具", "开放范围两稿不一，待细则"),
        (88, 748, "18 项数据集", "文物 · 古籍 · 非遗 · IP 等"),
        (560, 748, "20 家培训中心", "校园、社区、产业园"),
        (88, 848, "10 个重点实验室", "多模态视听、非遗活化等"),
        (560, 848, "10 个产业集聚区", "南京、无锡、常州、苏州、南通"),
    )
    for x, y, main, sub in cells:
        text(draw, (x, y), main, 30, INK, bounds=full, bold=True)
        text(draw, (x, y + 36), sub, 21, MUTED, bounds=full)

    arrow(draw, 540, 968, 1002)

    draw.rectangle((0, 1006, WIDTH, 1256), fill=DEEP)
    text(draw, (64, 1032), "能直接报名的，只有比赛", 32, PAPER, bounds=full, bold=True)
    text(draw, (64, 1082), "征集 2026.12.05 — 2027.03.31 · 紫金奖·AIGC 创意大赛", 24, SOFT, bounds=full)
    text(draw, (64, 1126), "50 亿是基金：投企业股权，不是发补贴", 24, LABEL, bounds=full)
    text(draw, (64, 1170), "短剧无专项条款：恐龙园资产、红果展播、短剧公寓", 22, LABEL, bounds=full)
    text(draw, (64, 1212), "工具开放范围两稿不一：全体创作者 / 大赛创作者优先", 22, LABEL, bounds=full)

    text(draw, (64, 1272), "数据：新华日报·交汇点 2026-12-05；扬子晚报 2026-12-06", 21, MUTED, bounds=full)
    text(draw, (64, 1310), "口径：官方发布与媒体转述（凤凰网江苏 / 剧短短），本号未实测", 21, MUTED, bounds=full)

    cover = Image.new("RGB", (900, 383), DEEP)
    cd = ImageDraw.Draw(cover)
    cd.rectangle((0, 0, 900, 6), fill=ACCENT)
    for x in (64, 136):
        for y in (128, 200):
            cd.rounded_rectangle((x, y, x + 52, y + 52), radius=8, outline=GRID, width=2)
    for index, y in enumerate((118, 166, 214, 262)):
        length = (70, 110, 150, 184)[index]
        cd.rounded_rectangle((690, y, 690 + length, y + 22), radius=6, fill=GRID)
    safe = (259, 0, 641, 383)
    text(cd, (450, 27), "一人短剧厂牌 · 政策拆解", 19, LABEL, bounds=safe, anchor="mt")
    text(cd, (450, 73), "50亿是基金", 56, PAPER, bounds=safe, title=True, anchor="mt")
    text(cd, (450, 153), "100万要比赛", 43, SOFT, bounds=safe, title=True, anchor="mt")
    cd.line((330, 219, 570, 219), fill=ACCENT, width=2)
    text(cd, (450, 238), "江苏「八个一」：钱、资源、入口", 24, PAPER, bounds=safe, anchor="mt")
    text(cd, (450, 291), "工具开放范围两稿不一", 20, LABEL, bounds=safe, anchor="mt")
    text(cd, (450, 344), "2026.12.07", 18, LABEL, bounds=safe, anchor="mt")

    image.save(OUTPUT, optimize=True)
    cover.save(COVER, optimize=True)
    assert Image.open(OUTPUT).size == (1080, 1350)
    assert Image.open(COVER).size == (900, 383)
    print(f"saved {OUTPUT.name} {image.size}; all text bounds passed")
    print(f"saved {COVER.name} {cover.size}; all cover text inside central 382px")


if __name__ == "__main__":
    main()
