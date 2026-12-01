"""Render the Hengqin 9.04m subsidy explainer and cover for article 162."""

from decimal import Decimal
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
WARN = "#E0A48F"
GRID = "#33454B"

HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
OUTPUT = Path(__file__).with_name("162_图1_904万_1080.png")
COVER = Path(__file__).with_name("封面_162_904万_900x383.png")

AMOUNT = Decimal("9042845.67")
BASE = AMOUNT / Decimal("0.2")
BASE_WAN = BASE / Decimal("10000")
SUBSIDY_WAN = AMOUNT / Decimal("10000")
ABOVE_THRESHOLD_WAN = (BASE - Decimal("40000000")) / Decimal("10000")
CAP_GAP_WAN = (Decimal("10000000") - AMOUNT) / Decimal("10000")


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
    draw.rectangle((0, 0, WIDTH, 230), fill=DEEP)
    draw.rectangle((0, 0, WIDTH, 6), fill=ACCENT)
    draw.text((64, 34), "一人短剧厂牌 · 政策个案", font=font(20), fill=LABEL, anchor="lt")
    draw.text((64, 66), "904万，怎么算出来的", font=font(50, title=True), fill=PAPER, anchor="lt")
    draw.text(
        (64, 136),
        "横琴首批微短剧扶持资金公示",
        font=font(22),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, 180),
        "据横琴公示 11-30、办法第八条、申报通知 10-14 绘制",
        font=font(15),
        fill=LABEL,
        anchor="lt",
    )

    # ── Public notice card ──
    cx1, cy1, cx2, cy2 = 64, 258, 1016, 478
    draw.rounded_rectangle((cx1, cy1, cx2, cy2), radius=10, fill=CARD, outline=RULE, width=2)
    draw.rectangle((cx1, cy1, cx2, cy1 + 7), fill=DEEP)
    draw.text((cx1 + 24, cy1 + 18), "公 示 单 / 2026 年度第一批次", font=font(15), fill=MUTED, anchor="lt")
    draw.text(
        (cx1 + 24, cy1 + 42),
        "9,042,845.67 元",
        font=font(42, title=True),
        fill=ACCENT,
        anchor="lt",
    )
    draw.text(
        (cx1 + 24, cy1 + 100),
        "拟补贴 · 约 904.28 万元",
        font=font(18),
        fill=INK,
        anchor="lt",
    )
    draw.text(
        (cx1 + 24, cy1 + 134),
        "公示期 2026-11-30 至 12-09",
        font=font(15),
        fill=MUTED,
        anchor="lt",
    )
    draw.text(
        (cx1 + 24, cy1 + 170),
        "公示附件只有 1 行",
        font=font(13),
        fill=MUTED,
        anchor="lt",
    )

    draw.line((620, cy1 + 22, 620, cy2 - 22), fill=RULE, width=2)
    rx = 650
    draw.text((rx, cy1 + 22), "通过企业", font=font(14), fill=MUTED, anchor="lt")
    draw.text((rx, cy1 + 42), "1 家", font=font(28, bold=True), fill=INK, anchor="lt")
    draw.text((rx, cy1 + 88), "专题", font=font(14), fill=MUTED, anchor="lt")
    draw.text((rx, cy1 + 108), "置景装修补助", font=font(22, bold=True), fill=INK, anchor="lt")
    draw.text((rx, cy1 + 152), "审核", font=font(14), fill=MUTED, anchor="lt")
    draw.text((rx, cy1 + 172), "通过", font=font(22, bold=True), fill=GOOD, anchor="lt")

    # ── Reverse calculation ──
    draw.text((64, 510), "反算：904 万从哪来", font=font(22, bold=True), fill=TEAL, anchor="lt")

    bar_top, bar_bottom = 617, 643
    x0, x1 = 100, 980
    scale = (x1 - x0) / 5000.0
    x_threshold = x0 + 4000 * scale
    x_actual = x0 + float(BASE_WAN) * scale
    x_cap = x0 + 5000 * scale

    draw.rounded_rectangle((x0, bar_top, x1, bar_bottom), radius=8, fill=PALE)
    draw.rectangle((x0, bar_top, x_threshold, bar_bottom), fill=RULE)
    draw.rectangle((x_threshold, bar_top, x_actual, bar_bottom), fill=ACCENT)
    draw.rectangle((x_actual, bar_top, x_cap, bar_bottom), fill="#D7E4DF")
    draw.rounded_rectangle((x0, bar_top, x1, bar_bottom), radius=8, outline=RULE, width=2)

    for x, color in ((x_threshold, MUTED), (x_actual, ACCENT), (x_cap, MUTED)):
        draw.line((x, bar_top - 12, x, bar_bottom + 12), fill=color, width=3)

    draw.text(
        (x_actual, 572),
        f"{BASE_WAN:,.1f} 万（反算）",
        font=font(16, bold=True),
        fill=ACCENT,
        anchor="mt",
    )
    draw.text(
        (x_threshold, 660),
        "4,000 万门槛",
        font=font(14),
        fill=MUTED,
        anchor="mt",
    )
    draw.text(
        (x_cap, 660),
        "5,000 万",
        font=font(14),
        fill=MUTED,
        anchor="rt",
    )
    draw.text((x0, 660), "0", font=font(14), fill=MUTED, anchor="lt")
    draw.text(
        (x0, 682),
        "横轴为审计支出；补贴上限 1,000 万对应 5,000 万支出（20%）",
        font=font(11),
        fill=MUTED,
        anchor="lt",
    )

    # Formula card
    fx1, fy1, fx2, fy2 = 64, 700, 1016, 820
    draw.rounded_rectangle((fx1, fy1, fx2, fy2), radius=10, fill=CARD, outline=RULE, width=2)
    draw.text((88, fy1 + 14), "审计支出（反算）", font=font(15), fill=MUTED, anchor="lt")
    draw.text((232, fy1 + 10), f"{BASE_WAN:,.1f} 万", font=font(30, bold=True), fill=INK, anchor="lt")
    draw.text((420, fy1 + 14), "× 20%", font=font(24, bold=True), fill=ACCENT, anchor="lt")
    draw.text((530, fy1 + 14), "=", font=font(24), fill=INK, anchor="lt")
    draw.text((566, fy1 + 6), f"{SUBSIDY_WAN:.2f} 万", font=font(34, bold=True), fill=ACCENT, anchor="lt")
    draw.text(
        (88, fy1 + 62),
        f"高于 4,000 万门槛 {ABOVE_THRESHOLD_WAN:.1f} 万 · 低于 1,000 万上限 {CAP_GAP_WAN:.1f} 万",
        font=font(16),
        fill=INK,
        anchor="lt",
    )
    draw.text(
        (88, fy1 + 92),
        "4,521.4 万是反算，不是公示披露的审计数",
        font=font(14),
        fill=ACCENT,
        anchor="lt",
    )

    # ── First batch ──
    draw.text((64, 850), "首批只开了置景装修一个口子", font=font(22, bold=True), fill=TEAL, anchor="lt")

    lx1, ly1, lx2, ly2 = 64, 890, 520, 1040
    draw.rounded_rectangle((lx1, ly1, lx2, ly2), radius=10, fill=CARD, outline=RULE, width=2)
    draw.rectangle((lx1, ly1, lx2, ly1 + 7), fill=ACCENT)
    draw.text((lx1 + 24, ly1 + 18), "已开", font=font(15, bold=True), fill=ACCENT, anchor="lt")
    draw.text((lx1 + 24, ly1 + 44), "置景装修补助", font=font(24, bold=True), fill=INK, anchor="lt")
    draw.text((lx1 + 24, ly1 + 84), "申报 10/14—11/13", font=font(15), fill=MUTED, anchor="lt")
    draw.text(
        (lx1 + 24, ly1 + 112),
        "实际支出 20% · 最高 1,000 万",
        font=font(14),
        fill=MUTED,
        anchor="lt",
    )

    rx1, ry1, rx2, ry2 = 544, 890, 1016, 1040
    draw.rounded_rectangle((rx1, ry1, rx2, ry2), radius=10, fill=CARD, outline=RULE, width=2)
    draw.rectangle((rx1, ry1, rx2, ry1 + 7), fill=MUTED)
    draw.text((rx1 + 24, ry1 + 18), "未开", font=font(15, bold=True), fill=WARN, anchor="lt")
    draw.text(
        (rx1 + 24, ry1 + 44),
        "企业培育、剧本、取景、翻译、技术创新等",
        font=font(17),
        fill=INK,
        anchor="lt",
    )
    draw.text((rx1 + 24, ry1 + 84), "其他专项资金另行通知", font=font(15), fill=MUTED, anchor="lt")
    draw.text(
        (rx1 + 24, ry1 + 112),
        "公示未给申报总数与未通过原因",
        font=font(14),
        fill=MUTED,
        anchor="lt",
    )

    draw.text(
        (64, 1062),
        "名单只有 1 家通过；拟补贴不等于已拨付。",
        font=font(16),
        fill=INK,
        anchor="lt",
    )

    # ── Bottom band ──
    band_top = 1100
    draw.rectangle((0, band_top, WIDTH, 1280), fill=DEEP)
    draw.text((64, band_top + 18), "对一人公司", font=font(15), fill=LABEL, anchor="lt")
    draw.text((64, band_top + 42), "这条基本不适用", font=font(30, title=True), fill=PAPER, anchor="lt")
    draw.text(
        (64, band_top + 92),
        "原有建筑改建、园区运营主体、超 4,000 万支出、专项审计、已投入使用",
        font=font(16),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 122),
        "小团队可等剧本、取景、翻译、AI 工具窗口",
        font=font(16),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text((64, band_top + 154), "不构成申报建议", font=font(13), fill=LABEL, anchor="lt")

    draw.text(
        (64, 1300),
        "一人短剧厂牌整理｜据横琴公示 11-30、办法第八条、申报通知 10-14 绘制",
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

    cd.text((450, 28), "一人短剧厂牌 · 政策个案", font=font(17), fill=LABEL, anchor="mt")
    cd.text((450, 56), "904万", font=font(82, title=True), fill=PAPER, anchor="mt")
    cd.text((450, 158), "只补了一个口子", font=font(42, title=True), fill=ACCENT, anchor="mt")
    cd.line((330, 220, 570, 220), fill=ACCENT, width=3)
    cd.text((450, 236), "横琴首批微短剧扶持公示", font=font(21), fill="#C7CFD1", anchor="mt")
    cd.text((450, 274), "1 家企业 · 置景装修 · 拟补贴", font=font(16), fill=LABEL, anchor="mt")
    cd.text((450, 310), "拟补贴不等于已拨付", font=font(15), fill=LABEL, anchor="mt")
    cover.save(COVER, optimize=True)

    # ── Width checks ──
    check = ImageDraw.Draw(image)
    checks = [
        ("904万，怎么算出来的", font(50, title=True), 950),
        ("横琴首批微短剧扶持资金公示", font(22), 950),
        ("据横琴公示 11-30、办法第八条、申报通知 10-14 绘制", font(15), 950),
        ("9,042,845.67 元", font(42, title=True), 520),
        ("拟补贴 · 约 904.28 万元", font(18), 520),
        ("公示期 2026-11-30 至 12-09", font(15), 520),
        ("置景装修补助", font(22, bold=True), 330),
        ("反算：904 万从哪来", font(22, bold=True), 950),
        ("4,521.4 万（反算）", font(16, bold=True), 240),
        ("4,000 万门槛", font(14), 200),
        ("5,000 万", font(14), 200),
        ("横轴为审计支出；补贴上限 1,000 万对应 5,000 万支出（20%）", font(11), 880),
        ("审计支出（反算）", font(15), 140),
        ("4,521.4 万", font(30, bold=True), 180),
        ("× 20%", font(24, bold=True), 100),
        ("904.28 万", font(34, bold=True), 220),
        ("高于 4,000 万门槛 521.4 万 · 低于 1,000 万上限 95.7 万", font(16), 928),
        ("4,521.4 万是反算，不是公示披露的审计数", font(14), 928),
        ("首批只开了置景装修一个口子", font(22, bold=True), 950),
        ("企业培育、剧本、取景、翻译、技术创新等", font(17), 448),
        ("公示未给申报总数与未通过原因", font(14), 448),
        ("名单只有 1 家通过；拟补贴不等于已拨付。", font(16), 950),
        ("原有建筑改建、园区运营主体、超 4,000 万支出、专项审计、已投入使用", font(16), 950),
        ("小团队可等剧本、取景、翻译、AI 工具窗口", font(16), 950),
        ("一人短剧厂牌整理｜据横琴公示 11-30、办法第八条、申报通知 10-14 绘制", font(13), 950),
        ("只补了一个口子", font(42, title=True), 383),
        ("横琴首批微短剧扶持公示", font(21), 383),
        ("1 家企业 · 置景装修 · 拟补贴", font(16), 383),
        ("拟补贴不等于已拨付", font(15), 383),
        ("一人短剧厂牌 · 政策个案", font(17), 383),
    ]
    for text, f, limit in checks:
        width = check.textlength(text, font=f)
        print(f"{width:7.1f} / {limit}  {text[:34]}")
        assert width <= limit, text

    print(f"saved {OUTPUT.name} {image.size}")
    print(f"saved {COVER.name} {cover.size}")
    print(f"base={BASE} base_wan={BASE_WAN:.4f} subsidy_wan={SUBSIDY_WAN:.4f}")


if __name__ == "__main__":
    main()
