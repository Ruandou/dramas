"""Render the 167 NRTA meeting explainer and cover."""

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
OUTPUT = Path(__file__).with_name("167_图1_八项举措_1080.png")
COVER = Path(__file__).with_name("封面_167_治理_900x383.png")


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
    draw.text((64, 34), "一人短剧厂牌 · 政策对照", font=font(20), fill=LABEL, anchor="lt")
    draw.text((64, 66), "八项举措，收口在平台", font=font(48, title=True), fill=PAPER, anchor="lt")
    draw.text(
        (64, 136),
        "2026-12-01 微短剧专项治理推进会",
        font=font(24),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, 182),
        "来源：央视新闻 / 人民日报 / 新黄河",
        font=font(15),
        fill=LABEL,
        anchor="lt",
    )

    # ── Rows: measure / target / deadline ──
    draw.text(
        (64, 266),
        "每项举措，落在谁身上",
        font=font(22, bold=True),
        fill=TEAL,
        anchor="lt",
    )
    draw.text((126, 302), "举措", font=font(13), fill=MUTED, anchor="lt")
    draw.text((470, 302), "主要对象", font=font(13), fill=MUTED, anchor="lt")
    draw.text((820, 302), "期限 / 口径", font=font(13), fill=MUTED, anchor="lt")

    rows = [
        ("有害低俗内容", "平台：内容、榜单、推荐流、剧场页", "—", TEAL),
        ("同质化", "平台：推荐、搜索、榜单、导航/分类", "占比目标未公布", TEAL),
        ("未成年人保护", "平台：儿童类提级审核、未成年人模式", "—", TEAL),
        ("防沉迷", "平台：取消送现金、算法、提醒", "年底前取消看剧送现金", ACCENT),
        ("UGC 上传", "个人上传走专门入口；平台全量审核", "无执行日期", TEAL),
        ("审核", "政府 + 平台：分类分层审核", "存量整治到位，无截止", TEAL),
        ("播出合规核查", "播出主体：资质、制度与落实", "—", TEAL),
        ("处罚", "违规主体：通报批评、暂停更新", "专项治理期间", ACCENT),
    ]
    top = 330
    for index, (measure, target, deadline, color) in enumerate(rows, start=1):
        draw.rounded_rectangle((64, top, 1016, top + 66), radius=8, fill=CARD, outline=RULE, width=2)
        draw.rectangle((64, top + 12, 70, top + 54), fill=color)
        draw.text((86, top + 22), f"{index:02d}", font=font(16, bold=True), fill=color, anchor="lt")
        draw.text((126, top + 20), measure, font=font(21, bold=True), fill=INK, anchor="lt")
        draw.text((470, top + 24), target, font=font(15), fill=MUTED, anchor="lt")
        no_date = ("—", "占比目标未公布", "无执行日期", "存量整治到位，无截止")
        deadline_color = color if deadline not in no_date else MUTED
        draw.text((820, top + 24), deadline, font=font(15), fill=deadline_color, anchor="lt")
        top += 74

    draw.text(
        (64, 938),
        "「—」表示三家报道未给出日期；「占比目标未公布」指报道没有说降到多少。",
        font=font(13),
        fill=MUTED,
        anchor="lt",
    )

    # ── Bottom band ──
    band_top = 990
    draw.rectangle((0, band_top, WIDTH, 1268), fill=DEEP)
    draw.rectangle((0, band_top, WIDTH, band_top + 6), fill=ACCENT)
    draw.text(
        (64, band_top + 20),
        "部次不是部",
        font=font(28, title=True),
        fill=PAPER,
        anchor="lt",
    )
    draw.text(
        (64, band_top + 66),
        "按字面，今年以来 19.5 万部次 ≠ 19.5 万部；跨平台、跨轮次会重复计入",
        font=font(15),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 96),
        "与 11-06「7.5 万部」统计对象、单位都不同，不能相减",
        font=font(15),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 126),
        "「大幅降低占比」没有数字目标，三家报道未列禁拍名单",
        font=font(15),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 176),
        "不能相加，也不能相减",
        font=font(26, title=True),
        fill="#E9B9A8",
        anchor="lt",
    )

    draw.text(
        (64, 1288),
        "一人短剧厂牌整理｜图表为本号本地绘制，数据来自三家报道",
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

    cd.text((450, 18), "一人短剧厂牌 · 政策对照", font=font(15), fill=LABEL, anchor="mt")
    cd.text((450, 44), "微短剧专项治理推进会", font=font(22), fill="#C7CFD1", anchor="mt")
    cd.text((450, 74), "八项举措", font=font(56, title=True), fill=PAPER, anchor="mt")
    cd.text((450, 146), "降占比，不等于禁拍", font=font(38, title=True), fill=ACCENT, anchor="mt")
    cd.line((330, 198, 570, 198), fill=ACCENT, width=3)
    cd.text((450, 210), "2026-12-01 · 三家报道一致", font=font(16), fill="#C7CFD1", anchor="mt")
    cd.text((450, 240), "举措 / 主要对象 / 期限", font=font(13), fill=LABEL, anchor="mt")
    cd.text((450, 266), "部次不是部，不能相减", font=font(14), fill="#C7CFD1", anchor="mt")
    cover.save(COVER, optimize=True)

    # ── Width checks ──
    check = ImageDraw.Draw(image)
    checks = [
        ("一人短剧厂牌 · 政策对照", font(20), 950),
        ("八项举措，收口在平台", font(48, title=True), 950),
        ("2026-12-01 微短剧专项治理推进会", font(24), 950),
        ("来源：央视新闻 / 人民日报 / 新黄河", font(15), 950),
        ("每项举措，落在谁身上", font(22, bold=True), 950),
        ("举措", font(13), 300),
        ("主要对象", font(13), 330),
        ("期限 / 口径", font(13), 190),
        ("有害低俗内容", font(21, bold=True), 330),
        ("平台：内容、榜单、推荐流、剧场页", font(15), 330),
        ("同质化", font(21, bold=True), 330),
        ("平台：推荐、搜索、榜单、导航/分类", font(15), 330),
        ("占比目标未公布", font(15), 190),
        ("未成年人保护", font(21, bold=True), 330),
        ("平台：儿童类提级审核、未成年人模式", font(15), 330),
        ("防沉迷", font(21, bold=True), 330),
        ("平台：取消送现金、算法、提醒", font(15), 330),
        ("年底前取消看剧送现金", font(15), 190),
        ("UGC 上传", font(21, bold=True), 330),
        ("个人上传走专门入口；平台全量审核", font(15), 330),
        ("无执行日期", font(15), 190),
        ("审核", font(21, bold=True), 330),
        ("政府 + 平台：分类分层审核", font(15), 330),
        ("存量整治到位，无截止", font(15), 190),
        ("播出合规核查", font(21, bold=True), 330),
        ("播出主体：资质、制度与落实", font(15), 330),
        ("专项治理期间", font(15), 190),
        ("处罚", font(21, bold=True), 330),
        ("违规主体：通报批评、暂停更新", font(15), 330),
        ("「—」表示三家报道未给出日期；「占比目标未公布」指报道没有说降到多少。", font(13), 950),
        ("部次不是部", font(28, title=True), 950),
        ("按字面，今年以来 19.5 万部次 ≠ 19.5 万部；跨平台、跨轮次会重复计入", font(15), 950),
        ("与 11-06「7.5 万部」统计对象、单位都不同，不能相减", font(15), 950),
        ("「大幅降低占比」没有数字目标，三家报道未列禁拍名单", font(15), 950),
        ("不能相加，也不能相减", font(26, title=True), 950),
        ("一人短剧厂牌整理｜图表为本号本地绘制，数据来自三家报道", font(13), 950),
        ("一人短剧厂牌 · 政策对照", font(15), 383),
        ("微短剧专项治理推进会", font(22), 383),
        ("八项举措", font(56, title=True), 383),
        ("降占比，不等于禁拍", font(38, title=True), 383),
        ("2026-12-01 · 三家报道一致", font(16), 383),
        ("举措 / 主要对象 / 期限", font(13), 383),
        ("部次不是部，不能相减", font(14), 383),
    ]
    for text, f, limit in checks:
        width = check.textlength(text, font=f)
        print(f"{width:7.1f} / {limit}  {text[:40]}")
        assert width <= limit, text

    print(f"saved {OUTPUT.name} {image.size}")
    print(f"saved {COVER.name} {cover.size}")


if __name__ == "__main__":
    main()
