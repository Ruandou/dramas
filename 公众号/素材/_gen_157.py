"""Render the Hengdian building graphic for article 157."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


WIDTH, HEIGHT = 1080, 1180
PAPER = "#F2EEE5"
INK = "#1F2A30"
DEEP = "#1D2B33"
ACCENT = "#B84E32"
MUTED = "#667077"
RULE = "#D4C9BA"
BAND = "#E6D8C6"
WARM = "#E3A45C"
WARM_LIGHT = "#F0C98C"
GLASS = "#31414A"
GLASS_DARK = "#26343B"
LABEL = "#D9C4AD"

HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
NOTO = Path("/usr/share/fonts/opentype/noto")
OUTPUT = Path(__file__).with_name("157_图1_一栋楼_1080.png")


def font(size, *, title=False, bold=False):
    if title and SONGTI.is_file():
        return ImageFont.truetype(str(SONGTI), size, index=0)
    if HIRAGINO.is_file():
        return ImageFont.truetype(str(HIRAGINO), size, index=2 if bold else 0)
    family = "Serif" if title else "Sans"
    weight = "Bold" if title or bold else "Regular"
    return ImageFont.truetype(str(NOTO / f"Noto{family}CJK-{weight}.ttc"), size, index=2)


def dashed_line(draw, start, end, fill, width=2, dash=10, gap=8):
    x1, y1 = start
    x2, y2 = end
    length = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
    if length == 0:
        return
    dx, dy = (x2 - x1) / length, (y2 - y1) / length
    pos = 0.0
    while pos < length:
        seg_end = min(pos + dash, length)
        draw.line(
            (x1 + dx * pos, y1 + dy * pos, x1 + dx * seg_end, y1 + dy * seg_end),
            fill=fill,
            width=width,
        )
        pos += dash + gap


def draw_tripod(draw, cx, cy):
    draw.rectangle((cx - 9, cy - 2, cx + 9, cy + 9), fill=DEEP)
    draw.line((cx - 9, cy - 2, cx - 14, cy - 8), fill=DEEP, width=3)
    draw.line((cx, cy + 9, cx - 12, cy + 34), fill=DEEP, width=3)
    draw.line((cx, cy + 9, cx + 12, cy + 34), fill=DEEP, width=3)
    draw.line((cx, cy + 9, cx, cy + 30), fill=DEEP, width=3)


def draw_light(draw, cx, cy):
    draw.rectangle((cx - 12, cy - 4, cx + 12, cy + 10), fill=DEEP)
    draw.line((cx, cy + 10, cx, cy + 36), fill=DEEP, width=3)
    draw.line((cx - 8, cy + 36, cx + 8, cy + 36), fill=DEEP, width=3)
    for angle in (-2, -1, 0, 1, 2):
        draw.line((cx + angle * 10, cy - 12, cx + angle * 13, cy - 22), fill=DEEP, width=2)


def draw_cstand(draw, cx, cy):
    draw.line((cx - 14, cy + 38, cx - 2, cy - 6), fill=DEEP, width=3)
    draw.line((cx + 8, cy + 38, cx - 2, cy - 6), fill=DEEP, width=3)
    draw.line((cx - 2, cy - 6, cx - 2, cy - 20), fill=DEEP, width=3)
    draw.line((cx - 2, cy - 20, cx + 22, cy - 20), fill=DEEP, width=3)
    draw.rectangle((cx + 18, cy - 30, cx + 30, cy - 12), fill=DEEP)


def main():
    image = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(image)

    # Header
    draw.rectangle((0, 0, WIDTH, 250), fill=DEEP)
    draw.rectangle((0, 0, WIDTH, 6), fill=ACCENT)
    draw.text((64, 46), "横店 · 青芒果片场", font=font(24), fill=LABEL, anchor="lt")
    draw.text((64, 86), "一栋7层楼，从十几组到0组", font=font(61, title=True), fill=PAPER, anchor="lt")
    draw.text((64, 174), "2023 年投用，7 个月回本；2026 年 2 月腰斩", font=font(27), fill="#B9C2C4", anchor="lt")
    draw.text((64, 210), "同一栋楼，两年前一天十几组，今年有时一整天等不来", font=font(23), fill=LABEL, anchor="lt")

    # Before / after building pair
    y_top, floor_h, floors = 320, 76, 7
    y_bottom = y_top + floor_h * floors
    window_w, window_h = 64, 38
    buildings = [
        ("2023", 64, True),
        ("2026.2", 302, False),
    ]
    for label, bx, warm in buildings:
        bx0, bx1 = bx, bx + 186
        draw.rectangle((bx0, y_top, bx1, y_bottom), fill="#E9E2D5", outline=INK, width=4)
        draw.rectangle((bx0 - 8, y_top - 10, bx1 + 8, y_top), fill=INK)
        # Roof details
        if warm:
            draw.rectangle((bx0 + 28, y_top - 40, bx0 + 78, y_top - 10), fill=DEEP)
            draw.line((bx0 + 53, y_top - 56, bx0 + 53, y_top - 40), fill=INK, width=4)
            draw.line((bx0 + 42, y_top - 50, bx0 + 64, y_top - 50), fill=INK, width=4)
            draw.rectangle((bx0 + 120, y_top - 28, bx0 + 164, y_top - 10), fill="#C9BDAE", outline=INK, width=2)
        else:
            draw.rectangle((bx0 + 26, y_top - 28, bx0 + 72, y_top - 10), fill="#C9BDAE", outline=INK, width=2)
            draw.line((bx0 + 26, y_top - 19, bx0 + 72, y_top - 19), fill=INK, width=2)
            draw.line((bx0 + 120, y_top - 50, bx0 + 120, y_top - 10), fill=INK, width=3)
            draw.line((bx0 + 108, y_top - 42, bx0 + 132, y_top - 42), fill=INK, width=3)

        window_xs = (bx0 + 22, bx0 + 100)
        for floor in range(floors):
            fy = y_top + floor * floor_h
            draw.line((bx0, fy, bx1, fy), fill=INK, width=3)
            for w_index, wx in enumerate(window_xs):
                wy = fy + 17
                if warm:
                    lit = True
                else:
                    lit = False
                draw.rectangle(
                    (wx, wy, wx + window_w, wy + window_h),
                    fill=WARM if lit else GLASS,
                    outline=GLASS_DARK if lit else "#1D2B33",
                    width=2,
                )
                if lit:
                    draw.line((wx + 5, wy + 7, wx + window_w - 5, wy + 7), fill=WARM_LIGHT, width=2)
                    draw.line((wx, wy + window_h, wx + window_w, wy + window_h - 7), fill="#C98C4A", width=1)
                else:
                    draw.line((wx + 7, wy + window_h - 9, wx + window_w - 7, wy + window_h - 9), fill="#3B4B53", width=1)
                    draw.line((wx + 7, wy + 9, wx + window_w - 7, wy + 9), fill="#35444C", width=1)

        if warm:
            draw_tripod(draw, window_xs[0] + window_w // 2, y_top + 28)
            draw_light(draw, window_xs[1] + window_w // 2, y_top + 28)
            draw_cstand(draw, window_xs[0] + window_w // 2, y_top + 2 * floor_h + 26)
            draw_tripod(draw, window_xs[1] + window_w // 2, y_top + 4 * floor_h + 27)

        draw.text((bx0 + 93, y_bottom + 22), f"{label} {'初投用' if warm else '腰斩'}", font=font(21, bold=not warm), fill=INK if warm else ACCENT, anchor="mt")
        draw.text((bx0 + 93, y_bottom + 52), "一天十几组" if warm else "有时一整天 0 组", font=font(20), fill=MUTED if warm else ACCENT, anchor="mt")

    # Arrow between the two states
    arrow_y = y_top + 3 * floor_h
    draw.line((262, arrow_y, 286, arrow_y), fill=ACCENT, width=3)
    draw.line((278, arrow_y - 8, 286, arrow_y), fill=ACCENT, width=3)
    draw.line((278, arrow_y + 8, 286, arrow_y), fill=ACCENT, width=3)
    draw.text((274, arrow_y - 26), "两年", font=font(17), fill=MUTED, anchor="mt")

    # Stats column
    sx = 572
    stat_top = 300
    stats = [
        ("10+ → 0", "青芒果片场 剧组/天", "最火一天十几组，有时一整天等不来"),
        ("3380", "花园片场 日租/元", "原价 7000—8000，可通宵、超时不加钱"),
        ("22.75", "横店 周均在拍剧组", "2026 上半年，同比 -24.84%"),
    ]
    for index, (number, label, note) in enumerate(stats):
        y = stat_top + index * 188
        draw.rectangle((sx, y + 4, sx + 5, y + 92), fill=ACCENT)
        draw.text((sx + 22, y), number, font=font(70, bold=True), fill=ACCENT, anchor="lt")
        draw.text((sx + 22, y + 88), label, font=font(26, bold=True), fill=INK, anchor="lt")
        draw.text((sx + 22, y + 124), note, font=font(21), fill=MUTED, anchor="lt")
        if index < len(stats) - 1:
            draw.line((sx, y + 166, 1016, y + 166), fill=RULE, width=2)

    # Occupancy bar
    bar_y = 874
    draw.text((sx + 22, bar_y - 34), "摄影棚空置率最高近八成", font=font(24, bold=True), fill=INK, anchor="lt")
    draw.rectangle((sx + 22, bar_y, 1016, bar_y + 16), fill="#D9CFC1")
    draw.rectangle((sx + 22, bar_y, sx + 22 + int((1016 - sx - 22) * 0.8), bar_y + 16), fill=ACCENT)
    draw.text((sx + 22, bar_y + 26), "80%", font=font(20, bold=True), fill=ACCENT, anchor="lt")
    draw.text((1016, bar_y + 26), "一季度开机同比 -75%", font=font(19), fill=MUTED, anchor="rt")

    # Bottom band
    band_top = 940
    draw.rectangle((0, band_top, WIDTH, 1100), fill=BAND)
    draw.text((64, band_top + 26), "4016 是 2025 全年新开机，22.75 是 2026 上半年周均在拍", font=font(25, bold=True), fill=INK, anchor="lt")
    draw.text((64, band_top + 66), "一个是全年流量，一个是同期存量，不能直接相减。", font=font(23), fill=INK, anchor="lt")
    draw.text((64, band_top + 104), "来源：湖北日报 2026-11-29；浙江在线 2026-11-11", font=font(19), fill=MUTED, anchor="lt")

    # Footer
    draw.text((64, 1124), "一人短剧厂牌整理｜示意图", font=font(19), fill=MUTED, anchor="lt")

    image.save(OUTPUT, optimize=True)

    # Width checks
    check = ImageDraw.Draw(image)
    for text, f, limit in [
        ("一栋7层楼，从十几组到0组", font(61, title=True), 952),
        ("同一栋楼，两年前一天十几组，今年有时一整天等不来", font(23), 952),
        ("10+ → 0", font(70, bold=True), 420),
        ("最火一天十几组，有时一整天等不来", font(21), 420),
        ("原价 7000—8000，可通宵、超时不加钱", font(21), 420),
        ("4016 是 2025 全年新开机，22.75 是 2026 上半年周均在拍", font(25, bold=True), 952),
    ]:
        width = check.textlength(text, font=f)
        print(f"{width:7.1f} / {limit}  {text[:16]}")
        assert width <= limit, text


if __name__ == "__main__":
    main()
