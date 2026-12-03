"""Render the 171 下南洋 three-layer figure and cover."""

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
CARD = "#F8F5EE"
GRID = "#33454B"

HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
OUTPUT = Path(__file__).with_name("171_图1_下南洋三层结构_1080.png")
COVER = Path(__file__).with_name("封面_171_下南洋_900x383.png")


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
    draw.text((64, 34), "一人短剧厂牌 · 出海拆解", font=font(20), fill=LABEL, anchor="lt")
    draw.text((64, 62), "微短剧下南洋", font=font(44, title=True), fill=PAPER, anchor="lt")
    draw.text(
        (64, 132),
        "从「看中国」到「一起拍」：三层结构",
        font=font(24),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, 182),
        "来源：新华社 2026-12-03 通讯；数字为文中口径，本号未复核",
        font=font(15),
        fill=LABEL,
        anchor="lt",
    )

    # ── Layer cards ──
    draw.text((64, 268), "三层结构：从出口到落地", font=font(22, bold=True), fill=TEAL, anchor="lt")

    cards = [
        {
            "y": 310,
            "h": 180,
            "tag": "第一层 · 内容出口",
            "title": "译制剧仍占主要部分",
            "lines": [
                "海外下载前十的微短剧应用，全部具有中国背景",
                "东盟下载 7.24 亿次（前 9 个月），占全球三成以上",
            ],
        },
        {
            "y": 514,
            "h": 252,
            "tag": "第二层 · 能力出口",
            "title": "AIGC 系统 + 独立站点 + 本地团队",
            "lines": [
                "吉隆坡 Omirol AI：50 多个模型，4 天一部 3 分钟短片",
                "越南华丽播：10 余人团队，独立站从脚本到成片",
                "今年 4 部仙侠主题短剧、动漫剧，播放 1 亿次",
            ],
        },
        {
            "y": 790,
            "h": 180,
            "tag": "第三层 · 合拍与本土制作",
            "title": "本土剧占比 5%（5 月）→ 11%（9 月）",
            "lines": [
                "三层里最小的一层；占比 5%→11%，是增量，不是替代",
            ],
        },
    ]
    for c in cards:
        y, h = c["y"], c["h"]
        draw.rounded_rectangle((64, y, 1016, y + h), radius=10, fill=CARD, outline=RULE, width=2)
        draw.rectangle((64, y + 14, 70, y + h - 14), fill=TEAL)
        draw.text((92, y + 16), c["tag"], font=font(16, bold=True), fill=ACCENT, anchor="lt")
        draw.text((92, y + 46), c["title"], font=font(28, bold=True), fill=INK, anchor="lt")
        line_y = y + 92
        for line in c["lines"]:
            draw.text((92, line_y), line, font=font(17), fill=INK, anchor="lt")
            line_y += 34

    # ── Bottom band ──
    band_top = 1004
    draw.rectangle((0, band_top, WIDTH, HEIGHT), fill=DEEP)
    draw.rectangle((0, band_top, WIDTH, band_top + 6), fill=ACCENT)
    draw.text((64, band_top + 22), "本号判断", font=font(26, title=True), fill=PAPER, anchor="lt")
    draw.text(
        (64, band_top + 74),
        "AI 降的是制作门槛，不是分发和变现的门槛",
        font=font(24, title=True),
        fill="#E9B9A8",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 124),
        "1 亿次播放没有收入口径，本篇不替它算；分发渠道在下载前十的应用手里",
        font=font(15),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 152),
        "小团队 + 一套系统，能到达「10 余人、独立站、今年 4 部」的组织形态",
        font=font(15),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, 1306),
        "一人短剧厂牌整理｜图表为本号本地绘制，数据来自新华社通讯",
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

    cd.text((450, 18), "一人短剧厂牌 · 出海拆解", font=font(15), fill=LABEL, anchor="mt")
    cd.text((450, 44), "微短剧下南洋", font=font(52, title=True), fill=PAPER, anchor="mt")
    cd.text((450, 116), "译制还占大头", font=font(32, title=True), fill=ACCENT, anchor="mt")
    cd.line((330, 166, 570, 166), fill=ACCENT, width=3)
    cd.text((450, 178), "本土制作刚起步", font=font(22, title=True), fill="#E9B9A8", anchor="mt")
    cd.text((450, 216), "2026-12-03 · 新华社通讯", font=font(14), fill="#C7CFD1", anchor="mt")
    cd.text((450, 242), "东盟下载 7.24 亿次 / 本土剧 5%→11%", font=font(13), fill=LABEL, anchor="mt")
    cover.save(COVER, optimize=True)

    # ── Width checks ──
    check = ImageDraw.Draw(image)
    checks = [
        ("一人短剧厂牌 · 出海拆解", font(20), 950),
        ("微短剧下南洋", font(44, title=True), 950),
        ("从「看中国」到「一起拍」：三层结构", font(24), 950),
        ("来源：新华社 2026-12-03 通讯；数字为文中口径，本号未复核", font(15), 950),
        ("三层结构：从出口到落地", font(22, bold=True), 950),
        ("第一层 · 内容出口", font(16, bold=True), 860),
        ("译制剧仍占主要部分", font(28, bold=True), 860),
        ("海外下载前十的微短剧应用，全部具有中国背景", font(17), 860),
        ("东盟下载 7.24 亿次（前 9 个月），占全球三成以上", font(17), 860),
        ("第二层 · 能力出口", font(16, bold=True), 860),
        ("AIGC 系统 + 独立站点 + 本地团队", font(28, bold=True), 860),
        ("吉隆坡 Omirol AI：50 多个模型，4 天一部 3 分钟短片", font(17), 860),
        ("越南华丽播：10 余人团队，独立站从脚本到成片", font(17), 860),
        ("今年 4 部仙侠主题短剧、动漫剧，播放 1 亿次", font(17), 860),
        ("第三层 · 合拍与本土制作", font(16, bold=True), 860),
        ("本土剧占比 5%（5 月）→ 11%（9 月）", font(28, bold=True), 860),
        ("三层里最小的一层；占比 5%→11%，是增量，不是替代", font(17), 860),
        ("本号判断", font(26, title=True), 950),
        ("AI 降的是制作门槛，不是分发和变现的门槛", font(24, title=True), 950),
        ("1 亿次播放没有收入口径，本篇不替它算；分发渠道在下载前十的应用手里", font(15), 950),
        ("小团队 + 一套系统，能到达「10 余人、独立站、今年 4 部」的组织形态", font(15), 950),
        ("一人短剧厂牌整理｜图表为本号本地绘制，数据来自新华社通讯", font(13), 950),
        ("一人短剧厂牌 · 出海拆解", font(15), 383),
        ("微短剧下南洋", font(52, title=True), 383),
        ("译制还占大头", font(32, title=True), 383),
        ("本土制作刚起步", font(22, title=True), 383),
        ("2026-12-03 · 新华社通讯", font(14), 383),
        ("东盟下载 7.24 亿次 / 本土剧 5%→11%", font(13), 383),
    ]
    for text, f, limit in checks:
        width = check.textlength(text, font=f)
        print(f"{width:7.1f} / {limit}  {text[:40]}")
        assert width <= limit, text

    print(f"saved {OUTPUT.name} {image.size}")
    print(f"saved {COVER.name} {cover.size}")


if __name__ == "__main__":
    main()
