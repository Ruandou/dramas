"""Render the 166 Seed Audio 1.5 explainer and cover."""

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
LIGHT_ACCENT = "#D9A08E"
GRID = "#33454B"

HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
OUTPUT = Path(__file__).with_name("166_图1_音频模型_1080.png")
COVER = Path(__file__).with_name("封面_166_音频_900x383.png")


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
    draw.text((64, 34), "一人短剧厂牌 · 产品核对", font=font(20), fill=LABEL, anchor="lt")
    draw.text((64, 66), "一次生成6分钟音频", font=font(48, title=True), fill=PAPER, anchor="lt")
    draw.text(
        (64, 136),
        "Seed Audio 1.5 · 2026年11月30日发布",
        font=font(24),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, 182),
        "来源：Seed官方博客 / 广州日报 / 北京商报",
        font=font(15),
        fill=LABEL,
        anchor="lt",
    )

    # ── Three upgrade cards ──
    draw.text(
        (64, 272),
        "升级在输入、输出、时长三处",
        font=font(22, bold=True),
        fill=TEAL,
        anchor="lt",
    )

    cards = [
        (
            "输入",
            "新增视频参考",
            "读画面配对白、音效、环境声；单次最多6个参考音频",
            TEAL,
        ),
        (
            "输出",
            "音频分轨",
            "人声、音效、环境声独立导出，可按角色或类别拆分",
            ACCENT,
        ),
        (
            "时长",
            "约2分钟 → 6分钟",
            "时间戳控制覆盖对白、音乐、音效、环境声",
            GOOD,
        ),
    ]
    top = 312
    for tag, head, detail, color in cards:
        draw.rounded_rectangle((64, top, 1016, top + 108), radius=10, fill=CARD, outline=RULE, width=2)
        draw.rectangle((64, top + 12, 70, top + 96), fill=color)
        draw.text((92, top + 16), tag, font=font(14), fill=MUTED, anchor="lt")
        draw.text((92, top + 40), head, font=font(26, bold=True), fill=INK, anchor="lt")
        draw.text((92, top + 80), detail, font=font(15), fill=MUTED, anchor="lt")
        top += 120

    # ── 2 → 6 min bars ──
    draw.text(
        (64, 690),
        "单次生成窗口：2分钟 → 6分钟",
        font=font(22, bold=True),
        fill=TEAL,
        anchor="lt",
    )
    bar_x, bar_max = 64, 760
    draw.rounded_rectangle((bar_x, 734, bar_x + round(bar_max * 2 / 6), 764), radius=6, fill=LIGHT_ACCENT)
    draw.text((bar_x + 14, 749), "1.0", font=font(15), fill=INK, anchor="lm")
    draw.text((bar_x + round(bar_max * 2 / 6) + 16, 749), "约2分钟", font=font(18, bold=True), fill=INK, anchor="lm")

    draw.rounded_rectangle((bar_x, 774, bar_x + bar_max, 804), radius=6, fill=TEAL)
    draw.text((bar_x + 14, 789), "1.5", font=font(15), fill=PAPER, anchor="lm")
    draw.text((bar_x + bar_max + 16, 789), "6分钟（约3倍）", font=font(18, bold=True), fill=ACCENT, anchor="lm")

    # ── Official eval card ──
    draw.text(
        (64, 822),
        "官方评测数字：内部主观评测，非第三方盲测",
        font=font(22, bold=True),
        fill=TEAL,
        anchor="lt",
    )
    draw.rounded_rectangle((64, 856, 1016, 1002), radius=10, fill=CARD, outline=RULE, width=2)
    draw.rectangle((64, 856, 1016, 863), fill=ACCENT)
    metrics = [
        (84, "纯人声分轨", "可用率", ">96%"),
        (360, "时间戳控制", "可用率", ">85%"),
        (636, "时间戳控制", "优良率", ">73%"),
    ]
    for x, head, sub, value in metrics:
        draw.text((x, 876), head, font=font(14), fill=MUTED, anchor="lt")
        draw.text((x, 896), sub, font=font(14), fill=MUTED, anchor="lt")
        draw.text((x, 918), value, font=font(36, bold=True), fill=INK, anchor="lt")
    draw.text(
        (84, 972),
        "官方未披露样本量与评测方法；可用率不等于准确率",
        font=font(13),
        fill=MUTED,
        anchor="lt",
    )

    # ── Bottom band ──
    band_top = 1020
    draw.rectangle((0, band_top, WIDTH, 1268), fill=DEEP)
    draw.rectangle((0, band_top, WIDTH, band_top + 6), fill=ACCENT)
    draw.text(
        (64, band_top + 20),
        "API 去向，两源写法不同",
        font=font(28, title=True),
        fill=PAPER,
        anchor="lt",
    )
    draw.text(
        (64, band_top + 66),
        "官方：本周上线火山引擎｜北京商报：本周上线火山方舟",
        font=font(15),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 92),
        "火山方舟是火山引擎旗下的大模型服务平台",
        font=font(15),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 118),
        "「本周」截至12月6日；价格与商用授权未公布",
        font=font(14),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 144),
        "接入应用：官方2个，北京商报列7个（多出的5个为单源）",
        font=font(14),
        fill="#C7CFD1",
        anchor="lt",
    )
    draw.text(
        (64, band_top + 188),
        "以实际开通为准",
        font=font(26, title=True),
        fill="#E9B9A8",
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

    cd.text((450, 18), "一人短剧厂牌 · 产品核对", font=font(15), fill=LABEL, anchor="mt")
    cd.text((450, 44), "Seed Audio 1.5", font=font(22), fill="#C7CFD1", anchor="mt")
    cd.text((450, 74), "6分钟音频", font=font(56, title=True), fill=PAPER, anchor="mt")
    cd.text((450, 146), "30+语种翻配", font=font(38, title=True), fill=ACCENT, anchor="mt")
    cd.line((330, 198, 570, 198), fill=ACCENT, width=3)
    cd.text((450, 210), "人声/音效/环境声可分轨", font=font(18), fill="#C7CFD1", anchor="mt")
    cd.text((450, 240), "2026年11月30日发布", font=font(13), fill=LABEL, anchor="mt")
    cd.text((450, 266), "官方评测：内部主观评测", font=font(14), fill="#C7CFD1", anchor="mt")
    cover.save(COVER, optimize=True)

    # ── Width checks ──
    check = ImageDraw.Draw(image)
    checks = [
        ("一人短剧厂牌 · 产品核对", font(20), 950),
        ("一次生成6分钟音频", font(48, title=True), 950),
        ("Seed Audio 1.5 · 2026年11月30日发布", font(24), 950),
        ("来源：Seed官方博客 / 广州日报 / 北京商报", font(15), 950),
        ("升级在输入、输出、时长三处", font(22, bold=True), 950),
        ("输入", font(14), 900),
        ("新增视频参考", font(26, bold=True), 900),
        ("读画面配对白、音效、环境声；单次最多6个参考音频", font(15), 900),
        ("输出", font(14), 900),
        ("音频分轨", font(26, bold=True), 900),
        ("人声、音效、环境声独立导出，可按角色或类别拆分", font(15), 900),
        ("时长", font(14), 900),
        ("约2分钟 → 6分钟", font(26, bold=True), 900),
        ("时间戳控制覆盖对白、音乐、音效、环境声", font(15), 900),
        ("单次生成窗口：2分钟 → 6分钟", font(22, bold=True), 950),
        ("1.0", font(15), 60),
        ("约2分钟", font(18, bold=True), 180),
        ("1.5", font(15), 60),
        ("6分钟（约3倍）", font(18, bold=True), 190),
        ("官方评测数字：内部主观评测，非第三方盲测", font(22, bold=True), 950),
        ("纯人声分轨", font(14), 250),
        ("可用率", font(14), 100),
        (">96%", font(36, bold=True), 250),
        ("时间戳控制", font(14), 250),
        (">85%", font(36, bold=True), 250),
        (">73%", font(36, bold=True), 250),
        ("官方未披露样本量与评测方法；可用率不等于准确率", font(13), 900),
        ("API 去向，两源写法不同", font(28, title=True), 950),
        ("官方：本周上线火山引擎｜北京商报：本周上线火山方舟", font(15), 950),
        ("火山方舟是火山引擎旗下的大模型服务平台", font(15), 950),
        ("「本周」截至12月6日；价格与商用授权未公布", font(14), 950),
        ("接入应用：官方2个，北京商报列7个（多出的5个为单源）", font(14), 950),
        ("以实际开通为准", font(26, title=True), 950),
        ("一人短剧厂牌整理｜图表为本号本地绘制，未复用报道配图", font(13), 950),
        ("一人短剧厂牌 · 产品核对", font(15), 383),
        ("Seed Audio 1.5", font(22), 383),
        ("6分钟音频", font(56, title=True), 383),
        ("30+语种翻配", font(38, title=True), 383),
        ("人声/音效/环境声可分轨", font(18), 383),
        ("2026年11月30日发布", font(13), 383),
        ("官方评测：内部主观评测", font(14), 383),
    ]
    for text, f, limit in checks:
        width = check.textlength(text, font=f)
        print(f"{width:7.1f} / {limit}  {text[:40]}")
        assert width <= limit, text

    print(f"saved {OUTPUT.name} {image.size}")
    print(f"saved {COVER.name} {cover.size}")


if __name__ == "__main__":
    main()
