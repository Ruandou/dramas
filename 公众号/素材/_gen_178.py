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
OUTPUT = Path(__file__).with_name("178_图1_72小时产线_1080.png")
COVER = Path(__file__).with_name("封面_178_一人产线_900x383.png")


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

    draw.rectangle((0, 0, WIDTH, 230), fill=DEEP)
    draw.rectangle((0, 0, WIDTH, 7), fill=ACCENT)
    text(draw, (64, 32), "一人短剧厂牌 · 产线拆解", 24, LABEL, bounds=full)
    text(draw, (1016, 34), "2026.12.07", 24, LABEL, bounds=full, anchor="rt")
    text(draw, (64, 88), "一个人的 72 小时", 58, PAPER, bounds=full, title=True)
    text(draw, (64, 170), "三天一更 · 每更 12—13 分钟 · 平台再拆成短片", 28, LABEL, bounds=full)

    draw.rounded_rectangle((64, 258, 1016, 660), radius=14, outline=RULE, width=2)
    text(draw, (88, 278), "72 小时排产", 28, INK, bounds=full, bold=True)

    text(draw, (88, 330), "D1—D2", 26, ACCENT, bounds=full, bold=True)
    text(draw, (220, 322), "剧本 · 分镜 · 素材生成", 30, INK, bounds=full, bold=True)
    text(
        draw,
        (220, 368),
        "每镜 20—30 秒：顺利 1 条，不顺 2—3 条，朝堂/战争戏 4—5 遍",
        21,
        MUTED,
        bounds=full,
    )
    draw.line((88, 404, 992, 404), fill=RULE, width=2)

    text(draw, (88, 424), "D3", 26, ACCENT, bounds=full, bold=True)
    text(draw, (220, 416), "剪辑 · 配音 · 配乐 · 逐段升分辨率", 30, INK, bounds=full, bold=True)
    text(draw, (220, 462), "一天后期；声音用词按宋代语境逐段核对", 21, MUTED, bounds=full)
    draw.line((88, 498, 992, 498), fill=RULE, width=2)

    text(draw, (88, 520), "产出", 22, ACCENT, bounds=full, bold=True)
    text(draw, (160, 514), "12—13 分钟成片，平台拆成短片播出", 26, INK, bounds=full, bold=True)
    text(draw, (160, 552), "第一季 103 集 / 总时长 170+ 分钟（大皖）", 21, MUTED, bounds=full)
    text(
        draw,
        (88, 606),
        "三天一更：任何一环拖住，更新时间就得往后推",
        22,
        MUTED,
        bounds=full,
    )

    draw.rounded_rectangle((64, 684, 1016, 996), radius=14, outline=RULE, width=2)
    text(draw, (88, 704), "六道工序", 28, INK, bounds=full, bold=True)
    text(draw, (992, 710), "从设定图到语境核对", 21, MUTED, bounds=full, anchor="rt")

    cells = (
        (88, 758, "01", "角色设定图", "面部特写 + 三视图，明确身高五官"),
        (564, 758, "02", "多光源", "窗光 / 烛火，烛火设 1—2 个光源"),
        (88, 844, "03", "白描微表情", "「嘴巴张了张、嘴唇微动但没有出声，眉头微皱」"),
        (564, 844, "04", "抽卡选片", "顺利 1 条；朝堂/战争戏 4—5 遍"),
        (88, 930, "05", "服化道", "每角色至少 3 套，主角十几套"),
        (564, 930, "06", "语境核对", "声音用词按宋代逐段核"),
    )
    for x, y, index, main, sub in cells:
        text(draw, (x, y), index, 22, ACCENT, bounds=full, bold=True)
        text(draw, (x + 44, y - 2), main, 24, INK, bounds=full, bold=True)
        text(draw, (x + 44, y + 32), sub, 17 if index == "03" else 20, MUTED, bounds=full)

    draw.rectangle((0, 1016, WIDTH, 1252), fill=DEEP)
    text(draw, (64, 1040), "数字口径", 22, LABEL, bounds=full)
    text(draw, (64, 1074), "8 亿播放", 48, PAPER, bounds=full, bold=True)
    text(draw, (64, 1142), "红果 7.5 亿 + 抖音超 3000 万；热度 5500 万", 22, LABEL, bounds=full)
    text(draw, (64, 1180), "103 集 / 170+ 分钟（第一季）· 1 人全流程", 22, LABEL, bounds=full)
    text(draw, (64, 1218), "成本未披露；「还没到分成的时候」", 22, SOFT, bounds=full)

    text(draw, (64, 1268), "数据：大皖新闻 2026-12-04；扬子晚报 2026-12-06 · 本号未实测", 20, MUTED, bounds=full)
    text(
        draw,
        (64, 1302),
        "口径：受访者 / 平台页；8 亿 = 红果 7.5 亿 + 抖音超 3000 万，其余平台未单列",
        19,
        MUTED,
        bounds=full,
    )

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
    text(cd, (450, 27), "一人短剧厂牌 · 产线拆解", 19, LABEL, bounds=safe, anchor="mt")
    text(cd, (450, 60), "一个人", 64, PAPER, bounds=safe, title=True, anchor="mt")
    text(cd, (450, 136), "8 亿播放", 64, SOFT, bounds=safe, title=True, anchor="mt")
    cd.line((330, 222, 570, 222), fill=ACCENT, width=2)
    text(cd, (450, 240), "三天一更 · 美术老师的手搓产线", 23, PAPER, bounds=safe, anchor="mt")
    text(cd, (450, 344), "2026.12.07", 18, LABEL, bounds=safe, anchor="mt")

    image.save(OUTPUT, optimize=True)
    cover.save(COVER, optimize=True)
    assert Image.open(OUTPUT).size == (1080, 1350)
    assert Image.open(COVER).size == (900, 383)
    print(f"saved {OUTPUT.name} {image.size}; all text bounds passed")
    print(f"saved {COVER.name} {cover.size}; all cover text inside central 382px")


if __name__ == "__main__":
    main()
