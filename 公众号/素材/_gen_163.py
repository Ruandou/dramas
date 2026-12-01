"""Render the November 2026 filing explainer and cover for article 163."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


WIDTH, HEIGHT = 1080, 1350
PAPER = "#F3EFE6"
INK = "#1E2A30"
DEEP = "#18262D"
ACCENT = "#B84E32"
TEAL = "#2F6F6A"
MUTED = "#667077"
RULE = "#D5CABC"
LABEL = "#D8C5AF"
PALE = "#E8DECD"
CARD = "#F8F5EE"
GOOD = "#8FBFB8"
GRID = "#33454B"

HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
OUTPUT = Path(__file__).with_name("163_图1_231部_1080.png")
COVER = Path(__file__).with_name("封面_163_231部_900x383.png")


def font(size, *, title=False, bold=False):
    if title and SONGTI.is_file():
        return ImageFont.truetype(str(SONGTI), size, index=0)
    if HIRAGINO.is_file():
        return ImageFont.truetype(str(HIRAGINO), size, index=2 if bold else 0)
    raise FileNotFoundError("Chinese font not found")


def main():
    image = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(image)

    # ── Header ──
    draw.rectangle((0, 0, WIDTH, 238), fill=DEEP)
    draw.rectangle((0, 0, WIDTH, 6), fill=ACCENT)
    draw.text((64, 34), "一人短剧厂牌 · 月度复算", font=font(20), fill=LABEL, anchor="lt")
    draw.text((64, 66), "231部，增量在哪", font=font(50, title=True), fill=PAPER, anchor="lt")
    draw.text(
        (64, 136),
        "2026年9—11月 一类微短剧规划备案",
        font=font(22),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, 180),
        "据总局网络视听节目管理司 9-29 / 10-30 / 11-27 三次公示及附件绘制",
        font=font(15),
        fill=LABEL,
        anchor="lt",
    )

    # ── Three monthly totals ──
    cx1, cy1, cx2, cy2 = 64, 258, 1016, 446
    draw.rounded_rectangle((cx1, cy1, cx2, cy2), radius=10, fill=CARD, outline=RULE, width=2)
    for x in (381, 698):
        draw.line((x, cy1 + 22, x, cy2 - 22), fill=RULE, width=2)

    columns = [
        (88, "9月 · 9-29", "224", "基准", MUTED),
        (405, "10月 · 10-30", "159", "环比 -65 / -29.0%", TEAL),
        (722, "11月 · 11-27", "231", "环比 +72 / +45.3%", ACCENT),
    ]
    for x, label, number, note, color in columns:
        draw.text((x, cy1 + 18), label, font=font(15), fill=MUTED, anchor="lt")
        draw.text((x, cy1 + 40), number, font=font(54, bold=True), fill=INK, anchor="lt")
        draw.text((x, cy1 + 120), note, font=font(16), fill=color, anchor="lt")

    draw.text(
        (722, cy1 + 150),
        "较9月 +7 / +3.1%",
        font=font(14),
        fill=MUTED,
        anchor="lt",
    )

    # ── Where the increase went ──
    draw.text((64, 472), "增量落在哪：+72 里，59 部在双核", font=font(22, bold=True), fill=TEAL, anchor="lt")

    ax1, ay1, ax2, ay2 = 64, 508, 1016, 630
    draw.rounded_rectangle((ax1, ay1, ax2, ay2), radius=10, fill=CARD, outline=RULE, width=2)
    draw.rectangle((ax1, ay1, ax2, ay1 + 7), fill=ACCENT)
    draw.text((ax1 + 24, ay1 + 22), "10月 → 11月", font=font(14), fill=MUTED, anchor="lt")
    draw.text((ax1 + 24, ay1 + 42), "+72", font=font(34, bold=True), fill=ACCENT, anchor="lt")
    draw.line((240, ay1 + 20, 240, ay2 - 20), fill=RULE, width=2)
    draw.text(
        (264, ay1 + 22),
        "传奇 +22　都市 +37　两项 +59",
        font=font(21, bold=True),
        fill=INK,
        anchor="lt",
    )
    draw.text(
        (264, ay1 + 66),
        "两项占 72 部增量的 81.9%；其余 13 类合计 +13",
        font=font(16),
        fill=MUTED,
        anchor="lt",
    )
    draw.text(
        (264, ay1 + 94),
        "增量几乎都落在两个大类",
        font=font(14),
        fill=ACCENT,
        anchor="lt",
    )

    bx1, by1, bx2, by2 = 64, 646, 1016, 768
    draw.rounded_rectangle((bx1, by1, bx2, by2), radius=10, fill=CARD, outline=RULE, width=2)
    draw.rectangle((bx1, by1, bx2, by1 + 7), fill=TEAL)
    draw.text((bx1 + 24, by1 + 22), "9月 → 11月", font=font(14), fill=MUTED, anchor="lt")
    draw.text((bx1 + 24, by1 + 42), "+7", font=font(34, bold=True), fill=TEAL, anchor="lt")
    draw.line((240, by1 + 20, 240, by2 - 20), fill=RULE, width=2)
    draw.text(
        (264, by1 + 22),
        "传奇 +18　都市 +9　两项 +27",
        font=font(21, bold=True),
        fill=INK,
        anchor="lt",
    )
    draw.text(
        (264, by1 + 66),
        "其余题材 101→81，-20；总数只多 7 部",
        font=font(16),
        fill=MUTED,
        anchor="lt",
    )
    draw.text(
        (264, by1 + 94),
        "把9月放回来，增量全在双核，其他题材实际是缩的",
        font=font(13),
        fill=MUTED,
        anchor="lt",
    )

    # ── Top-two share bars ──
    draw.text((64, 796), "双核占比：54.9% → 57.2% → 64.9%", font=font(22, bold=True), fill=TEAL, anchor="lt")

    bar_x0, bar_x1 = 150, 850
    shares = [("9月", 54.9, RULE), ("10月", 57.2, GOOD), ("11月", 64.9, ACCENT)]
    for i, (label, pct, color) in enumerate(shares):
        top = 836 + i * 40
        draw.text((64, top - 2), label, font=font(16, bold=True), fill=INK, anchor="lt")
        draw.rounded_rectangle((bar_x0, top, bar_x1, top + 24), radius=6, fill=PALE)
        draw.rounded_rectangle(
            (bar_x0, top, bar_x0 + int((bar_x1 - bar_x0) * pct / 100), top + 24),
            radius=6,
            fill=color,
        )
        draw.text((bar_x1 + 16, top - 2), f"{pct:.1f}%", font=font(18, bold=True), fill=INK, anchor="lt")

    draw.text(
        (64, 956),
        "双核 = 传奇 + 都市；百分比为本号按各月总数复算",
        font=font(12),
        fill=MUTED,
        anchor="lt",
    )

    # ── AI title and applicants ──
    fx1, fy1, fx2, fy2 = 64, 984, 1016, 1104
    draw.rounded_rectangle((fx1, fy1, fx2, fy2), radius=10, fill=CARD, outline=RULE, width=2)
    draw.text((fx1 + 24, fy1 + 16), "片名带 AI", font=font(14), fill=MUTED, anchor="lt")
    draw.text((fx1 + 24, fy1 + 36), "1 条", font=font(32, bold=True), fill=ACCENT, anchor="lt")
    draw.text((fx1 + 24, fy1 + 86), "《爱与AI》· 科幻", font=font(15), fill=INK, anchor="lt")
    draw.line((380, fy1 + 18, 380, fy2 - 18), fill=RULE, width=2)
    draw.text((404, fy1 + 14), "申报单位 162 家", font=font(20, bold=True), fill=INK, anchor="lt")
    draw.text(
        (404, fy1 + 52),
        "122 家只报 1 部（75.3%）；前五家 27 部（11.7%）",
        font=font(15),
        fill=MUTED,
        anchor="lt",
    )
    draw.text(
        (404, fy1 + 82),
        "长尾为主，不是几家平台包场",
        font=font(15),
        fill=MUTED,
        anchor="lt",
    )

    # ── Bottom band ──
    band_top = 1120
    draw.rectangle((0, band_top, WIDTH, 1280), fill=DEEP)
    draw.text((64, band_top + 18), "备案不是上线", font=font(30, title=True), fill=PAPER, anchor="lt")
    draw.text(
        (64, band_top + 66),
        "规划备案在拍摄前；上线还要内容审核与发行许可",
        font=font(16),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 98),
        "办法第十二条 / 第十七条；231 部备案，不是 231 部 AI 剧的产量",
        font=font(14),
        fill=LABEL,
        anchor="lt",
    )
    draw.text(
        (64, band_top + 126),
        "单月数字不急着判冷热",
        font=font(13),
        fill=LABEL,
        anchor="lt",
    )

    draw.text(
        (64, 1300),
        "一人短剧厂牌整理｜据总局 9-29、10-30、11-27 三次公示及附件绘制；百分比为本号复算",
        font=font(13),
        fill=MUTED,
        anchor="lt",
    )

    image.save(OUTPUT, optimize=True)

    # ── Cover 900×383, central 383×383 safe zone ──
    cw, ch = 900, 383
    cover = Image.new("RGB", (cw, ch), DEEP)
    cd = ImageDraw.Draw(cover)
    cd.rectangle((0, 0, cw, 6), fill=ACCENT)

    for x in (70, 830):
        cd.line((x, 40, x, 340), fill=GRID, width=2)
        for yy in (80, 140, 200, 260, 320):
            cd.line((x, yy, x + 28, yy), fill=GRID, width=2)

    cd.text((450, 20), "一人短剧厂牌 · 月度复算", font=font(16), fill=LABEL, anchor="mt")
    cd.text((450, 44), "231部一类备案", font=font(56, title=True), fill=PAPER, anchor="mt")
    cd.text((450, 114), "只有一部片名带AI", font=font(28, title=True), fill=ACCENT, anchor="mt")
    cd.line((330, 162, 570, 162), fill=ACCENT, width=3)
    cd.text((450, 176), "9—11月：224 → 159 → 231", font=font(17), fill="#C7CFD1", anchor="mt")
    cd.text((450, 204), "传奇76 · 都市74 · 公安14", font=font(17), fill=LABEL, anchor="mt")
    cd.text((450, 234), "162家申报 · 前五家27部", font=font(15), fill=LABEL, anchor="mt")
    cd.text((450, 286), "备案不是上线", font=font(15), fill=ACCENT, anchor="mt")
    cover.save(COVER, optimize=True)

    # ── Width checks ──
    check = ImageDraw.Draw(image)
    checks = [
        ("231部，增量在哪", font(50, title=True), 950),
        ("2026年9—11月 一类微短剧规划备案", font(22), 950),
        ("据总局网络视听节目管理司 9-29 / 10-30 / 11-27 三次公示及附件绘制", font(15), 950),
        ("9月 · 9-29", font(15), 280),
        ("10月 · 10-30", font(15), 280),
        ("11月 · 11-27", font(15), 280),
        ("224", font(54, bold=True), 280),
        ("159", font(54, bold=True), 280),
        ("231", font(54, bold=True), 280),
        ("环比 -65 / -29.0%", font(16), 280),
        ("环比 +72 / +45.3%", font(16), 280),
        ("较9月 +7 / +3.1%", font(14), 280),
        ("增量落在哪：+72 里，59 部在双核", font(22, bold=True), 950),
        ("10月 → 11月", font(14), 140),
        ("+72", font(34, bold=True), 140),
        ("传奇 +22　都市 +37　两项 +59", font(21, bold=True), 728),
        ("两项占 72 部增量的 81.9%；其余 13 类合计 +13", font(16), 728),
        ("增量几乎都落在两个大类", font(14), 728),
        ("9月 → 11月", font(14), 140),
        ("+7", font(34, bold=True), 140),
        ("传奇 +18　都市 +9　两项 +27", font(21, bold=True), 728),
        ("其余题材 101→81，-20；总数只多 7 部", font(16), 728),
        ("把9月放回来，增量全在双核，其他题材实际是缩的", font(13), 728),
        ("双核占比：54.9% → 57.2% → 64.9%", font(22, bold=True), 950),
        ("双核 = 传奇 + 都市；百分比为本号按各月总数复算", font(12), 880),
        ("片名带 AI", font(14), 280),
        ("1 条", font(32, bold=True), 280),
        ("《爱与AI》· 科幻", font(15), 280),
        ("申报单位 162 家", font(20, bold=True), 580),
        ("122 家只报 1 部（75.3%）；前五家 27 部（11.7%）", font(15), 580),
        ("长尾为主，不是几家平台包场", font(15), 580),
        ("规划备案在拍摄前；上线还要内容审核与发行许可", font(16), 950),
        ("办法第十二条 / 第十七条；231 部备案，不是 231 部 AI 剧的产量", font(14), 950),
        ("单月数字不急着判冷热", font(13), 950),
        ("一人短剧厂牌整理｜据总局 9-29、10-30、11-27 三次公示及附件绘制；百分比为本号复算", font(13), 950),
        ("一人短剧厂牌 · 月度复算", font(16), 383),
        ("231部一类备案", font(56, title=True), 383),
        ("只有一部片名带AI", font(28, title=True), 383),
        ("9—11月：224 → 159 → 231", font(17), 383),
        ("传奇76 · 都市74 · 公安14", font(17), 383),
        ("162家申报 · 前五家27部", font(15), 383),
        ("备案不是上线", font(15), 383),
    ]
    for text, f, limit in checks:
        width = check.textlength(text, font=f)
        print(f"{width:7.1f} / {limit}  {text[:36]}")
        assert width <= limit, text

    print(f"saved {OUTPUT.name} {image.size}")
    print(f"saved {COVER.name} {cover.size}")


if __name__ == "__main__":
    main()
