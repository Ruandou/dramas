from datetime import date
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
HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
OUTPUT = Path(__file__).with_name("172_图1_治理传导链_1080.png")
COVER = Path(__file__).with_name("封面_172_红果500部_900x383.png")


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
    text(draw, (64, 84), "红果上新收紧", 58, PAPER, bounds=full, title=True)
    text(draw, (64, 166), "把时间与受访口径分开看", 30, LABEL, bounds=full)

    text(draw, (64, 256), "治理已经进入第二个月", 36, TEAL, bounds=full, bold=True)
    start, end = date(2026, 11, 1), date(2026, 12, 31)

    def timeline_x(day):
        return 90 + (day - start).days / (end - start).days * 900

    draw.rounded_rectangle((90, 408, 990, 448), radius=20, fill=TEAL)
    for day in range(0, 61, 5):
        x = 90 + day / 60 * 900
        draw.line((x, 418, x, 438), fill="#7CA49B", width=2)
    text(draw, (90, 352), "11月1日", 28, INK, bounds=full)
    text(draw, (990, 352), "12月31日", 28, INK, bounds=full, anchor="rt")
    meeting_x = timeline_x(date(2026, 12, 1))
    report_x = timeline_x(date(2026, 12, 4))
    draw.line((meeting_x, 370, meeting_x, 426), fill=ACCENT, width=3)
    draw.ellipse((meeting_x - 8, 420, meeting_x + 8, 436), fill=PAPER, outline=ACCENT, width=3)
    text(draw, (meeting_x, 315), "12月1日 · 推进会", 28, ACCENT, bounds=full, anchor="mt")
    draw.line((report_x, 449, report_x, 511), fill=INK, width=3)
    draw.ellipse((report_x - 6, 422, report_x + 6, 434), fill=PAPER)
    text(draw, (report_x - 18, 526), "12月4日 · 媒体采访报道", 28, INK, bounds=full)
    text(draw, (90, 478), "专项治理期", 26, TEAL, bounds=full)
    text(draw, (64, 592), "依据：国家广播电视总局11月6日公告；", 24, MUTED, bounds=full)
    text(draw, (64, 628), "央视新闻客户端12月2日推进会报道。", 24, MUTED, bounds=full)

    draw.line((64, 695, 1016, 695), fill=RULE, width=2)
    text(draw, (64, 721), "受访者说的是不同环节", 34, TEAL, bounds=full, bold=True)
    draw.line((540, 786, 540, 1010), fill=RULE, width=2)
    left = (64, 786, 516, 1020)
    right = (574, 786, 1016, 1020)
    text(draw, (64, 792), "红果日上新", 30, INK, bounds=left)
    text(draw, (64, 843), "约500部", 62, ACCENT, bounds=left, title=True)
    text(draw, (64, 934), "吴杰（化名）的近期观察", 26, INK, bounds=left)
    text(draw, (64, 974), "不是平台公布的固定配额", 26, MUTED, bounds=left)
    text(draw, (574, 792), "具体项目的审核排期", 28, INK, bounds=right)
    text(draw, (574, 843), "到月底", 62, ACCENT, bounds=right, title=True)
    text(draw, (574, 934), "吴杰原计划12月2日前后", 26, INK, bounds=right)
    text(draw, (574, 974), "上新的项目，能否上线仍未知", 26, MUTED, bounds=right)

    draw.rectangle((0, 1054, WIDTH, HEIGHT), fill=DEEP)
    text(draw, (64, 1090), "上新量 ≠ 审核容量", 40, PAPER, bounds=full)
    text(draw, (64, 1156), "审核排期 ≠ 上线承诺", 40, PAPER, bounds=full)
    text(draw, (64, 1236), "访谈来源：《科创板日报》2026-12-04", 24, LABEL, bounds=full)
    text(draw, (64, 1284), "时间相邻不代表因果；项目样本不代表全行业。", 24, LABEL, bounds=full)

    cover = Image.new("RGB", (900, 383), DEEP)
    cd = ImageDraw.Draw(cover)
    cd.rectangle((0, 0, 900, 6), fill=ACCENT)
    for dx, dy in ((0, 0), (13, 12), (26, 24)):
        cd.rounded_rectangle((46 + dx, 83 + dy, 195 + dx, 277 + dy), radius=5, outline=GRID, width=2)
    cd.rectangle((93, 133, 187, 139), fill=GRID)
    for y in (163, 187, 211):
        cd.line((93, y, 177, y), fill=GRID, width=2)
    cd.rounded_rectangle((690, 112, 852, 280), radius=7, outline=GRID, width=2)
    cd.line((690, 152, 852, 152), fill=GRID, width=2)
    for x in (720, 751, 782, 813):
        for y in (179, 211, 243):
            cd.ellipse((x - 3, y - 3, x + 3, y + 3), fill=GRID)
    safe = (259, 0, 641, 383)
    text(cd, (450, 27), "一人短剧厂牌 · 行业观察", 19, LABEL, bounds=safe, anchor="mt")
    text(cd, (450, 73), "红果上新", 56, PAPER, bounds=safe, title=True, anchor="mt")
    text(cd, (450, 153), "每日约500部", 43, "#E7A78F", bounds=safe, title=True, anchor="mt")
    cd.line((330, 219, 570, 219), fill=ACCENT, width=2)
    text(cd, (450, 238), "受访者观察，非平台公告", 24, PAPER, bounds=safe, anchor="mt")
    text(cd, (450, 291), "审核排期须另看具体项目", 22, LABEL, bounds=safe, anchor="mt")
    text(cd, (450, 344), "2026.12.04", 18, LABEL, bounds=safe, anchor="mt")

    image.save(OUTPUT, optimize=True)
    cover.save(COVER, optimize=True)
    assert Image.open(OUTPUT).size == (1080, 1350)
    assert Image.open(COVER).size == (900, 383)
    print(f"saved {OUTPUT.name} {image.size}; all text bounds passed")
    print(f"saved {COVER.name} {cover.size}; all cover text inside central 382px")


if __name__ == "__main__":
    main()
