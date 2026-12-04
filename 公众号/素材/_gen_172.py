"""Render the 172 governance chain figure and cover."""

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
OUTPUT = Path(__file__).with_name("172_图1_治理传导链_1080.png")
COVER = Path(__file__).with_name("封面_172_红果500部_900x383.png")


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
    draw.text((64, 34), "一人短剧厂牌 · 行业拆解", font=font(20), fill=LABEL, anchor="lt")
    draw.text((64, 62), "红果日上新：从千部砍到 500 部", font=font(44, title=True), fill=PAPER, anchor="lt")
    draw.text(
        (64, 132),
        "治理第一周：待播剧审核排到月底",
        font=font(24),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, 182),
        "来源：《科创板日报》11:01 与 36氪 08:55 报道；数字为受访者口径",
        font=font(15),
        fill=LABEL,
        anchor="lt",
    )

    # ── Chain title ──
    draw.text((64, 268), "传导链：这一周发生了什么", font=font(22, bold=True), fill=TEAL, anchor="lt")

    cards = [
        {
            "y": 306,
            "tag": "第 1 环 · 平台配额",
            "src": "《科创板日报》",
            "title": "日上新：千部以上 → 500 部上下",
            "lines": [
                "吴杰（杭州 AI 短剧公司负责人）：降至此前五分之一到三分之一",
                "该报摘要：多位从业者称，平台日上新从千部级降至数百部",
            ],
        },
        {
            "y": 478,
            "tag": "第 2 环 · 审核排队",
            "src": "《科创板日报》",
            "title": "12 月 2 日前后要上的剧，排期到月底",
            "lines": [
                "吴杰：审核排期已到月底，能否上线、是否还需修改内容均未知",
                "赵磊：重生、穿越等元素审核周期拉长，部分剧集未过审",
            ],
        },
        {
            "y": 650,
            "tag": "第 3 环 · 产能积压",
            "src": "《科创板日报》",
            "title": "走量团队积压四五十部到一两百部",
            "lines": [
                "多位受访者：低价铺量、接批量化订单的 OPC 小团队受冲击最大",
                "该报引述：对其「很可能是毁灭性打击」",
            ],
        },
        {
            "y": 822,
            "tag": "第 4 环 · 算力价格",
            "src": "36氪",
            "title": "官方单价涨，渠道价跌破六折",
            "lines": [
                "36氪：Seedance 2.5 官方单价比 2.0 高约五成（同分辨率）",
                "代理商李玲：11 月下半月渠道报价跌破七折，出现低于六折",
            ],
        },
    ]
    for c in cards:
        y = c["y"]
        h = 150
        draw.rounded_rectangle((64, y, 1016, y + h), radius=10, fill=CARD, outline=RULE, width=2)
        draw.rectangle((64, y + 14, 70, y + h - 14), fill=TEAL)
        draw.text((92, y + 14), c["tag"], font=font(16, bold=True), fill=ACCENT, anchor="lt")
        draw.text((984, y + 16), c["src"], font=font(14), fill=MUTED, anchor="rt")
        draw.text((92, y + 44), c["title"], font=font(28, bold=True), fill=INK, anchor="lt")
        line_y = y + 88
        for line in c["lines"]:
            draw.text((92, line_y), line, font=font(17), fill=INK, anchor="lt")
            line_y += 32
        if c is not cards[-1]:
            top = y + h
            draw.line((540, top + 3, 540, top + 13), fill=TEAL, width=3)
            draw.polygon((530, top + 12, 550, top + 12, 540, top + 22), fill=TEAL)

    # ── Bottom band ──
    band_top = 1000
    draw.rectangle((0, band_top, WIDTH, HEIGHT), fill=DEEP)
    draw.rectangle((0, band_top, WIDTH, band_top + 6), fill=ACCENT)
    draw.text((64, band_top + 24), "本号判断", font=font(26, title=True), fill=PAPER, anchor="lt")
    draw.text(
        (64, band_top + 72),
        "不是禁令，是排队",
        font=font(26, title=True),
        fill="#E9B9A8",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 122),
        "供给先收，需求端数据还停在治理之前；两篇报道都停在「等细则」",
        font=font(15),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 150),
        "「500 部上下」「排期到月底」「积压四五十到一两百部」均为受访者观察与估算",
        font=font(15),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 178),
        "两篇均未引用红果、抖音或总局的配额公告；Seedance 渠道折扣为代理商口径",
        font=font(15),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, 1306),
        "一人短剧厂牌整理｜图表为本号本地绘制，数据来自两篇报道原文",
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

    cd.text((450, 18), "一人短剧厂牌 · 行业拆解", font=font(15), fill=LABEL, anchor="mt")
    cd.text((450, 44), "红果日上新", font=font(52, title=True), fill=PAPER, anchor="mt")
    cd.text((450, 112), "从千部到 500 部", font=font(34, title=True), fill=ACCENT, anchor="mt")
    cd.line((330, 166, 570, 166), fill=ACCENT, width=3)
    cd.text((450, 178), "治理第一周，待播剧排到月底", font=font(20, title=True), fill="#E9B9A8", anchor="mt")
    cd.text((450, 216), "2026-12-04 · 两篇报道", font=font(14), fill="#C7CFD1", anchor="mt")
    cd.text((450, 242), "平台配额 → 审核排队 → 产能积压 → 算力价格", font=font(13), fill=LABEL, anchor="mt")
    cover.save(COVER, optimize=True)

    # ── Width checks ──
    check = ImageDraw.Draw(image)
    checks = [
        ("一人短剧厂牌 · 行业拆解", font(20), 950),
        ("红果日上新：从千部砍到 500 部", font(44, title=True), 950),
        ("治理第一周：待播剧审核排到月底", font(24), 950),
        ("来源：《科创板日报》11:01 与 36氪 08:55 报道；数字为受访者口径", font(15), 950),
        ("传导链：这一周发生了什么", font(22, bold=True), 950),
        ("第 1 环 · 平台配额", font(16, bold=True), 860),
        ("日上新：千部以上 → 500 部上下", font(28, bold=True), 780),
        ("吴杰（杭州 AI 短剧公司负责人）：降至此前五分之一到三分之一", font(17), 880),
        ("该报摘要：多位从业者称，平台日上新从千部级降至数百部", font(17), 880),
        ("第 2 环 · 审核排队", font(16, bold=True), 860),
        ("12 月 2 日前后要上的剧，排期到月底", font(28, bold=True), 780),
        ("吴杰：审核排期已到月底，能否上线、是否还需修改内容均未知", font(17), 880),
        ("赵磊：重生、穿越等元素审核周期拉长，部分剧集未过审", font(17), 880),
        ("第 3 环 · 产能积压", font(16, bold=True), 860),
        ("走量团队积压四五十部到一两百部", font(28, bold=True), 780),
        ("多位受访者：低价铺量、接批量化订单的 OPC 小团队受冲击最大", font(17), 880),
        ("该报引述：对其「很可能是毁灭性打击」", font(17), 880),
        ("第 4 环 · 算力价格", font(16, bold=True), 860),
        ("官方单价涨，渠道价跌破六折", font(28, bold=True), 780),
        ("36氪：Seedance 2.5 官方单价比 2.0 高约五成（同分辨率）", font(17), 880),
        ("代理商李玲：11 月下半月渠道报价跌破七折，出现低于六折", font(17), 880),
        ("《科创板日报》", font(14), 200),
        ("本号判断", font(26, title=True), 950),
        ("不是禁令，是排队", font(26, title=True), 950),
        ("供给先收，需求端数据还停在治理之前；两篇报道都停在「等细则」", font(15), 950),
        ("「500 部上下」「排期到月底」「积压四五十到一两百部」均为受访者观察与估算", font(15), 950),
        ("两篇均未引用红果、抖音或总局的配额公告；Seedance 渠道折扣为代理商口径", font(15), 950),
        ("一人短剧厂牌整理｜图表为本号本地绘制，数据来自两篇报道原文", font(13), 950),
        ("一人短剧厂牌 · 行业拆解", font(15), 383),
        ("红果日上新", font(52, title=True), 383),
        ("从千部到 500 部", font(34, title=True), 383),
        ("治理第一周，待播剧排到月底", font(20, title=True), 383),
        ("2026-12-04 · 两篇报道", font(14), 383),
        ("平台配额 → 审核排队 → 产能积压 → 算力价格", font(13), 383),
    ]
    for text, f, limit in checks:
        width = check.textlength(text, font=f)
        print(f"{width:7.1f} / {limit}  {text[:40]}")
        assert width <= limit, text

    print(f"saved {OUTPUT.name} {image.size}")
    print(f"saved {COVER.name} {cover.size}")


if __name__ == "__main__":
    main()
