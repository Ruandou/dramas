"""Render the 2,000-yuan labour-invoice explainer and cover for article 161."""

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

HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
OUTPUT = Path(__file__).with_name("161_图1_劳务单_1080.png")
COVER = Path(__file__).with_name("封面_161_2000元_20261130_900x383.png")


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
    draw.text((64, 36), "一人短剧厂牌 · 劳务个案", font=font(20), fill=LABEL, anchor="lt")
    draw.text((64, 72), "一张2000元的劳务单", font=font(54, title=True), fill=PAPER, anchor="lt")
    draw.text(
        (64, 150),
        "两天，约100场；8月上线，11月30日到账",
        font=font(22),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, 200),
        "据九派新闻与快科技公开报道绘制｜受访者与项目方口径",
        font=font(16),
        fill=LABEL,
        anchor="lt",
    )

    # ── Timeline ──
    draw.text((64, 270), "时间线：戏拍完，钱没有跟着杀青", font=font(22, bold=True), fill=TEAL, anchor="lt")
    line_y = 400
    draw.line((92, line_y, 988, line_y), fill=RULE, width=3)
    points = [
        (120, "6/22", "定妆", True, "上午定妆"),
        (330, "6/23", "开拍", False, "两天约100场"),
        (540, "8月", "上线", True, "片酬未结"),
        (750, "11/24", "回应", False, "出品方确认角色"),
        (960, "11/30", "到账", True, "制片承诺垫付"),
    ]
    for x, date, event, above, note in points:
        color = ACCENT if date == "11/30" else INK
        draw.ellipse((x - 9, line_y - 9, x + 9, line_y + 9), fill=color)
        if date == "11/30":
            draw.ellipse((x - 15, line_y - 15, x + 15, line_y + 15), outline=ACCENT, width=2)
        if above:
            draw.text((x, line_y - 90), date, font=font(19, bold=True), fill=color, anchor="mt")
            draw.text((x, line_y - 62), event, font=font(16), fill=INK, anchor="mt")
            draw.text((x, line_y - 38), note, font=font(13), fill=MUTED, anchor="mt")
        else:
            draw.text((x, line_y + 24), date, font=font(19, bold=True), fill=color, anchor="mt")
            draw.text((x, line_y + 52), event, font=font(16), fill=INK, anchor="mt")
            draw.text((x, line_y + 76), note, font=font(13), fill=MUTED, anchor="mt")

    # ── Receipt ──
    draw.text((64, 492), "把这张单子拆开", font=font(22, bold=True), fill=TEAL, anchor="lt")

    rx1, ry1, rx2, ry2 = 64, 530, 600, 1010
    draw.rounded_rectangle((rx1, ry1, rx2, ry2), radius=10, fill=CARD, outline=RULE, width=2)
    draw.rectangle((rx1, ry1, rx2, ry1 + 7), fill=DEEP)
    draw.text((rx1 + 28, ry1 + 22), "劳 务 单 / 个 案", font=font(16), fill=MUTED, anchor="lt")
    draw.text((rx1 + 28, ry1 + 48), "2,000 元", font=font(54, title=True), fill=ACCENT, anchor="lt")
    draw.text((rx1 + 28, ry1 + 112), "《重生85，BUG系统超靠谱》男主角", font=font(14), fill=MUTED, anchor="lt")
    draw.line((rx1 + 28, ry1 + 140, rx2 - 28, ry1 + 140), fill=RULE, width=2)

    rows = [
        ("拍摄", "6月23日起，两天"),
        ("场次", "约100场（首日54场）"),
        ("单价", "1,000元 / 天"),
        ("合计", "2,000元"),
    ]
    y = ry1 + 154
    for key, value in rows:
        draw.text((rx1 + 28, y), key, font=font(16), fill=MUTED, anchor="lt")
        draw.text((rx1 + 108, y - 2), value, font=font(18, bold=True), fill=INK, anchor="lt")
        y += 36

    draw.line((rx1 + 28, ry1 + 296, rx2 - 28, ry1 + 296), fill=RULE, width=2)
    rows2 = [
        ("项目", "龙萦影视（出品方之一）"),
        ("承制", "海南一诺文化传媒"),
        ("对接", "制片 / 统筹"),
    ]
    y = ry1 + 308
    for key, value in rows2:
        draw.text((rx1 + 28, y), key, font=font(15), fill=MUTED, anchor="lt")
        draw.text((rx1 + 108, y - 1), value, font=font(16), fill=INK, anchor="lt")
        y += 34

    draw.text((rx1 + 28, ry1 + 414), "付款日：未披露", font=font(16, bold=True), fill=ACCENT, anchor="lt")

    # Red stamp
    stamp = Image.new("RGBA", (182, 128), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stamp)
    sd.rounded_rectangle((4, 4, 178, 124), radius=10, outline=ACCENT, width=3)
    sd.text((91, 14), "11·30", font=font(24, bold=True), fill=ACCENT, anchor="mt")
    sd.text((91, 46), "已到账", font=font(30, bold=True), fill=ACCENT, anchor="mt")
    sd.text((91, 88), "先行垫付待核实", font=font(10), fill=ACCENT, anchor="mt")
    stamp = stamp.rotate(-8, expand=True, resample=Image.BICUBIC)
    image.paste(stamp, (rx2 - 190, ry2 - 168), stamp)

    # ── Missing fields ──
    mx = 636
    draw.text((mx, 530), "这张单子缺的三行", font=font(22, bold=True), fill=TEAL, anchor="lt")
    draw.line((mx, 572, mx + 380, 572), fill=RULE, width=2)
    missing = [
        ("01", "谁签", "合同文本未披露"),
        ("02", "谁付", "最终付款人未披露"),
        ("03", "何时付", "是否约定日期未披露"),
    ]
    y = 596
    for num, head, note in missing:
        draw.text((mx, y), num, font=font(15, bold=True), fill=ACCENT, anchor="lt")
        draw.text((mx + 46, y - 6), head, font=font(26, bold=True), fill=INK, anchor="lt")
        draw.text((mx + 46, y + 34), note, font=font(15), fill=MUTED, anchor="lt")
        y += 104

    draw.rectangle((mx, 920, mx + 5, 990), fill=ACCENT)
    draw.text(
        (mx + 22, 920),
        "到账的解释是“先行垫付”；",
        font=font(16),
        fill=INK,
        anchor="lt",
    )
    draw.text(
        (mx + 22, 950),
        "垫付之后向谁追，报道没有答案。",
        font=font(16),
        fill=INK,
        anchor="lt",
    )

    # ── Bottom band ──
    band_top = 1045
    draw.rectangle((0, band_top, WIDTH, 1260), fill=DEEP)
    draw.text((64, band_top + 26), "到账，不等于账清了", font=font(30, title=True), fill=PAPER, anchor="lt")

    draw.text((64, band_top + 82), "能确认", font=font(17, bold=True), fill=GOOD, anchor="lt")
    left_lines = [
        "6月拍摄两天，约100场，合计2000元",
        "8月剧上线，片酬未结",
        "11月30日，本人称2000元已到账",
    ]
    y = band_top + 110
    for line in left_lines:
        draw.text((64, y), "· " + line, font=font(15), fill=PAPER, anchor="lt")
        y += 26

    draw.text((570, band_top + 82), "不能确认", font=font(17, bold=True), fill=WARN, anchor="lt")
    right_lines = [
        "谁最终支付，是否由制片人员垫付",
        "是否约定过付款日期",
        "行业欠薪比例；AI是否是欠薪原因",
    ]
    y = band_top + 110
    for line in right_lines:
        draw.text((570, y), "· " + line, font=font(15), fill=PAPER, anchor="lt")
        y += 26

    draw.text(
        (64, band_top + 194),
        "个案材料，不能当行业统计；AI冲击与欠薪是两条线。",
        font=font(14),
        fill=LABEL,
        anchor="lt",
    )

    # ── Footer ──
    draw.text(
        (64, 1288),
        "一人短剧厂牌整理｜据九派新闻 11-30 10:59、快科技 11-30 16:08 绘制",
        font=font(14),
        fill=MUTED,
        anchor="lt",
    )

    image.save(OUTPUT, optimize=True)

    # ── Cover 900×383, central 383×383 safe zone ──
    cw, ch = 900, 383
    cover = Image.new("RGB", (cw, ch), DEEP)
    cd = ImageDraw.Draw(cover)
    cd.rectangle((0, 0, cw, 6), fill=ACCENT)

    # Decorative ledger rules outside the central crop.
    for x in (70, 830):
        cd.line((x, 40, x, 340), fill="#33454B", width=2)
        for yy in (80, 140, 200, 260, 320):
            cd.line((x, yy, x + 28, yy), fill="#33454B", width=2)

    cd.text((450, 30), "一人短剧厂牌 · 劳务个案", font=font(17), fill=LABEL, anchor="mt")
    cd.text((450, 62), "2000元", font=font(82, title=True), fill=PAPER, anchor="mt")
    cd.text((450, 160), "拖了5个月", font=font(42, title=True), fill=ACCENT, anchor="mt")
    cd.line((330, 220, 570, 220), fill=ACCENT, width=3)
    cd.text((450, 236), "短剧男主角两天约百场戏", font=font(21), fill="#C7CFD1", anchor="mt")
    cd.text((450, 276), "片酬到账，账没算清", font=font(17), fill=LABEL, anchor="mt")
    cover.save(COVER, optimize=True)

    # ── Width checks ──
    check = ImageDraw.Draw(image)
    checks = [
        ("一张2000元的劳务单", font(54, title=True), 950),
        ("两天，约100场；8月上线，11月30日到账", font(22), 950),
        ("据九派新闻与快科技公开报道绘制｜受访者与项目方口径", font(16), 950),
        ("时间线：戏拍完，钱没有跟着杀青", font(22, bold=True), 950),
        ("《重生85，BUG系统超靠谱》男主角", font(15), 470),
        ("龙萦影视（出品方之一）", font(17), 390),
        ("海南一诺文化传媒", font(17), 390),
        ("制片 / 统筹", font(17), 390),
        ("到账的解释是“先行垫付”；", font(16), 390),
        ("垫付之后向谁追，报道没有答案。", font(16), 390),
        ("6月拍摄两天，约100场，合计2000元", font(15), 480),
        ("谁最终支付，是否由制片人员垫付", font(15), 450),
        ("行业欠薪比例；AI是否是欠薪原因", font(15), 450),
        ("个案材料，不能当行业统计；AI冲击与欠薪是两条线。", font(14), 950),
        ("一人短剧厂牌整理｜据九派新闻 11-30 10:59、快科技 11-30 16:08 绘制", font(14), 950),
        ("拖了5个月", font(42, title=True), 383),
        ("短剧男主角两天约百场戏", font(21), 383),
        ("片酬到账，账没算清", font(17), 383),
        ("一人短剧厂牌 · 劳务个案", font(17), 383),
    ]
    for text, f, limit in checks:
        width = check.textlength(text, font=f)
        print(f"{width:7.1f} / {limit}  {text[:30]}")
        assert width <= limit, text

    print(f"saved {OUTPUT.name} {image.size}")
    print(f"saved {COVER.name} {cover.size}")


if __name__ == "__main__":
    main()
