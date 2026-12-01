"""Render the 164 8-platform test explainer and cover."""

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
OUTPUT = Path(__file__).with_name("164_图1_8平台_1080.png")
COVER = Path(__file__).with_name("封面_164_8平台_900x383.png")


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
    draw.text((64, 34), "一人短剧厂牌 · 实测复盘", font=font(20), fill=LABEL, anchor="lt")
    draw.text((64, 66), "8个平台，谁在按暂停", font=font(50, title=True), fill=PAPER, anchor="lt")
    draw.text(
        (64, 136),
        "1 个有“时间管理”，7 个未见休息提醒",
        font=font(22),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, 180),
        "新京报贝壳财经 11-24—11-30 实测；成人普通模式，记者短时段测试",
        font=font(15),
        fill=LABEL,
        anchor="lt",
    )

    # ── Red fruit timeline ──
    draw.text((64, 260), "红果短剧：时间锁只锁一次", font=font(22, bold=True), fill=TEAL, anchor="lt")
    draw.text((64, 290), "本次测试：单日设 30 分钟 + 密码", font=font(13), fill=MUTED, anchor="lt")

    cards = [
        (64, "01 设置", "30 分钟", "单日时长 + 密码", INK),
        (386, "02 触发", "输密码", "约 30 分钟后提示", INK),
        (708, "03 解锁", "只锁一次", "再 30 分钟未再锁定", ACCENT),
    ]
    for x, label, big, small, color in cards:
        draw.rounded_rectangle((x, 312, x + 306, 470), radius=10, fill=CARD, outline=RULE, width=2)
        draw.rectangle((x, 312, x + 306, 319), fill=color)
        draw.text((x + 22, 332), label, font=font(14), fill=MUTED, anchor="lt")
        draw.text((x + 22, 360), big, font=font(32, bold=True), fill=color, anchor="lt")
        draw.text((x + 22, 424), small, font=font(15), fill=INK, anchor="lt")

    # ── Seven platforms ──
    draw.text(
        (64, 500),
        "另外 7 个：约 1 小时 + 零点前后，未见提醒",
        font=font(22, bold=True),
        fill=TEAL,
        anchor="lt",
    )
    chips = [
        ("河马剧场", 64, 538),
        ("喜番短剧", 300, 538),
        ("红果漫剧", 536, 538),
        ("火龙漫剧", 772, 538),
        ("绿泡泡短剧", 64, 610),
        ("恋曲短剧", 300, 610),
        ("掌读短剧", 536, 610),
    ]
    for name, x, y in chips:
        draw.rounded_rectangle((x, y, x + 216, y + 56), radius=8, fill=CARD, outline=RULE, width=2)
        draw.text((x + 16, y + 9), name, font=font(17, bold=True), fill=INK, anchor="lt")
        draw.text((x + 16, y + 33), "未见", font=font(14), fill=ACCENT, anchor="lt")
    draw.text(
        (64, 678),
        "成人普通模式；各看约 1 小时，零点前后再看约 1 小时",
        font=font(13),
        fill=MUTED,
        anchor="lt",
    )

    # ── Minor mode ──
    draw.text((64, 708), "未成年人模式：22:00—06:00 禁用", font=font(22, bold=True), fill=TEAL, anchor="lt")

    draw.rounded_rectangle((64, 744, 540, 876), radius=10, fill=CARD, outline=RULE, width=2)
    draw.rectangle((64, 744, 540, 751), fill=TEAL)
    draw.text((84, 762), "4 款 App 自动锁 1 小时", font=font(20, bold=True), fill=INK, anchor="lt")
    draw.text((84, 798), "红果短剧 / 红果漫剧 / 火龙 / 喜番", font=font(15), fill=INK, anchor="lt")
    draw.text((84, 826), "默认单日 1 小时，需监护人密码", font=font(14), fill=MUTED, anchor="lt")
    draw.text((84, 850), "22:00—06:00 禁用", font=font(14), fill=MUTED, anchor="lt")

    draw.rounded_rectangle((556, 744, 1016, 876), radius=10, fill=CARD, outline=RULE, width=2)
    draw.rectangle((556, 744, 1016, 751), fill=ACCENT)
    draw.text((576, 762), "河马：有时段，未自动锁", font=font(20, bold=True), fill=INK, anchor="lt")
    draw.text((576, 798), "3 个小程序：依赖微信模式", font=font(15), fill=INK, anchor="lt")
    draw.text((576, 826), "微信开启后，小程序才受限", font=font(14), fill=MUTED, anchor="lt")
    draw.text((576, 850), "强限制主要给未成年人", font=font(14), fill=ACCENT, anchor="lt")

    draw.text(
        (64, 888),
        "成人普通模式没有同等强限制：只有提醒、可自设的时间锁，或者没有",
        font=font(14),
        fill=ACCENT,
        anchor="lt",
    )

    # ── Three numbers ──
    draw.text((64, 920), "三个数，三种口径", font=font(22, bold=True), fill=TEAL, anchor="lt")
    stats = [
        (64, "2025-12 · 人均单日", "129", "分钟", "微短剧应用；超过长视频"),
        (386, "2025-12 · 用户规模", "6.64", "亿", "占网民 59%"),
        (708, "2026-10 · 同比增量", "+89", "亿小时", "短剧贡献 65%"),
    ]
    for x, label, number, unit, note in stats:
        draw.rounded_rectangle((x, 956, x + 306, 1080), radius=10, fill=CARD, outline=RULE, width=2)
        draw.text((x + 20, 972), label, font=font(13), fill=MUTED, anchor="lt")
        number_font = font(36, bold=True)
        unit_font = font(16, bold=True)
        number_width = draw.textlength(number, font=number_font)
        unit_width = draw.textlength(unit, font=unit_font)
        assert number_width + 8 + unit_width <= 266, (number, unit)
        draw.text((x + 20, 1034), number, font=number_font, fill=INK, anchor="ls")
        draw.text((x + 28 + number_width, 1034), unit, font=unit_font, fill=TEAL, anchor="ls")
        draw.text((x + 20, 1050), note, font=font(13), fill=MUTED, anchor="lt")

    draw.text(
        (64, 1090),
        "日期与分母不同，不能相加或相除",
        font=font(13),
        fill=MUTED,
        anchor="lt",
    )

    # ── Bottom band ──
    band_top = 1110
    draw.rectangle((0, band_top, WIDTH, 1268), fill=DEEP)
    draw.text(
        (64, band_top + 18),
        "提醒不是强制；本次只锁一次，不等于每天只锁一次",
        font=font(30, title=True),
        fill=PAPER,
        anchor="lt",
    )
    draw.text(
        (64, band_top + 70),
        "7 个平台未见提醒，是本次测试的结果，不是永久结论",
        font=font(16),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 100),
        "报道未提及的：时间锁次日是否重置、其他版本/地区、使用时长变化",
        font=font(14),
        fill=LABEL,
        anchor="lt",
    )
    draw.text(
        (64, band_top + 126),
        "据新京报贝壳财经 2026-11-30 实测报道；本号整理",
        font=font(13),
        fill=LABEL,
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

    cd.text((450, 20), "一人短剧厂牌 · 实测复盘", font=font(15), fill=LABEL, anchor="mt")
    cd.text((450, 44), "红果只锁一次", font=font(56, title=True), fill=PAPER, anchor="mt")
    cd.text((450, 118), "8个平台实测", font=font(26), fill="#C7CFD1", anchor="mt")
    cd.text((450, 150), "7个未见提醒", font=font(26), fill=ACCENT, anchor="mt")
    cd.line((330, 190, 570, 190), fill=ACCENT, width=3)
    cd.text((450, 204), "新京报贝壳财经 11-30 实测", font=font(14), fill=LABEL, anchor="mt")
    cd.text((450, 234), "提醒不是强制", font=font(16), fill="#C7CFD1", anchor="mt")
    cd.text((450, 258), "本次只锁一次，不等于每天只锁一次", font=font(16), fill="#C7CFD1", anchor="mt")
    cd.text((450, 292), "成人普通模式 · 记者短时段测试", font=font(12), fill=LABEL, anchor="mt")
    cover.save(COVER, optimize=True)

    # ── Width checks ──
    check = ImageDraw.Draw(image)
    checks = [
        ("一人短剧厂牌 · 实测复盘", font(20), 950),
        ("8个平台，谁在按暂停", font(50, title=True), 950),
        ("1 个有“时间管理”，7 个未见休息提醒", font(22), 950),
        ("新京报贝壳财经 11-24—11-30 实测；成人普通模式，记者短时段测试", font(15), 950),
        ("红果短剧：时间锁只锁一次", font(22, bold=True), 950),
        ("本次测试：单日设 30 分钟 + 密码", font(13), 950),
        ("01 设置", font(14), 266),
        ("02 触发", font(14), 266),
        ("03 解锁", font(14), 266),
        ("30 分钟", font(32, bold=True), 266),
        ("输密码", font(32, bold=True), 266),
        ("只锁一次", font(32, bold=True), 266),
        ("单日时长 + 密码", font(15), 266),
        ("约 30 分钟后提示", font(15), 266),
        ("再 30 分钟未再锁定", font(15), 266),
        ("另外 7 个：约 1 小时 + 零点前后，未见提醒", font(22, bold=True), 950),
        ("河马剧场", font(17, bold=True), 184),
        ("喜番短剧", font(17, bold=True), 184),
        ("红果漫剧", font(17, bold=True), 184),
        ("火龙漫剧", font(17, bold=True), 184),
        ("绿泡泡短剧", font(17, bold=True), 184),
        ("恋曲短剧", font(17, bold=True), 184),
        ("掌读短剧", font(17, bold=True), 184),
        ("未见", font(14), 184),
        ("成人普通模式；各看约 1 小时，零点前后再看约 1 小时", font(13), 950),
        ("未成年人模式：22:00—06:00 禁用", font(22, bold=True), 950),
        ("4 款 App 自动锁 1 小时", font(20, bold=True), 436),
        ("红果短剧 / 红果漫剧 / 火龙 / 喜番", font(15), 436),
        ("默认单日 1 小时，需监护人密码", font(14), 436),
        ("22:00—06:00 禁用", font(14), 436),
        ("河马：有时段，未自动锁", font(20, bold=True), 420),
        ("3 个小程序：依赖微信模式", font(15), 420),
        ("微信开启后，小程序才受限", font(14), 420),
        ("强限制主要给未成年人", font(14), 420),
        ("成人普通模式没有同等强限制：只有提醒、可自设的时间锁，或者没有", font(14), 950),
        ("三个数，三种口径", font(22, bold=True), 950),
        ("2025-12 · 人均单日", font(13), 266),
        ("129", font(36, bold=True), 266),
        ("分钟", font(16, bold=True), 266),
        ("微短剧应用；超过长视频", font(13), 266),
        ("2025-12 · 用户规模", font(13), 266),
        ("6.64", font(36, bold=True), 266),
        ("亿", font(16, bold=True), 266),
        ("占网民 59%", font(13), 266),
        ("2026-10 · 同比增量", font(13), 266),
        ("+89", font(36, bold=True), 266),
        ("亿小时", font(16, bold=True), 266),
        ("短剧贡献 65%", font(13), 266),
        ("日期与分母不同，不能相加或相除", font(13), 950),
        ("提醒不是强制；本次只锁一次，不等于每天只锁一次", font(30, title=True), 950),
        ("7 个平台未见提醒，是本次测试的结果，不是永久结论", font(16), 950),
        ("报道未提及的：时间锁次日是否重置、其他版本/地区、使用时长变化", font(14), 950),
        ("据新京报贝壳财经 2026-11-30 实测报道；本号整理", font(13), 950),
        ("一人短剧厂牌整理｜图表为本号本地绘制，未复用报道配图", font(13), 950),
        ("一人短剧厂牌 · 实测复盘", font(15), 383),
        ("红果只锁一次", font(56, title=True), 383),
        ("8个平台实测", font(26), 383),
        ("7个未见提醒", font(26), 383),
        ("新京报贝壳财经 11-30 实测", font(14), 383),
        ("提醒不是强制", font(16), 383),
        ("本次只锁一次，不等于每天只锁一次", font(16), 383),
        ("成人普通模式 · 记者短时段测试", font(12), 383),
    ]
    for text, f, limit in checks:
        width = check.textlength(text, font=f)
        print(f"{width:7.1f} / {limit}  {text[:40]}")
        assert width <= limit, text

    print(f"saved {OUTPUT.name} {image.size}")
    print(f"saved {COVER.name} {cover.size}")


if __name__ == "__main__":
    main()
