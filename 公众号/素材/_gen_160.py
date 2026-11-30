"""Render the account-vs-project explainer graphic and cover for article 160."""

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
OUTPUT = Path(__file__).with_name("160_图1_两种算法_1080.png")
COVER = Path(__file__).with_name("封面_160_账号生意_20261130_900x383.png")


def font(size, *, title=False, bold=False):
    if title and SONGTI.is_file():
        return ImageFont.truetype(str(SONGTI), size, index=0)
    if HIRAGINO.is_file():
        return ImageFont.truetype(str(HIRAGINO), size, index=2 if bold else 0)
    raise FileNotFoundError("Chinese font not found")


def arrow(draw, x, y1, y2, color=RULE):
    draw.line((x, y1, x, y2 - 6), fill=color, width=2)
    draw.polygon((x - 5, y2 - 8, x + 5, y2 - 8, x, y2), fill=color)


def main():
    image = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(image)

    # ── Header ──
    draw.rectangle((0, 0, WIDTH, 250), fill=DEEP)
    draw.rectangle((0, 0, WIDTH, 6), fill=ACCENT)
    draw.text((64, 38), "一人短剧厂牌 · 公司样本", font=font(21), fill=LABEL, anchor="lt")
    draw.text((64, 76), "两种算法", font=font(56, title=True), fill=PAPER, anchor="lt")
    draw.text((64, 154), "一部剧的生意，还是一个号的生意", font=font(27), fill="#C7CFD1", anchor="lt")
    draw.text(
        (64, 206),
        "据 DataEye 研究院专访 OST 传媒李振杰（受访者口径）",
        font=font(17),
        fill=LABEL,
        anchor="lt",
    )

    # ── Section 1: two units ──
    draw.text((64, 286), "先看单元：一部剧，还是一个号", font=font(22, bold=True), fill=TEAL, anchor="lt")

    top, h, w = 326, 360, 472
    cards = [
        (
            64,
            "投流短剧",
            "项目逻辑：一部剧，一次回收",
            ["一部剧", "投流买量，测回收", "爆款后批量复刻"],
            "关键：资金 + 投放能力",
            ACCENT,
        ),
        (
            544,
            "AI 剧情号",
            "账号逻辑：一个号，长期更新",
            ["一个号", "周更 15 分钟", "商单 / 结算 / IP"],
            "关键：内容 + 账号单元",
            TEAL,
        ),
    ]
    for x, name, sub, steps, foot, color in cards:
        draw.rounded_rectangle((x, top, x + w, top + h), radius=10, outline=RULE, width=2, fill=CARD)
        draw.rectangle((x + 28, top + 24, x + 34, top + 78), fill=color)
        draw.text((x + 50, top + 20), name, font=font(32, bold=True), fill=INK, anchor="lt")
        draw.text((x + 50, top + 64), sub, font=font(18), fill=MUTED, anchor="lt")
        draw.line((x + 28, top + 104, x + w - 28, top + 104), fill=RULE, width=2)

        y = top + 124
        for i, text in enumerate(steps):
            draw.rounded_rectangle((x + 28, y, x + w - 28, y + 54), radius=6, fill=PALE)
            draw.ellipse((x + 31, y + 14, x + 57, y + 40), fill=color)
            draw.text((x + 44, y + 27), str(i + 1), font=font(14, bold=True), fill=PAPER, anchor="mm")
            draw.text((x + 68, y + 15), text, font=font(20, bold=True), fill=INK, anchor="lt")
            if i < 2:
                arrow(draw, x + 44, y + 55, y + 71)
            y += 72

        draw.text((x + 28, top + 328), foot, font=font(17, bold=True), fill=color, anchor="lt")

    # ── Section 2: staffing and cost ──
    draw.text((64, 720), "OST 的配置：人跟着账号类型走", font=font(22, bold=True), fill=TEAL, anchor="lt")

    metrics = [
        ("约100人", "全公司做 AI 内容", "60–70 人剧情团队", "起号阶段不投流"),
        ("200+ 个号", "签约 + 孵化", "2 / 3 / 10 人配置", "旧口径 1.5–2 万"),
        ("15 分钟", "单集，周更", "月产能 60 分钟+", "甜笑镜头抽 10–12 次"),
    ]
    mtop, mh, mw = 760, 180, 296
    for i, (big, line1, line2, line3) in enumerate(metrics):
        x = 64 + i * 324
        draw.rounded_rectangle((x, mtop, x + mw, mtop + mh), radius=10, outline=RULE, width=2, fill=CARD)
        draw.text((x + 24, mtop + 18), big, font=font(34, bold=True), fill=ACCENT, anchor="lt")
        draw.text((x + 24, mtop + 72), line1, font=font(17), fill=MUTED, anchor="lt")
        draw.text((x + 24, mtop + 102), line2, font=font(17, bold=True), fill=INK, anchor="lt")
        draw.text((x + 24, mtop + 138), line3, font=font(16), fill=TEAL, anchor="lt")

    draw.text(
        (64, 956),
        "注：成本为不含人工口径；涨粉、商单为受访者口径。",
        font=font(15),
        fill=MUTED,
        anchor="lt",
    )

    # ── Bottom band ──
    band_top, band_bottom = 1000, 1235
    draw.rectangle((0, band_top, WIDTH, band_bottom), fill=DEEP)
    draw.rectangle((64, band_top + 28, 72, band_top + 122), fill=ACCENT)
    draw.text(
        (96, band_top + 22),
        "能抄的是单元，不是 200 多个号",
        font=font(30, title=True),
        fill=PAPER,
        anchor="lt",
    )
    draw.text(
        (96, band_top + 70),
        "账号生意的算法：先算一个号，再谈矩阵",
        font=font(19),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text((96, band_top + 112), "可迁移", font=font(17, bold=True), fill=GOOD, anchor="lt")
    draw.text((96, band_top + 138), "账号单元 · 周更节奏", font=font(16), fill=PAPER, anchor="lt")
    draw.text((96, band_top + 164), "成本上限 · 商单消化", font=font(16), fill=PAPER, anchor="lt")
    draw.text((600, band_top + 112), "别照搬", font=font(17, bold=True), fill=WARN, anchor="lt")
    draw.text((600, band_top + 138), "百人团队 · 十年 MCN", font=font(16), fill=PAPER, anchor="lt")
    draw.text((600, band_top + 164), "200 多个号 · 真人剧积累", font=font(16), fill=PAPER, anchor="lt")
    draw.text(
        (96, band_top + 198),
        "数字为受访者口径；收入、播放量、商单金额未披露。",
        font=font(15),
        fill=LABEL,
        anchor="lt",
    )

    # ── Footer ──
    draw.text(
        (64, 1285),
        "一人短剧厂牌整理｜据公开专访绘制，非 OST 官方数据",
        font=font(16),
        fill=MUTED,
        anchor="lt",
    )

    image.save(OUTPUT, optimize=True)

    # ── Cover 900×383, central 383×383 safe zone ──
    cw, ch = 900, 383
    cover = Image.new("RGB", (cw, ch), DEEP)
    cd = ImageDraw.Draw(cover)
    cd.rectangle((0, 0, cw, 6), fill=ACCENT)
    for cx, cy in [(92, 300), (150, 300), (208, 300)]:
        cd.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), outline="#5F7278", width=2)
    cd.line((104, 300, 138, 300), fill="#5F7278", width=2)
    cd.line((162, 300, 196, 300), fill="#5F7278", width=2)
    for cx, cy in [(692, 74), (750, 74), (808, 74)]:
        cd.rectangle((cx - 13, cy - 9, cx + 13, cy + 9), outline="#5F7278", width=2)
    cd.line((705, 74, 737, 74), fill="#5F7278", width=2)
    cd.line((763, 74, 795, 74), fill="#5F7278", width=2)

    cd.text((450, 40), "一人短剧厂牌 · 公司样本", font=font(18), fill=LABEL, anchor="mt")
    cd.text((450, 76), "200多个AI剧情号", font=font(40, title=True), fill=PAPER, anchor="mt")
    cd.text((450, 124), "起号不投流", font=font(40, title=True), fill=PAPER, anchor="mt")
    cd.line((330, 188, 570, 188), fill=ACCENT, width=3)
    cd.text((450, 204), "账号生意，不是项目生意", font=font(23), fill="#C7CFD1", anchor="mt")
    cd.text((450, 250), "5月入局 · 周更15分钟", font=font(18), fill=LABEL, anchor="mt")
    cd.text((450, 282), "1.5 万已做不下来（不含人工）", font=font(16), fill="#9EADB2", anchor="mt")
    cover.save(COVER, optimize=True)

    # ── Width checks ──
    check = ImageDraw.Draw(image)
    checks = [
        ("两种算法", font(56, title=True), 950),
        ("一部剧的生意，还是一个号的生意", font(27), 950),
        ("据 DataEye 研究院专访 OST 传媒李振杰（受访者口径）", font(17), 950),
        ("先看单元：一部剧，还是一个号", font(22, bold=True), 950),
        ("项目逻辑：一部剧，一次回收", font(18), 400),
        ("账号逻辑：一个号，长期更新", font(18), 400),
        ("投流买量，测回收", font(20, bold=True), 370),
        ("爆款后批量复刻", font(20, bold=True), 370),
        ("商单 / 结算 / IP", font(20, bold=True), 370),
        ("关键：资金 + 投放能力", font(17, bold=True), 416),
        ("关键：内容 + 账号单元", font(17, bold=True), 416),
        ("OST 的配置：人跟着账号类型走", font(22, bold=True), 950),
        ("约100人", font(34, bold=True), 248),
        ("旧口径 1.5–2 万", font(16), 248),
        ("甜笑镜头抽 10–12 次", font(16), 248),
        ("注：成本为不含人工口径；涨粉、商单为受访者口径。", font(15), 950),
        ("能抄的是单元，不是 200 多个号", font(30, title=True), 900),
        ("账号生意的算法：先算一个号，再谈矩阵", font(19), 900),
        ("200 多个号 · 真人剧积累", font(16), 400),
        ("数字为受访者口径；收入、播放量、商单金额未披露。", font(15), 900),
        ("一人短剧厂牌整理｜据公开专访绘制，非 OST 官方数据", font(16), 950),
        ("200多个AI剧情号", font(40, title=True), 360),
        ("起号不投流", font(40, title=True), 360),
        ("账号生意，不是项目生意", font(23), 360),
        ("1.5 万已做不下来（不含人工）", font(16), 360),
    ]
    for text, f, limit in checks:
        width = check.textlength(text, font=f)
        print(f"{width:7.1f} / {limit}  {text[:28]}")
        assert width <= limit, text

    print(f"saved {OUTPUT.name} {image.size}")
    print(f"saved {COVER.name} {cover.size}")


if __name__ == "__main__":
    main()
