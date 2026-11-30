"""Render the Series explainer graphic and cover for article 159."""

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

HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
OUTPUT = Path(__file__).with_name("159_图1_Series入口_1080.png")
COVER = Path(__file__).with_name("封面_159_先受邀再谈钱_20261130_900x383.png")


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
    draw.text((64, 38), "一人短剧厂牌 · 平台拆解", font=font(21), fill=LABEL, anchor="lt")
    draw.text((64, 76), "Meta 的 Series", font=font(56, title=True), fill=PAPER, anchor="lt")
    draw.text((64, 154), "入口、变现，和还没公布的部分", font=font(27), fill="#C7CFD1", anchor="lt")
    draw.text(
        (64, 206),
        "据 TechCrunch、短剧自习室、证券时报e公司公开报道",
        font=font(18),
        fill=LABEL,
        anchor="lt",
    )

    # ── Timeline ──
    draw.text((64, 286), "时间线：从产品测试到行业说明", font=font(22, bold=True), fill=TEAL, anchor="lt")
    cards = [
        ("64", "2026-06-02", "Meta 向 TechCrunch", "确认正在测试 Series"),
        ("388", "2026-11-17", "行业峰会", "讲 2027 规划与变现"),
        ("712", "2026-11-27 / 29", "现场报道发出", "证券时报e公司报道"),
    ]
    card_w = [296, 296, 304]
    for i, (x, date, line1, line2) in enumerate(cards):
        x = int(x)
        w = card_w[i]
        top = 326
        draw.rounded_rectangle((x, top, x + w, top + 150), radius=8, fill=PALE)
        draw.rectangle((x, top, x + 6, top + 150), fill=ACCENT)
        draw.text((x + 24, top + 18), date, font=font(22, bold=True), fill=ACCENT, anchor="lt")
        draw.text((x + 24, top + 62), line1, font=font(20), fill=INK, anchor="lt")
        draw.text((x + 24, top + 94), line2, font=font(20), fill=INK, anchor="lt")

    # ── Platform cards ──
    draw.text((64, 520), "两个入口，两种逻辑", font=font(22, bold=True), fill=TEAL, anchor="lt")
    platforms = [
        (
            64,
            "Facebook",
            "首屏 Reels，另设专区",
            [
                "测试 Reels 作为首选选项卡",
                "新增 Series 专区",
                "Banner / Continue watching",
                "New releases 三个版块",
                "广告：受邀 + 合规 + 开启",
                "订阅：Series 仍在计划中",
            ],
        ),
        (
            544,
            "Instagram",
            "创作者主页的中间",
            [
                "Series 入口在账号主页居中",
                "按系列浏览封面、标题、集数",
                "发布—推广—变现平台在建",
                "具体分成机制未披露",
                "规模：日活 20 亿、月活 30 亿",
                "视频时长占比超过 50%",
            ],
        ),
    ]
    top, h, w = 558, 360, 472
    for x, name, sub, lines in platforms:
        draw.rounded_rectangle((x, top, x + w, top + h), radius=10, outline=RULE, width=2, fill="#F8F5EE")
        draw.rectangle((x + 28, top + 24, x + 34, top + 78), fill=ACCENT)
        draw.text((x + 50, top + 20), name, font=font(34, bold=True), fill=INK, anchor="lt")
        draw.text((x + 50, top + 68), sub, font=font(18), fill=MUTED, anchor="lt")
        draw.line((x + 28, top + 104, x + w - 28, top + 104), fill=RULE, width=2)
        for j, line in enumerate(lines):
            draw.text((x + 28, top + 124 + j * 36), line, font=font(20), fill=INK, anchor="lt")

    # ── Bottom band ──
    band_top = 960
    draw.rectangle((0, band_top, WIDTH, 1215), fill=DEEP)
    draw.rectangle((64, band_top + 28, 72, band_top + 122), fill=ACCENT)
    draw.text((96, band_top + 22), "入口是真的，广告要受邀", font=font(30, title=True), fill=PAPER, anchor="lt")
    draw.text(
        (96, band_top + 70),
        "规则、地区、分账，都还没有公开",
        font=font(19),
        fill="#C7CFD1",
        anchor="lt",
    )
    # Left column
    draw.text((96, band_top + 118), "已确认", font=font(18, bold=True), fill="#8FBFB8", anchor="lt")
    draw.text((96, band_top + 146), "FB / IG 在推进 Series 测试", font=font(16), fill=PAPER, anchor="lt")
    draw.text((96, band_top + 172), "FB 广告收益计入 Reels", font=font(16), fill=PAPER, anchor="lt")
    # Right column
    draw.text((560, band_top + 118), "未公布", font=font(18, bold=True), fill="#E0A48F", anchor="lt")
    draw.text((560, band_top + 146), "测试市场、受邀标准", font=font(16), fill=PAPER, anchor="lt")
    draw.text((560, band_top + 172), "分账比例、上线时间", font=font(16), fill=PAPER, anchor="lt")
    draw.text(
        (96, band_top + 210),
        "92.8% 是投流热度份额，不是投放金额份额。",
        font=font(16),
        fill=LABEL,
        anchor="lt",
    )

    # ── Footer ──
    draw.text(
        (64, 1290),
        "一人短剧厂牌整理｜据公开报道绘制，非 Meta 官方发布",
        font=font(17),
        fill=MUTED,
        anchor="lt",
    )

    image.save(OUTPUT, optimize=True)

    # ── Cover 900×383, central 383×383 safe zone ──
    cw, ch = 900, 383
    cover = Image.new("RGB", (cw, ch), DEEP)
    cd = ImageDraw.Draw(cover)
    cd.rectangle((0, 0, cw, 6), fill=ACCENT)
    # Decorations outside the 1:1 crop
    for cx, cy in [(92, 300), (150, 300), (208, 300)]:
        cd.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), outline="#5F7278", width=2)
    cd.line((104, 300, 138, 300), fill="#5F7278", width=2)
    cd.line((162, 300, 196, 300), fill="#5F7278", width=2)
    for cx, cy in [(692, 74), (750, 74), (808, 74)]:
        cd.rectangle((cx - 13, cy - 9, cx + 13, cy + 9), outline="#5F7278", width=2)
    cd.line((705, 74, 737, 74), fill="#5F7278", width=2)
    cd.line((763, 74, 795, 74), fill="#5F7278", width=2)

    # Central safe-zone block: x 258..642
    cd.text((450, 44), "一人短剧厂牌 · 平台拆解", font=font(18), fill=LABEL, anchor="mt")
    cd.text((450, 80), "Meta 把短剧", font=font(42, title=True), fill=PAPER, anchor="mt")
    cd.text((450, 130), "收进站内", font=font(42, title=True), fill=PAPER, anchor="mt")
    cd.line((330, 196, 570, 196), fill=ACCENT, width=3)
    cd.text((450, 214), "先受邀，再谈钱", font=font(25), fill="#C7CFD1", anchor="mt")
    cd.text((450, 264), "6月测试 · 11月讲变现", font=font(19), fill=LABEL, anchor="mt")
    cd.text((450, 296), "分账仍未公布", font=font(17), fill="#9EADB2", anchor="mt")
    cover.save(COVER, optimize=True)

    # ── Width checks ──
    check = ImageDraw.Draw(image)
    checks = [
        ("Meta 的 Series", font(56, title=True), 950),
        ("入口、变现，和还没公布的部分", font(27), 950),
        ("据 TechCrunch、短剧自习室、证券时报e公司公开报道", font(18), 950),
        ("2026-11-27 / 29", font(22, bold=True), 270),
        ("行业峰会", font(20), 248),
        ("证券时报e公司报道", font(20), 256),
        ("首屏 Reels，另设专区", font(18), 400),
        ("Banner / Continue watching", font(20), 410),
        ("Series 入口在账号主页居中", font(20), 410),
        ("规模：日活 20 亿、月活 30 亿", font(20), 410),
        ("入口是真的，广告要受邀", font(30, title=True), 900),
        ("规则、地区、分账，都还没有公开", font(19), 900),
        ("FB / IG 在推进 Series 测试", font(16), 430),
        ("92.8% 是投流热度份额，不是投放金额份额。", font(16), 900),
        ("一人短剧厂牌整理｜据公开报道绘制，非 Meta 官方发布", font(17), 950),
        ("Meta 把短剧", font(42, title=True), 360),
        ("收进站内", font(42, title=True), 360),
        ("先受邀，再谈钱", font(25), 360),
        ("6月测试 · 11月讲变现", font(19), 360),
        ("分账仍未公布", font(17), 360),
    ]
    for text, f, limit in checks:
        width = check.textlength(text, font=f)
        print(f"{width:7.1f} / {limit}  {text[:24]}")
        assert width <= limit, text

    print(f"saved {OUTPUT.name} {image.size}")
    print(f"saved {COVER.name} {cover.size}")


if __name__ == "__main__":
    main()
