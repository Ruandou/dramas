"""Render the 170 NOVA timeline figure and cover."""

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
OUTPUT = Path(__file__).with_name("170_图1_NOVA时间线_1080.png")
COVER = Path(__file__).with_name("封面_170_NOVA_900x383.png")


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
    draw.text((64, 34), "一人短剧厂牌 · 工序与成本", font=font(20), fill=LABEL, anchor="lt")
    draw.text((64, 62), "《NOVA：新星》", font=font(44, title=True), fill=PAPER, anchor="lt")
    draw.text(
        (64, 132),
        "一个人手搓：不到 200 分钟的时间线",
        font=font(24),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, 182),
        "来源：封面新闻原发采访（2026-12-02）；数字为创作者与平台口径",
        font=font(15),
        fill=LABEL,
        anchor="lt",
    )

    # ── Timeline ──
    draw.text((64, 268), "时间线：从试水到 7.6 亿", font=font(22, bold=True), fill=TEAL, anchor="lt")
    nodes = [
        ("2026-05", "接触 AI，试水漫剧"),
        ("2026-08", "这部剧正式启动"),
        ("10-25", "红果上线"),
        ("12-01", "红果+抖音 7.6 亿播放；平台热度 5700 万+"),
    ]
    draw.line((120, 340, 120, 596), fill=RULE, width=3)
    top = 336
    for stamp, text in nodes:
        draw.ellipse((106, top + 6, 134, top + 34), fill=ACCENT, outline=PAPER, width=3)
        draw.text((64, top + 66), stamp, font=font(16, bold=True), fill=ACCENT, anchor="lt")
        draw.text((180, top + 10), text, font=font(20), fill=INK, anchor="lt")
        top += 68

    # ── Numbers grid ──
    draw.text((64, 632), "可见数字与口径", font=font(22, bold=True), fill=TEAL, anchor="lt")
    cards = [
        ("7.6 亿", "红果+抖音播放量（截至 12-01，前台口径）"),
        ("不到 200 分钟", "全集时长"),
        ("近 4 个月", "总制作周期"),
        ("约 7 天 / 集", "单集制作周期"),
        ("≈ 5 万元", "真人演员费（唯一披露的成本项）"),
        ("≈ 60 万", "角色账号涨粉（两个月）"),
    ]
    positions = [(64, 668), (556, 668), (64, 776), (556, 776), (64, 884), (556, 884)]
    for (value, note), (x, y) in zip(cards, positions):
        draw.rounded_rectangle((x, y, x + 460, y + 92), radius=8, fill=CARD, outline=RULE, width=2)
        draw.rectangle((x, y + 12, x + 6, y + 80), fill=TEAL)
        draw.text((x + 24, y + 14), value, font=font(30, bold=True), fill=INK, anchor="lt")
        draw.text((x + 24, y + 60), note, font=font(13), fill=MUTED, anchor="lt")

    # ── Bottom band ──
    band_top = 1006
    draw.rectangle((0, band_top, WIDTH, HEIGHT), fill=DEEP)
    draw.rectangle((0, band_top, WIDTH, band_top + 6), fill=ACCENT)
    draw.text((64, band_top + 22), "「最难的是动作」", font=font(26, title=True), fill=PAPER, anchor="lt")
    draw.text(
        (64, band_top + 72),
        "wave 拆成肘部到肩袖的关节运动，「像讲人体解剖一样」描述给 AI",
        font=font(15),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 100),
        "大结局：北京 + 横店编舞团队，真人动作套进 AI，约半个月",
        font=font(15),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 146),
        "5 万元不是总成本，是唯一被披露的一项",
        font=font(24, title=True),
        fill="#E9B9A8",
        anchor="lt",
    )
    draw.text(
        (64, 1306),
        "一人短剧厂牌整理｜图表为本号本地绘制，数据来自封面新闻",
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

    cd.text((450, 18), "一人短剧厂牌 · 工序与成本", font=font(15), fill=LABEL, anchor="mt")
    cd.text((450, 46), "NOVA：新星", font=font(52, title=True), fill=PAPER, anchor="mt")
    cd.text((450, 118), "一个人，四个月", font=font(36, title=True), fill=ACCENT, anchor="mt")
    cd.line((330, 176, 570, 176), fill=ACCENT, width=3)
    cd.text((450, 188), "2026-12-02 · 封面新闻", font=font(16), fill="#C7CFD1", anchor="mt")
    cd.text((450, 220), "不到 200 分钟 / 7.6 亿播放", font=font(13), fill=LABEL, anchor="mt")
    cd.text((450, 246), "5 万真人演员，是唯一披露的成本", font=font(14), fill="#C7CFD1", anchor="mt")
    cover.save(COVER, optimize=True)

    # ── Width checks ──
    check = ImageDraw.Draw(image)
    checks = [
        ("一人短剧厂牌 · 工序与成本", font(20), 950),
        ("《NOVA：新星》", font(44, title=True), 950),
        ("一个人手搓：不到 200 分钟的时间线", font(24), 950),
        ("来源：封面新闻原发采访（2026-12-02）；数字为创作者与平台口径", font(15), 950),
        ("时间线：从试水到 7.6 亿", font(22, bold=True), 950),
        ("接触 AI，试水漫剧", font(20), 800),
        ("这部剧正式启动", font(20), 800),
        ("红果上线", font(20), 800),
        ("红果+抖音 7.6 亿播放；平台热度 5700 万+", font(20), 800),
        ("可见数字与口径", font(22, bold=True), 950),
        ("7.6 亿", font(30, bold=True), 420),
        ("红果+抖音播放量（截至 12-01，前台口径）", font(13), 420),
        ("不到 200 分钟", font(30, bold=True), 420),
        ("近 4 个月", font(30, bold=True), 420),
        ("约 7 天 / 集", font(30, bold=True), 420),
        ("≈ 5 万元", font(30, bold=True), 420),
        ("真人演员费（唯一披露的成本项）", font(13), 420),
        ("≈ 60 万", font(30, bold=True), 420),
        ("角色账号涨粉（两个月）", font(13), 420),
        ("「最难的是动作」", font(26, title=True), 950),
        ("wave 拆成肘部到肩袖的关节运动，「像讲人体解剖一样」描述给 AI", font(15), 950),
        ("大结局：北京 + 横店编舞团队，真人动作套进 AI，约半个月", font(15), 950),
        ("5 万元不是总成本，是唯一被披露的一项", font(24, title=True), 950),
        ("一人短剧厂牌整理｜图表为本号本地绘制，数据来自封面新闻", font(13), 950),
        ("一人短剧厂牌 · 工序与成本", font(15), 383),
        ("NOVA：新星", font(52, title=True), 383),
        ("一个人，四个月", font(36, title=True), 383),
        ("2026-12-02 · 封面新闻", font(16), 383),
        ("不到 200 分钟 / 7.6 亿播放", font(13), 383),
        ("5 万真人演员，是唯一披露的成本", font(14), 383),
    ]
    for text, f, limit in checks:
        width = check.textlength(text, font=f)
        print(f"{width:7.1f} / {limit}  {text[:40]}")
        assert width <= limit, text

    print(f"saved {OUTPUT.name} {image.size}")
    print(f"saved {COVER.name} {cover.size}")


if __name__ == "__main__":
    main()
