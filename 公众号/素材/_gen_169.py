"""Render the 169 computing-power explainer and cover."""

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
OUTPUT = Path(__file__).with_name("169_图1_算力三条路_1080.png")
COVER = Path(__file__).with_name("封面_169_算力_900x383.png")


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
    draw.text((64, 34), "一人短剧厂牌 · 算力拆解", font=font(20), fill=LABEL, anchor="lt")
    draw.text((64, 66), "算力的三条路", font=font(48, title=True), fill=PAPER, anchor="lt")
    draw.text(
        (64, 136),
        "2026-12-02 人民日报 · 杭州算力调度平台",
        font=font(24),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, 182),
        "来源：人民网 / 人民日报 18 版；平台数据为运营方口径",
        font=font(15),
        fill=LABEL,
        anchor="lt",
    )

    # ── Rows: path / visible cost / threshold ──
    draw.text(
        (64, 266),
        "三种价签，三个门槛",
        font=font(22, bold=True),
        fill=TEAL,
        anchor="lt",
    )
    draw.text((126, 302), "路径", font=font(13), fill=MUTED, anchor="lt")
    draw.text((420, 302), "可见成本", font=font(13), fill=MUTED, anchor="lt")
    draw.text((790, 302), "门槛与注意", font=font(13), fill=MUTED, anchor="lt")

    rows = [
        ("租账号", "6 个账号年费 10 万元以上", "现付现用；订单没来也照付", TEAL),
        ("自建", "8 台服务器约 2000 万元", "按项目高峰测算，不是均价", ACCENT),
        ("平台 + 算力券", "标价低 10%—15%，券另抵", "券要过评审，规则未公开", TEAL),
    ]
    top = 330
    for index, (path, cost, note, color) in enumerate(rows, start=1):
        draw.rounded_rectangle((64, top, 1016, top + 66), radius=8, fill=CARD, outline=RULE, width=2)
        draw.rectangle((64, top + 12, 70, top + 54), fill=color)
        draw.text((86, top + 22), f"{index:02d}", font=font(16, bold=True), fill=color, anchor="lt")
        draw.text((126, top + 20), path, font=font(21, bold=True), fill=INK, anchor="lt")
        draw.text((420, top + 24), cost, font=font(16), fill=INK, anchor="lt")
        draw.text((790, top + 24), note, font=font(14), fill=MUTED, anchor="lt")
        top += 74

    draw.text(
        (64, 556),
        "「2000 万」为轩晔数字按某进口服务器单台 250 万、自购 8 台的高峰测算；",
        font=font(13),
        fill=MUTED,
        anchor="lt",
    )
    draw.text(
        (64, 578),
        "「10%—15%」为平台副总经理口径，报道未附对照清单。",
        font=font(13),
        fill=MUTED,
        anchor="lt",
    )

    # ── Three price layers ──
    draw.text(
        (64, 620),
        "三层价差，别混成一个「便宜」",
        font=font(22, bold=True),
        fill=TEAL,
        anchor="lt",
    )

    layers = [
        ("标价", "平台称比市面低 10%—15%（运营方口径，无对照清单）", TEAL),
        ("券", "报道仅一例「街道 OPC 社区评审」；额度与条件未披露", TEAL),
        ("总成本", "返工不降价：本号 001 一秒 0.80 元，一次过约 73 元，返工到 208 元", ACCENT),
    ]
    top = 660
    for tag, text, color in layers:
        draw.rounded_rectangle((64, top, 1016, top + 78), radius=8, fill=CARD, outline=RULE, width=2)
        draw.rectangle((64, top, 70, top + 78), fill=color)
        draw.text((90, top + 26), tag, font=font(22, bold=True), fill=color, anchor="lt")
        draw.text((200, top + 30), text, font=font(15), fill=INK, anchor="lt")
        top += 88

    # ── Bottom band ──
    band_top = 990
    draw.rectangle((0, band_top, WIDTH, 1268), fill=DEEP)
    draw.rectangle((0, band_top, WIDTH, band_top + 6), fill=ACCENT)
    draw.text(
        (64, band_top + 20),
        "一边喊贵，一边闲置",
        font=font(28, title=True),
        fill=PAPER,
        anchor="lt",
    )
    draw.text(
        (64, band_top + 66),
        "企业喊「算力不够、算力太贵」；有的智算中心利用率不到 50%",
        font=font(15),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 96),
        "错配：有的地方缺电缺芯，有的中心缺客户、缺网络与服务",
        font=font(15),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 126),
        "工信部 2026-03：普惠算力专项行动，探索「算力超市」",
        font=font(15),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 176),
        "低 10%—15% 是标价，不是总成本",
        font=font(26, title=True),
        fill="#E9B9A8",
        anchor="lt",
    )

    draw.text(
        (64, 1288),
        "一人短剧厂牌整理｜图表为本号本地绘制，数据来自人民日报",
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

    cd.text((450, 18), "一人短剧厂牌 · 成本拆解", font=font(15), fill=LABEL, anchor="mt")
    cd.text((450, 46), "杭州算力超市", font=font(52, title=True), fill=PAPER, anchor="mt")
    cd.text((450, 118), "一边喊贵，一边闲置", font=font(38, title=True), fill=ACCENT, anchor="mt")
    cd.line((330, 178, 570, 178), fill=ACCENT, width=3)
    cd.text((450, 190), "2026-12-02 · 人民日报 18 版", font=font(16), fill="#C7CFD1", anchor="mt")
    cd.text((450, 222), "租 / 建 / 平台+券：三种价签", font=font(13), fill=LABEL, anchor="mt")
    cd.text((450, 248), "低 10%—15%，是标价差", font=font(14), fill="#C7CFD1", anchor="mt")
    cover.save(COVER, optimize=True)

    # ── Width checks ──
    check = ImageDraw.Draw(image)
    checks = [
        ("一人短剧厂牌 · 算力拆解", font(20), 950),
        ("算力的三条路", font(48, title=True), 950),
        ("2026-12-02 人民日报 · 杭州算力调度平台", font(24), 950),
        ("来源：人民网 / 人民日报 18 版；平台数据为运营方口径", font(15), 950),
        ("三种价签，三个门槛", font(22, bold=True), 950),
        ("租账号", font(21, bold=True), 280),
        ("6 个账号年费 10 万元以上", font(16), 360),
        ("现付现用；订单没来也照付", font(14), 220),
        ("自建", font(21, bold=True), 280),
        ("8 台服务器约 2000 万元", font(16), 360),
        ("按项目高峰测算，不是均价", font(14), 220),
        ("平台 + 算力券", font(21, bold=True), 280),
        ("标价低 10%—15%，券另抵", font(16), 360),
        ("券要过评审，规则未公开", font(14), 220),
        ("「2000 万」为轩晔数字按某进口服务器单台 250 万、自购 8 台的高峰测算；", font(13), 950),
        ("「10%—15%」为平台副总经理口径，报道未附对照清单。", font(13), 950),
        ("三层价差，别混成一个「便宜」", font(22, bold=True), 950),
        ("标价", font(22, bold=True), 100),
        ("平台称比市面低 10%—15%（运营方口径，无对照清单）", font(15), 800),
        ("报道仅一例「街道 OPC 社区评审」；额度与条件未披露", font(15), 800),
        ("返工不降价：本号 001 一秒 0.80 元，一次过约 73 元，返工到 208 元", font(15), 800),
        ("一边喊贵，一边闲置", font(28, title=True), 950),
        ("企业喊「算力不够、算力太贵」；有的智算中心利用率不到 50%", font(15), 950),
        ("错配：有的地方缺电缺芯，有的中心缺客户、缺网络与服务", font(15), 950),
        ("工信部 2026-03：普惠算力专项行动，探索「算力超市」", font(15), 950),
        ("低 10%—15% 是标价，不是总成本", font(26, title=True), 950),
        ("一人短剧厂牌整理｜图表为本号本地绘制，数据来自人民日报", font(13), 950),
        ("一人短剧厂牌 · 成本拆解", font(15), 383),
        ("杭州算力超市", font(52, title=True), 383),
        ("一边喊贵，一边闲置", font(38, title=True), 383),
        ("2026-12-02 · 人民日报 18 版", font(16), 383),
        ("租 / 建 / 平台+券：三种价签", font(13), 383),
        ("低 10%—15%，是标价差", font(14), 383),
    ]
    for text, f, limit in checks:
        width = check.textlength(text, font=f)
        print(f"{width:7.1f} / {limit}  {text[:40]}")
        assert width <= limit, text

    print(f"saved {OUTPUT.name} {image.size}")
    print(f"saved {COVER.name} {cover.size}")


if __name__ == "__main__":
    main()
