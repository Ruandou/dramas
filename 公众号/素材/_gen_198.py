"""Render article 198 from the two weekly reports published on 12/2 and 12/10."""

from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
RELEASES = (9151, 5392)
PLAYS = (1238.8, 1237)  # 亿次
PERIODS = ("11月23日—11月29日", "11月30日—12月6日")
DROP = RELEASES[0] - RELEASES[1]

INK = "#12203F"
SLATE = "#485875"
PALE = "#D5DEEE"
PAPER = "#F5F8FE"
BLUE = "#184CD0"
RUST = "#C04320"
APRICOT = "#FFAD72"
SKY = "#82C5FF"


@lru_cache(None)
def font(size, bold):
    mac_font = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
    if mac_font.exists():
        return ImageFont.truetype(str(mac_font), size, index=2 if bold else 0)
    weight = "Bold" if bold else "Regular"
    return ImageFont.truetype(
        f"/usr/share/fonts/opentype/noto/NotoSansCJK-{weight}.ttc", size, index=2
    )


def label(draw, x, y, text, size, color=INK, *, bold=False, anchor="lt", bounds=(64, 1016)):
    face = font(size, bold)
    left, _, right, _ = draw.textbbox((x, y), text, font=face, anchor=anchor)
    assert bounds[0] <= left and right <= bounds[1], (text, left, right)
    draw.text((x, y), text, font=face, fill=color, anchor=anchor)


def compare(draw, top, heading, values, unit, color):
    change = (values[1] / values[0] - 1) * 100
    label(draw, 64, top, heading, 53, bold=True)
    label(draw, 1014, top, f"约 {change:.2f}%", 51, color, bold=True, anchor="rt")
    for index, (date, value) in enumerate(zip(PERIODS, values)):
        y = top + 105 + 137 * index
        label(draw, 64, y, date, 38, SLATE)
        label(draw, 1013, y - 6, f"{value:,} {unit}", 45, bold=True, anchor="rt")
        # Each pair starts at zero. The first week fills its own reference width.
        end = 64 + round(950 * value / values[0])
        draw.rectangle((64, y + 62, end - 1, y + 100), fill=PALE if index == 0 else color)


def body():
    image = Image.new("RGB", (1080, 1350), PAPER)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 1079, 239), fill=INK)
    label(draw, 64, 53, "2026 年  /  抖音集团端原生 AI 短剧", 36, SKY, bold=True)
    label(draw, 64, 125, f"上新少了 {DROP:,} 部，播放几乎持平", 58, "white", bold=True)
    compare(draw, 309, "新增剧目", RELEASES, "部", RUST)
    draw.line((64, 707, 1015, 707), fill="#BDC9DA", width=2)
    compare(draw, 764, "周播放增量", PLAYS, "亿次", BLUE)
    draw.line((64, 1160, 1015, 1160), fill="#BDC9DA", width=2)
    label(draw, 64, 1200, "每组以首周为基准。周播放增量包含此前上线的剧。", 34, SLATE)
    label(draw, 64, 1268, "据短剧自习室 12 月 2 日、10 日周报复算（流媒体网）", 32, SLATE)
    return image


def cover():
    image = Image.new("RGB", (900, 383), INK)
    draw = ImageDraw.Draw(image)
    for left, values, accent in ((59, RELEASES, APRICOT), (688, PLAYS, SKY)):
        for i, value in enumerate(values):
            x = left + 85 * i
            height = round(191 * value / values[0])
            draw.rectangle((x, 292 - height, x + 65, 291), fill=accent if i else "#4B638F")
        draw.line((left - 12, 307, left + 163, 307), fill="#8193B3", width=2)

    center = (270, 630)
    label(draw, 450, 61, "AI短剧上新", 48, "white", bold=True, anchor="mt", bounds=center)
    label(draw, 450, 140, f"少{DROP}部", 73, APRICOT, bold=True, anchor="mt", bounds=center)
    label(draw, 450, 259, "周播放几乎持平", 43, SKY, bold=True, anchor="mt", bounds=center)
    return image


if __name__ == "__main__":
    assert DROP == 3759
    assert round(100 * (RELEASES[1] / RELEASES[0] - 1), 2) == -41.08
    assert round(100 * (PLAYS[1] / PLAYS[0] - 1), 2) == -0.15
    graphic = body()
    banner = cover()
    graphic.save(ROOT / "198_图1_上新与播放_1080.png", optimize=True)
    banner.save(ROOT / "封面_198_上新与播放_900x383.png", optimize=True)
