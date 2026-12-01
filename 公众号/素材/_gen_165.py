"""Render the 165 绿泡泡/小程序 data explainer and cover."""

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
LIGHT_ACCENT = "#D9A08E"
GRID = "#33454B"

HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
OUTPUT = Path(__file__).with_name("165_图1_小程序_1080.png")
COVER = Path(__file__).with_name("封面_165_小程序_900x383.png")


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
    draw.rectangle((0, 0, WIDTH, 250), fill=DEEP)
    draw.rectangle((0, 0, WIDTH, 6), fill=ACCENT)
    draw.text((64, 34), "一人短剧厂牌 · 数据复核", font=font(20), fill=LABEL, anchor="lt")
    draw.text((64, 66), "小程序领先，差距在缩小", font=font(48, title=True), fill=PAPER, anchor="lt")
    draw.text(
        (64, 136),
        "2026年10月：5.74亿 对 5.18亿",
        font=font(24),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, 182),
        "QuestMobile《2026年微信小程序行业洞察》，12月1日发布",
        font=font(15),
        fill=LABEL,
        anchor="lt",
    )

    # ── Chart: channel MAU ──
    draw.text(
        (64, 272),
        "两个渠道，一年差距从1.97亿缩到0.56亿",
        font=font(22, bold=True),
        fill=TEAL,
        anchor="lt",
    )
    draw.text(
        (64, 302),
        "■ 微信小程序　■ App　（2025年10月为按同比折算的约数）",
        font=font(13),
        fill=MUTED,
        anchor="lt",
    )

    baseline = 620
    max_bar = 300  # 6.0亿
    scale = max_bar / 6.0

    bars = [
        (120, 4.70, GOOD, "4.70"),
        (262, 2.73, LIGHT_ACCENT, "2.73"),
        (640, 5.74, TEAL, "5.74"),
        (782, 5.18, ACCENT, "5.18"),
    ]
    for x, value, color, label in bars:
        height = round(value * scale)
        top = baseline - height
        draw.rectangle((x, top, x + 120, baseline), fill=color)
        draw.text((x + 60, top - 10), label, font=font(19, bold=True), fill=INK, anchor="ms")

    draw.line((64, baseline, 1016, baseline), fill=RULE, width=2)
    draw.text((251, 634), "2025-10（按同比折算）", font=font(14), fill=MUTED, anchor="mt")
    draw.text((771, 634), "2026-10", font=font(14), fill=MUTED, anchor="mt")

    # Gap card
    draw.rounded_rectangle((400, 372, 610, 532), radius=10, fill=CARD, outline=RULE, width=2)
    draw.text((420, 388), "一年差距", font=font(14), fill=MUTED, anchor="lt")
    draw.text((420, 414), "1.97亿 → 0.56亿", font=font(19, bold=True), fill=INK, anchor="lt")
    draw.text((420, 452), "约 -71%", font=font(30, bold=True), fill=ACCENT, anchor="lt")
    draw.text((420, 498), "按同比增速折算", font=font(12), fill=MUTED, anchor="lt")

    # ── Green bubble MAU vs DAU ──
    draw.text((64, 664), "绿泡泡：1.6亿月活，2170万日活", font=font(22, bold=True), fill=TEAL, anchor="lt")

    draw.rounded_rectangle((64, 696, 620, 850), radius=10, fill=CARD, outline=RULE, width=2)
    draw.rectangle((64, 696, 620, 703), fill=TEAL)
    draw.text((84, 712), "绿泡泡短剧 · 2026-10", font=font(14), fill=MUTED, anchor="lt")
    draw.text((84, 738), "月活", font=font(14), fill=MUTED, anchor="lt")
    draw.text((84, 754), "1.6亿", font=font(38, bold=True), fill=INK, anchor="lt")
    draw.text((330, 738), "日活", font=font(14), fill=MUTED, anchor="lt")
    draw.text((330, 754), "2170万", font=font(38, bold=True), fill=ACCENT, anchor="lt")
    draw.text(
        (84, 814),
        "DAU/MAU≈13.6%，平均每月打开约4天",
        font=font(14),
        fill=INK,
        anchor="lt",
    )

    draw.rounded_rectangle((636, 696, 1016, 850), radius=10, fill=CARD, outline=RULE, width=2)
    draw.rectangle((636, 696, 1016, 703), fill=ACCENT)
    draw.text((656, 712), "对照：红果App · 2026-09", font=font(14), fill=MUTED, anchor="lt")
    draw.text((656, 738), "月活", font=font(14), fill=MUTED, anchor="lt")
    draw.text((656, 754), "4.3亿", font=font(36, bold=True), fill=INK, anchor="lt")
    draw.text((656, 808), "约为绿泡泡的2.7倍", font=font(14), fill=INK, anchor="lt")
    draw.text((656, 828), "月份不同，只看量级", font=font(12), fill=MUTED, anchor="lt")

    # ── Profile ──
    draw.text(
        (64, 874),
        "用户画像：男性偏多，31—50岁，银发超25%",
        font=font(22, bold=True),
        fill=TEAL,
        anchor="lt",
    )
    chips = ["男性偏多", "一二线城市", "31—50岁", "银发>25%"]
    for i, name in enumerate(chips):
        x = 64 + i * 236
        draw.rounded_rectangle((x, 910, x + 216, 966), radius=8, fill=CARD, outline=RULE, width=2)
        draw.text((x + 108, 938), name, font=font(18, bold=True), fill=INK, anchor="mm")
    draw.text(
        (64, 980),
        "月活百万级以上的短剧小程序增至56个，亿级从无到有",
        font=font(14),
        fill=MUTED,
        anchor="lt",
    )

    # ── Bottom band ──
    band_top = 1002
    draw.rectangle((0, band_top, WIDTH, 1268), fill=DEEP)
    draw.rectangle((0, band_top, WIDTH, band_top + 6), fill=ACCENT)
    draw.text(
        (64, band_top + 20),
        "5.74亿是行业月活，不是去重用户",
        font=font(28, title=True),
        fill=PAPER,
        anchor="lt",
    )
    draw.text(
        (64, band_top + 66),
        "小程序端与App端有重合，重合量未知；两个数不能相加",
        font=font(15),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 94),
        "2025年10月为按同比折算的约数，不是官方绝对值",
        font=font(14),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 122),
        "绿泡泡1.6亿为约数；DAU/MAU只作频率参考，不是留存率",
        font=font(14),
        fill=LABEL,
        anchor="lt",
    )
    draw.text(
        (64, band_top + 150),
        "据QuestMobile《2026年微信小程序行业洞察》转引；本号复算",
        font=font(13),
        fill=LABEL,
        anchor="lt",
    )
    draw.text(
        (64, band_top + 188),
        "1.6亿月活 ≠ 1.6亿人天天看",
        font=font(26, title=True),
        fill="#E9B9A8",
        anchor="lt",
    )

    draw.text(
        (64, 1288),
        "一人短剧厂牌整理｜图表为本号本地绘制，未复用报道配图",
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

    cd.text((450, 18), "一人短剧厂牌 · 数据复核", font=font(15), fill=LABEL, anchor="mt")
    cd.text((450, 44), "绿泡泡短剧", font=font(22), fill="#C7CFD1", anchor="mt")
    cd.text((450, 74), "1.6亿月活", font=font(56, title=True), fill=PAPER, anchor="mt")
    cd.text((450, 146), "2170万日活", font=font(38, title=True), fill=ACCENT, anchor="mt")
    cd.line((330, 198, 570, 198), fill=ACCENT, width=3)
    cd.text((450, 210), "月活不等于天天看", font=font(18), fill="#C7CFD1", anchor="mt")
    cd.text((450, 240), "QuestMobile 2026年10月", font=font(13), fill=LABEL, anchor="mt")
    cd.text((450, 266), "DAU/MAU ≈ 13.6%", font=font(14), fill="#C7CFD1", anchor="mt")
    cover.save(COVER, optimize=True)

    # ── Width checks ──
    check = ImageDraw.Draw(image)
    checks = [
        ("一人短剧厂牌 · 数据复核", font(20), 950),
        ("小程序领先，差距在缩小", font(48, title=True), 950),
        ("2026年10月：5.74亿 对 5.18亿", font(24), 950),
        ("QuestMobile《2026年微信小程序行业洞察》，12月1日发布", font(15), 950),
        ("两个渠道，一年差距从1.97亿缩到0.56亿", font(22, bold=True), 950),
        ("■ 微信小程序　■ App　（2025年10月为按同比折算的约数）", font(13), 950),
        ("4.70", font(19, bold=True), 110),
        ("2.73", font(19, bold=True), 110),
        ("5.74", font(19, bold=True), 110),
        ("5.18", font(19, bold=True), 110),
        ("2025-10（按同比折算）", font(14), 230),
        ("2026-10", font(14), 120),
        ("一年差距", font(14), 170),
        ("1.97亿 → 0.56亿", font(19, bold=True), 170),
        ("约 -71%", font(30, bold=True), 170),
        ("按同比增速折算", font(12), 170),
        ("绿泡泡：1.6亿月活，2170万日活", font(22, bold=True), 950),
        ("绿泡泡短剧 · 2026-10", font(14), 516),
        ("月活", font(14), 200),
        ("1.6亿", font(38, bold=True), 220),
        ("日活", font(14), 200),
        ("2170万", font(38, bold=True), 240),
        ("DAU/MAU≈13.6%，平均每月打开约4天", font(14), 500),
        ("对照：红果App · 2026-09", font(14), 340),
        ("4.3亿", font(36, bold=True), 300),
        ("约为绿泡泡的2.7倍", font(14), 340),
        ("月份不同，只看量级", font(12), 340),
        ("用户画像：男性偏多，31—50岁，银发超25%", font(22, bold=True), 950),
        ("男性偏多", font(18, bold=True), 184),
        ("一二线城市", font(18, bold=True), 184),
        ("31—50岁", font(18, bold=True), 184),
        ("银发>25%", font(18, bold=True), 184),
        ("月活百万级以上的短剧小程序增至56个，亿级从无到有", font(14), 950),
        ("5.74亿是行业月活，不是去重用户", font(28, title=True), 950),
        ("小程序端与App端有重合，重合量未知；两个数不能相加", font(15), 950),
        ("2025年10月为按同比折算的约数，不是官方绝对值", font(14), 950),
        ("绿泡泡1.6亿为约数；DAU/MAU只作频率参考，不是留存率", font(14), 950),
        ("据QuestMobile《2026年微信小程序行业洞察》转引；本号复算", font(13), 950),
        ("1.6亿月活 ≠ 1.6亿人天天看", font(26, title=True), 950),
        ("一人短剧厂牌整理｜图表为本号本地绘制，未复用报道配图", font(13), 950),
        ("一人短剧厂牌 · 数据复核", font(15), 383),
        ("绿泡泡短剧", font(22), 383),
        ("1.6亿月活", font(56, title=True), 383),
        ("2170万日活", font(38, title=True), 383),
        ("月活不等于天天看", font(18), 383),
        ("QuestMobile 2026年10月", font(13), 383),
        ("DAU/MAU ≈ 13.6%", font(14), 383),
    ]
    for text, f, limit in checks:
        width = check.textlength(text, font=f)
        print(f"{width:7.1f} / {limit}  {text[:40]}")
        assert width <= limit, text

    print(f"saved {OUTPUT.name} {image.size}")
    print(f"saved {COVER.name} {cover.size}")


if __name__ == "__main__":
    main()
