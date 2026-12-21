"""218｜公募投教。左侧基金公司做法，右侧热度与合规徽章，中间票签排题字。"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DEST = Path(__file__).resolve().with_name("封面_218_公募投教_900x383.png")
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

    # 左：基金公司做法三条。
    sans("公募基金 · 12-18", 138, 70, 16, GOLD)
    items = ["华夏：30集武侠投教剧", "易方达、天弘、永赢也做", "红果热度值超1800万"]
    for i, label in enumerate(items):
        y = 122 + i * 44
        box(GOLD, 42, y - 15, 66, y + 9, 4)
        sans(str(i + 1), 54, y - 3, 14, INK)
        sans(label, 78, y - 3, 14, PAPER, anchor="lm")
    sans("AI 投教短剧上线红果短剧 App", 138, 292, 12, PAPER, weight=0)
    sans("北京商报 / 中国证券报 / 中国基金报", 138, 326, 13, GOLD, weight=0)
    for x, y, r in ((30, 62, 4), (240, 48, 3), (30, 352, 3)):
        dot(GOLD, x, y, r)

    # 右：热度与合规徽章。
    sans("合规 · 12-20", 760, 78, 17, GOLD)
    dot(GOLD, 760, 158, 42)
    dot(INK, 760, 158, 36)
    sans("30 集", 760, 146, 20, GOLD)
    sans("约30分钟", 760, 172, 13, GOLD)
    sans("10 个误区单元 · 30 个剧情切片", 760, 232, 15, PAPER)
    sans("热度值 1696 万 → 超 1800 万", 760, 262, 15, GOLD)
    sans("每分钟 1000 元以上（某团队口径）", 760, 302, 12, PAPER, weight=0)
    sans("脚本经合规审核 · 剧中有风险提示", 760, 330, 11, GOLD, weight=0)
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
    title("公募 · 投教", 450, 62, 20, PAPER, sans_=True)
    title("公募基金拍AI短剧", 450, 132, 32, RED, stroke=.5)
    title("30集投教剧上线红果", 450, 186, 32, RED, stroke=.5)
    for i in (-1, 1):
        line(GOLD, 1.75, 450 + i * 22, 228, 450 + i * 104, 228)
        dot(GOLD, 450 + i * 122, 228, 3.5)
    title("华夏 · 易方达 · 天弘 · 永赢", 450, 268, 19, INK, sans_=True)
    title("红果热度值超 1800 万 · 非播放量", 450, 316, 16, INK, sans_=True)

    return im.resize((900, 383), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    art = print_cover()
    art.save(DEST, optimize=True)
    with Image.open(DEST) as check:
        assert check.size == (900, 383) and check.tobytes() == art.tobytes()
    print(DEST.name, DEST.stat().st_size)
