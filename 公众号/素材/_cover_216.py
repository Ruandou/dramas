"""216｜张江青创营。左侧基地、目标与接单广场数字，右侧张江杯徽章，中间票签排题字。"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DEST = Path(__file__).resolve().with_name("封面_216_张江_900x383.png")
FONTS = Path("/System/Library/Fonts")
S = 4
INK, DEEP, JADE, TEAL = "#113F41", "#072E32", "#39746D", "#235553"
GOLD, PAPER, RED, RUST = "#DAB275", "#F9F2E1", "#B53421", "#E15436"


def print_cover():
    im = Image.new("RGB", (900 * S, 383 * S), INK)
    d = ImageDraw.Draw(im)

    def sc(xy):
        return tuple(round(v * S) for v in xy)

    def box(c, x, y, x1, y1, radius=0):
        d.rounded_rectangle(sc((x, y, x1, y1)), round(radius * S), fill=c)

    def line(c, w, *xy):
        d.line(sc(xy), c, width=round(w * S), joint="curve")

    def dot(c, x, y, r):
        d.ellipse(sc((x - r, y - r, x + r, y + r)), fill=c)

    def sans(txt, cx, cy, size, c, weight=2, anchor="mm"):
        f = ImageFont.truetype(str(FONTS / "Hiragino Sans GB.ttc"), round(size * S), index=weight)
        d.text(sc((cx, cy)), txt, c, font=f, anchor=anchor)

    # 左：三行数字。
    sans("张江青创营 · 12-19", 138, 70, 16, GOLD)
    items = ["已入驻 18 家企业", "3 年目标 1000 家 OPC", "接单广场 2.4 万家需求"]
    for i, label in enumerate(items):
        y = 122 + i * 44
        box(GOLD, 42, y - 15, 66, y + 9, 4)
        sans(str(i + 1), 54, y - 3, 14, INK)
        sans(label, 78, y - 3, 14, PAPER, anchor="lm")
    sans("浦东国际人才港论坛 AIGC 分论坛", 138, 292, 12, PAPER, weight=0)
    sans("科技日报 / 上观新闻 · 12-20", 138, 326, 13, GOLD, weight=0)
    for x, y, r in ((30, 62, 4), (240, 48, 3), (30, 352, 3)):
        dot(GOLD, x, y, r)

    # 右：张江杯。
    sans("张江杯 · 12-19", 760, 78, 17, GOLD)
    dot(GOLD, 760, 158, 42)
    dot(INK, 760, 158, 36)
    sans("45", 760, 146, 20, GOLD)
    sans("部入围", 760, 172, 13, GOLD)
    sans("10 部获奖", 760, 232, 16, PAPER)
    sans("一等奖《太空电梯》", 760, 262, 16, GOLD)
    sans("品牌化项目最高 500 万元", 760, 302, 12, PAPER, weight=0)
    sans("接单广场：四方共拓（上观）", 760, 330, 11, GOLD, weight=0)
    for x, y, r in ((654, 52, 4), (888, 60, 3), (888, 348, 3)):
        dot(GOLD, x, y, r)

    # 中央票签。
    box(PAPER, 259, 0, 642, 383)
    for x in (259, 642):
        for y in range(11, 383, 18):
            dot(INK, x, y, 4)
    for y in (19, 364):
        line(INK, 2, 277, y, 624, y)
        line(GOLD, 1.25, 277, y + (4 if y == 19 else -4), 624, y + (4 if y == 19 else -4))

    def title(txt, cx, cy, size, c, sans_=False, stroke=0):
        path = FONTS / ("Hiragino Sans GB.ttc" if sans_ else "Supplemental/Songti.ttc")
        font = ImageFont.truetype(str(path), round(size * S), index=2 if sans_ else 0)
        sw = round(stroke * S)
        l, t, r, b = d.textbbox((0, 0), txt, font=font, stroke_width=sw)
        x, y = round(cx * S - (l + r) / 2), round(cy * S - (t + b) / 2)
        assert 275 * S < x + l and x + r < 626 * S and 24 * S < y + t and y + b < 359 * S, (txt, x + l, x + r, y + t, y + b)
        d.text((x, y), txt, font=font, fill=c, stroke_width=sw)

    box(RED, 366, 42, 534, 82, 4)
    title("张江青创营", 450, 62, 20, PAPER, sans_=True)
    title("张江AIGC短剧基地", 450, 132, 34, RED, stroke=.5)
    title("3年培育1000家OPC", 450, 186, 34, RED, stroke=.5)
    for i in (-1, 1):
        line(GOLD, 1.75, 450 + i * 22, 228, 450 + i * 104, 228)
        dot(GOLD, 450 + i * 122, 228, 3.5)
    title("已入驻 18 家 · 注册资本 1.4 亿元", 450, 268, 19, INK, sans_=True)
    title("接单广场 · 张江杯 45 部入围 10 部获奖", 450, 316, 16, INK, sans_=True)

    return im.resize((900, 383), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    art = print_cover()
    art.save(DEST, optimize=True)
    with Image.open(DEST) as check:
        assert check.size == (900, 383) and check.tobytes() == art.tobytes()
    print(DEST.name, DEST.stat().st_size)
