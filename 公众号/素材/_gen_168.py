"""Render the 168 丑狐 explainer and cover."""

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

HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
OUTPUT = Path(__file__).with_name("168_图1_破亿之后_1080.png")
COVER = Path(__file__).with_name("封面_168_丑狐_900x383.png")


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
    draw.text((64, 34), "一人短剧厂牌 · 作品案例", font=font(20), fill=LABEL, anchor="lt")
    draw.text((64, 66), "《丑狐》破亿之后", font=font(48, title=True), fill=PAPER, anchor="lt")
    draw.text(
        (64, 136),
        "8 集、不到 50 分钟、一个人做完",
        font=font(24),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, 182),
        "来源：经济观察报 / 上观新闻（2026-12-01）",
        font=font(15),
        fill=LABEL,
        anchor="lt",
    )

    # ── Cards ──
    draw.text(
        (64, 266),
        "破亿的三层事实",
        font=font(22, bold=True),
        fill=TEAL,
        anchor="lt",
    )

    cards = [
        (
            "作品",
            "8 集 · 不到 50 分钟",
            "夜梦人一人包揽脚本、出图、配音、剪辑",
            None,
            TEAL,
        ),
        (
            "数字",
            "3 天播放破亿（两家都写全网，起算点不同）",
            "红果热度 5000 万+；相关话题阅读 12 亿+",
            "提醒：「热度」不是播放量，两个指标不能混",
            ACCENT,
        ),
        (
            "之后",
            "11-24 模特提出脸部素材质疑",
            "签约麦芽传媒；账号短期涨粉超 34 万",
            "报道未写夜梦人对这一质疑的回应",
            TEAL,
        ),
    ]
    top = 310
    for label, big, mid, note, color in cards:
        draw.rounded_rectangle((64, top, 1016, top + 160), radius=8, fill=CARD, outline=RULE, width=2)
        draw.rectangle((64, top + 14, 71, top + 146), fill=color)
        draw.text((96, top + 18), label, font=font(15, bold=True), fill=color, anchor="lt")
        draw.text((96, top + 46), big, font=font(26, bold=True), fill=INK, anchor="lt")
        draw.text((96, top + 94), mid, font=font(17), fill=INK, anchor="lt")
        if note:
            draw.text((96, top + 126), note, font=font(15), fill=color if color == ACCENT else MUTED, anchor="lt")
        top += 180

    draw.text(
        (64, 872),
        "数字均为两家报道表述，未回平台后台或当事方核验。",
        font=font(13),
        fill=MUTED,
        anchor="lt",
    )

    # ── Bottom band ──
    band_top = 972
    draw.rectangle((0, band_top, WIDTH, 1268), fill=DEEP)
    draw.rectangle((0, band_top, WIDTH, band_top + 6), fill=ACCENT)
    draw.text(
        (64, band_top + 22),
        "容易混的几处",
        font=font(28, title=True),
        fill=PAPER,
        anchor="lt",
    )
    draw.text(
        (64, band_top + 70),
        "「热度」5000 万是红果站内指标，不是播放量",
        font=font(15),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 102),
        "原著是公版，脸、声音、BGM 仍可能另有主人",
        font=font(15),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 134),
        "4000 元成本 = 平台会员 + 积分，不含时间与改稿",
        font=font(15),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 198),
        "破亿是结果，不是计划",
        font=font(26, title=True),
        fill="#E9B9A8",
        anchor="lt",
    )

    draw.text(
        (64, 1288),
        "一人短剧厂牌整理｜图表为本号本地绘制，事实来自两家报道",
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
        cd.line((x, 40, x, 340), fill="#33454B", width=2)
        for yy in (80, 140, 200, 260, 320):
            cd.line((x, yy, x + 28, yy), fill="#33454B", width=2)

    cd.text((450, 22), "一人短剧厂牌 · 作品案例", font=font(15), fill=LABEL, anchor="mt")
    cd.text((450, 52), "《丑狐》3天破亿", font=font(42, title=True), fill=PAPER, anchor="mt")
    cd.text((450, 118), "素材和合约的事", font=font(30, title=True), fill=ACCENT, anchor="mt")
    cd.text((450, 160), "才刚开始", font=font(30, title=True), fill=ACCENT, anchor="mt")
    cd.line((330, 214, 570, 214), fill=ACCENT, width=3)
    cd.text((450, 226), "2026-12-01 · 经观 / 上观", font=font(16), fill="#C7CFD1", anchor="mt")
    cd.text((450, 256), "8 集 · 不到 50 分钟 · 一个人", font=font(13), fill=LABEL, anchor="mt")
    cd.text((450, 282), "破亿是结果，不是计划", font=font(14), fill="#C7CFD1", anchor="mt")
    cover.save(COVER, optimize=True)

    # ── Width checks ──
    check = ImageDraw.Draw(image)
    checks = [
        ("一人短剧厂牌 · 作品案例", font(20), 950),
        ("《丑狐》破亿之后", font(48, title=True), 950),
        ("8 集、不到 50 分钟、一个人做完", font(24), 950),
        ("来源：经济观察报 / 上观新闻（2026-12-01）", font(15), 950),
        ("破亿的三层事实", font(22, bold=True), 950),
        ("作品", font(15, bold=True), 920),
        ("8 集 · 不到 50 分钟", font(26, bold=True), 920),
        ("夜梦人一人包揽脚本、出图、配音、剪辑", font(17), 920),
        ("数字", font(15, bold=True), 920),
        ("3 天播放破亿（两家都写全网，起算点不同）", font(26, bold=True), 920),
        ("红果热度 5000 万+；相关话题阅读 12 亿+", font(17), 920),
        ("提醒：「热度」不是播放量，两个指标不能混", font(15), 920),
        ("之后", font(15, bold=True), 920),
        ("11-24 模特提出脸部素材质疑", font(26, bold=True), 920),
        ("签约麦芽传媒；账号短期涨粉超 34 万", font(17), 920),
        ("报道未写夜梦人对这一质疑的回应", font(15), 920),
        ("数字均为两家报道表述，未回平台后台或当事方核验。", font(13), 950),
        ("容易混的几处", font(28, title=True), 950),
        ("「热度」5000 万是红果站内指标，不是播放量", font(15), 950),
        ("原著是公版，脸、声音、BGM 仍可能另有主人", font(15), 950),
        ("4000 元成本 = 平台会员 + 积分，不含时间与改稿", font(15), 950),
        ("破亿是结果，不是计划", font(26, title=True), 950),
        ("一人短剧厂牌整理｜图表为本号本地绘制，事实来自两家报道", font(13), 950),
        ("一人短剧厂牌 · 作品案例", font(15), 383),
        ("《丑狐》3天破亿", font(42, title=True), 383),
        ("素材和合约的事", font(30, title=True), 383),
        ("才刚开始", font(30, title=True), 383),
        ("2026-12-01 · 经观 / 上观", font(16), 383),
        ("8 集 · 不到 50 分钟 · 一个人", font(13), 383),
        ("破亿是结果，不是计划", font(14), 383),
    ]
    for text, f, limit in checks:
        width = check.textlength(text, font=f)
        print(f"{width:7.1f} / {limit}  {text[:40]}")
        assert width <= limit, text

    print(f"saved {OUTPUT.name} {image.size}")
    print(f"saved {COVER.name} {cover.size}")


if __name__ == "__main__":
    main()
