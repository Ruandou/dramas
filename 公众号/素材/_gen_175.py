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
OUTPUT = Path(__file__).with_name("175_图1_四种产能对照_1080.png")
COVER = Path(__file__).with_name("封面_175_月产200部_900x383.png")

CARDS = (
    ("巨豹互娱（横店）", "约 200 人，300 多人裁到", "月产 200 部", "约 1 万元/部 · 算力 4000—6000 元", "出海以 TikTok 独家为主"),
    ("云间漫剧（长春）", "300 余人，平均二十多岁", "月产三四百部", "单部成本未披露", "部、集、短片未拆"),
    ("苏靖洋（NOVA，个人）", "1 人，剪辑靠女友帮忙", "4 个月 1 部", "仅披露演员费约 5 万元", "不到 200 分钟一季；见本号 170"),
    ("巨日禄（工具层）", "200 人，不产剧", "600 元起充", "无会员套餐 · 自称复购 80% 以上", "起充是筛客，不是单部成本"),
)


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
    text(draw, (64, 32), "一人短剧厂牌 · 产能对照", 24, LABEL, bounds=full)
    text(draw, (1016, 34), "2026.12.05", 24, LABEL, bounds=full, anchor="rt")
    text(draw, (64, 88), "四种 AI 剧产能", 58, PAPER, bounds=full, title=True)
    text(draw, (64, 170), "一种「部」，四个口径", 30, LABEL, bounds=full)

    for index, (name, sub, output, cost, note) in enumerate(CARDS):
        y = 272 + index * 164
        draw.rounded_rectangle((64, y, 1016, y + 148), radius=14, outline=RULE, width=2)
        text(draw, (88, y + 18), name, 30, INK, bounds=full, bold=True)
        text(draw, (88, y + 64), sub, 22, MUTED, bounds=full)
        text(draw, (88, y + 106), note, 20, MUTED, bounds=full)
        text(draw, (992, y + 16), output, 30, ACCENT, bounds=full, anchor="rt", bold=True)
        text(draw, (992, y + 64), cost, 21, INK, bounds=full, anchor="rt")

    draw.rectangle((0, 950, WIDTH, 1216), fill=DEEP)
    text(draw, (64, 982), "把 1 万元拆开：算力 4000—6000 元", 34, PAPER, bounds=full, bold=True)
    text(draw, (64, 1046), "占 40%—60%；按 200 部/月，月算力支出 80—120 万元", 28, PAPER, bounds=full)
    text(draw, (64, 1102), "本号按单方口径乘法推算，人工、投流、版权未计", 24, LABEL, bounds=full)
    text(draw, (64, 1152), "「部」未拆（成片/单集/短片），四行不可横比", 24, SOFT, bounds=full, bold=True)

    text(draw, (64, 1244), "数据：第一财经 12-04、中新社 12-05、澎湃 12-04；NOVA 见本号 170", 21, MUTED, bounds=full)
    text(draw, (64, 1284), "复算为量级参考，非三家实测账单", 21, MUTED, bounds=full)

    cover = Image.new("RGB", (900, 383), DEEP)
    cd = ImageDraw.Draw(cover)
    cd.rectangle((0, 0, 900, 6), fill=ACCENT)
    for y in (104, 162, 220):
        cd.rounded_rectangle((60, y, 190, y + 40), radius=6, outline=GRID, width=2)
        cd.line((125, y + 40, 125, y + 58), fill=GRID, width=2)
    for index, y in enumerate((112, 160, 208, 256)):
        length = (60, 110, 150, 162)[index]
        cd.rounded_rectangle((690, y, 690 + length, y + 22), radius=6, fill=GRID)
    safe = (259, 0, 641, 383)
    text(cd, (450, 27), "一人短剧厂牌 · 行业观察", 19, LABEL, bounds=safe, anchor="mt")
    text(cd, (450, 73), "月产200部", 56, PAPER, bounds=safe, title=True, anchor="mt")
    text(cd, (450, 153), "和一个人四个月", 43, SOFT, bounds=safe, title=True, anchor="mt")
    cd.line((330, 219, 570, 219), fill=ACCENT, width=2)
    text(cd, (450, 238), "AI 短剧的产能账", 24, PAPER, bounds=safe, anchor="mt")
    text(cd, (450, 291), "口径未拆，不可横比", 22, LABEL, bounds=safe, anchor="mt")
    text(cd, (450, 344), "2026.12.05", 18, LABEL, bounds=safe, anchor="mt")

    image.save(OUTPUT, optimize=True)
    cover.save(COVER, optimize=True)
    assert Image.open(OUTPUT).size == (1080, 1350)
    assert Image.open(COVER).size == (900, 383)
    print(f"saved {OUTPUT.name} {image.size}; all text bounds passed")
    print(f"saved {COVER.name} {cover.size}; all cover text inside central 382px")


if __name__ == "__main__":
    main()
