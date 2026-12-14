"""201｜Seedance 发布与 API 时间线。离线生成正文图及转发封面。"""
from datetime import date
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
FIGURE = ROOT / "201_图1_两次发布_1080.png"
COVER = ROOT / "封面_201_Seedance新版_900x383.png"
INK, MUTED, LINE = "#121F3D", "#465776", "#C1CCDC"
BLUE, SKY = "#193AB1", "#C5DCFF"
PAPER, WHITE, YELLOW = "#F8F9F5", "#FFFFFF", "#FCE17D"
GOLD = "#885000"

# 字节跳动 Seed 的 7/31 发布文、澎湃 8/7 API 上线报道。
RELEASE, API = date(2026, 7, 31), date(2026, 8, 7)
# IT之家在 11/12 发布报道中写的是 11/15 预告。11/16 为本号第 107 篇查文档日期。
FLASH_RELEASE, ANNOUNCED, CHECKED = (date(2026, 11, d) for d in (12, 15, 16))


@lru_cache(None)
def face(px, weight):
    en = {"heavy": 8, "en": 0}
    if weight in en:
        return ImageFont.truetype("/System/Library/Fonts/Avenir Next.ttc", px, index=en[weight])
    return ImageFont.truetype("/System/Library/Fonts/Hiragino Sans GB.ttc", px,
                              index=2 if weight == "bold" else 0)


def label(d, x, y, line, size, color=INK, weight="bold", anchor="lt", bounds=(50, 1030)):
    font = face(size, weight)
    x0, y0, x1, y1 = d.textbbox((x, y), line, font=font, anchor=anchor)
    assert bounds[0] <= x0 < x1 <= bounds[1] and 0 <= y0 < y1 <= d.im.size[1], (line, x0, y0, x1, y1)
    d.text((x, y), line, fill=color, font=font, anchor=anchor)


def event(d, day, y, title, *, note=None, planned=False):
    tone = GOLD if planned else INK
    label(d, 251, y, f"{day.month}月{day.day}日", 40, tone, anchor="rm")
    d.ellipse((280, y-16, 312, y+16), fill=PAPER if planned else BLUE,
              outline=GOLD if planned else BLUE, width=6)
    label(d, 351, y, title, 46, tone, anchor="lm")
    if note:
        label(d, 352, y+65, note, 36, MUTED, "regular", "lm")


def chart():
    img = Image.new("RGB", (1080, 1350), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 1079, 235), fill=BLUE)
    label(d, 59, 47, "Seedance", 58, WHITE, "heavy")
    label(d, 1016, 54, "2026 年  /  两次发布回看", 36, SKY, anchor="rt")
    label(d, 57, 133, "模型发布后，接口何时能用？", 68, WHITE)

    label(d, 61, 286, "Seedance 2.5", 59, INK, "en")
    d.rounded_rectangle((765, 275, 1018, 351), 14, fill=YELLOW)
    gap = (API - RELEASE).days
    label(d, 891, 313, f"相隔 {gap} 天", 43, INK, anchor="mm", bounds=(775, 1008))
    d.line((296, 432, 296, 590), fill=BLUE, width=6)
    event(d, RELEASE, 432, "模型发布", note="即梦等平台陆续上线")
    event(d, API, 590, "火山引擎 API 正式上线")
    d.line((61, 670, 1018, 670), fill=LINE, width=3)

    label(d, 61, 715, "Seedance 2.5 Flash", 59, INK, "en")
    for y in range(856, 1084, 22):
        d.line((296, y, 296, y+11), fill=MUTED, width=5)
    event(d, FLASH_RELEASE, 856, "模型发布")
    event(d, ANNOUNCED, 970, "预告的 API 上线日", planned=True)
    event(d, CHECKED, 1084, "本号查到文档已注明开放", note="实际首次开放日期未核定")

    d.line((61, 1212, 1018, 1212), fill=LINE, width=3)
    label(d, 61, 1242, "据字节跳动 Seed、澎湃新闻、IT之家报道", 33, MUTED, "regular")
    label(d, 61, 1294, "及本号 11 月 16 日查阅火山方舟文档的记录绘制", 33, MUTED, "regular")
    return img


def cover():
    # 两侧分别为日历和时钟。正中 383×383 裁切范围 x=259..641。
    canvas = Image.new("RGB", (1800, 766), BLUE)
    d = ImageDraw.Draw(canvas)
    for i in range(3):
        d.rounded_rectangle((42+i*27, 248-i*22, 366+i*27, 542-i*22), 35,
                            fill=(("#3555CA", "#7096F5", WHITE)[i]))
    d.rounded_rectangle((96, 204, 420, 278), 28, fill=SKY)
    d.rectangle((96, 248, 420, 278), fill=SKY)
    for x in (177, 339):
        d.rounded_rectangle((x-13, 166, x+13, 235), 13, fill=INK)
    d.polygon(((216, 319), (216, 451), (330, 385)), fill=BLUE)
    d.ellipse((1376, 195, 1714, 533), fill="#4262CB")
    d.ellipse((1396, 176, 1734, 514), fill=YELLOW)
    for x, y in ((1565, 212), (1565, 478), (1432, 345), (1698, 345)):
        d.ellipse((x-9, y-9, x+9, y+9), fill=INK)
    d.line((1565, 252, 1565, 345, 1631, 395), fill=INK, width=21)
    d.ellipse((1545, 325, 1585, 365), fill=INK)
    d.rounded_rectangle((798, 101, 1002, 213), 20, fill=YELLOW)
    d.line((603, 157, 752, 157), fill=SKY, width=4)
    d.line((1048, 157, 1197, 157), fill=SKY, width=4)
    text_zone = (544, 1256)
    label(d, 900, 157, "新版", 76, INK, anchor="mm", bounds=text_zone)
    label(d, 900, 280, "Seedance", 132, WHITE, "heavy", "mt", text_zone)
    label(d, 917, 485, "哪天能用？", 128, WHITE, "bold", "mt", text_zone)
    return canvas.resize((900, 383), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    assert (API - RELEASE).days == 7 and FLASH_RELEASE < ANNOUNCED < CHECKED
    for fn, dest, size in ((chart, FIGURE, (1080, 1350)), (cover, COVER, (900, 383))):
        art = fn()
        art.save(dest, optimize=True)
        with Image.open(dest) as saved:
            assert saved.size == size and saved.tobytes() == art.tobytes()
        print(dest.name, size, dest.stat().st_size)
