"""Render the rights-chain graphic and cover for article 158."""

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
OUTPUT = Path(__file__).with_name("158_图1_授权链_1080.png")
COVER = Path(__file__).with_name("封面_158_先授权后使用_20261130_900x383.png")


def font(size, *, title=False, bold=False):
    if title and SONGTI.is_file():
        return ImageFont.truetype(str(SONGTI), size, index=0)
    if HIRAGINO.is_file():
        return ImageFont.truetype(str(HIRAGINO), size, index=2 if bold else 0)
    raise FileNotFoundError("Chinese font not found")


def draw_script_icon(draw, x, y, color):
    draw.rounded_rectangle((x, y, x + 46, y + 58), radius=4, outline=color, width=3)
    draw.line((x + 10, y + 15, x + 34, y + 15), fill=color, width=2)
    draw.line((x + 10, y + 26, x + 36, y + 26), fill=color, width=2)
    draw.line((x + 10, y + 37, x + 28, y + 37), fill=color, width=2)
    draw.line((x + 32, y + 58, x + 46, y + 44), fill=color, width=3)


def draw_audio_icon(draw, x, y, color):
    heights = [18, 34, 50, 28, 44, 22, 36]
    for i, h in enumerate(heights):
        bx = x + i * 8
        draw.rounded_rectangle((bx, y + 50 - h, bx + 4, y + 50), radius=2, fill=color)


def draw_voice_icon(draw, x, y, color):
    draw.rounded_rectangle((x + 18, y, x + 36, y + 34), radius=9, outline=color, width=3)
    draw.line((x + 27, y + 34, x + 27, y + 48), fill=color, width=3)
    draw.line((x + 16, y + 48, x + 38, y + 48), fill=color, width=3)
    draw.arc((x + 4, y + 8, x + 50, y + 42), start=200, end=340, fill=color, width=3)
    draw.arc((x - 4, y - 2, x + 58, y + 52), start=205, end=335, fill=color, width=2)


def draw_share_icon(draw, x, y, color):
    pts = [(x + 10, y + 28), (x + 40, y + 8), (x + 40, y + 48)]
    draw.line((pts[0], pts[1]), fill=color, width=3)
    draw.line((pts[0], pts[2]), fill=color, width=3)
    draw.line((pts[1], pts[2]), fill=color, width=2)
    for px, py in pts:
        draw.ellipse((px - 7, py - 7, px + 7, py + 7), fill=PAPER, outline=color, width=3)


def main():
    image = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(image)

    # Header
    draw.rectangle((0, 0, WIDTH, 262), fill=DEEP)
    draw.rectangle((0, 0, WIDTH, 6), fill=ACCENT)
    draw.text((64, 42), "一人短剧厂牌 · 政策拆解", font=font(22), fill=LABEL, anchor="lt")
    draw.text((64, 84), "一部短剧的授权链", font=font(58, title=True), fill=PAPER, anchor="lt")
    draw.text((64, 166), "从剧本到分发，四道要留证据的关口", font=font(27), fill="#C7CFD1", anchor="lt")
    draw.text((64, 214), "依据《网络视听领域版权保护行业自律公约》第一、二、四、五、六条", font=font(19), fill=LABEL, anchor="lt")

    # Timeline spine
    spine_x = 106
    draw.line((spine_x, 328, spine_x, 1072), fill=RULE, width=4)
    for mid_y in (438, 646, 854):
        draw.ellipse((spine_x - 7, mid_y - 7, spine_x + 7, mid_y + 7), fill=PALE, outline=RULE, width=2)

    rows = [
        (
            "01",
            "剧本",
            "原著 → 版权方 → 编剧 → 你；“买了剧本”不等于拿到改编权。",
            "留证：授权链合同 / 权利种类、期限、平台",
            draw_script_icon,
        ),
        (
            "02",
            "音乐 / 音频",
            "OST、配乐、配音、朗诵；平台能下载，不等于能商用。",
            "留证：曲库或版权方授权 / 使用范围",
            draw_audio_icon,
        ),
        (
            "03",
            "人脸 / 声音",
            "AI 训练、换脸、换声、数字人；演员、群演、配音都要书面同意。",
            "留证：AI 使用条款 / 同意与标识",
            draw_voice_icon,
        ),
        (
            "04",
            "分发 / 二创",
            "官方切片、授权账号；下架后别换号重传，容易算重复侵权。",
            "留证：切片授权 / 投诉处置记录",
            draw_share_icon,
        ),
    ]

    row_y = [322, 530, 738, 946]
    for index, (num, title, body, evidence, icon_fn) in enumerate(rows):
        y = row_y[index]
        # Node
        draw.ellipse((spine_x - 31, y + 14, spine_x + 31, y + 76), fill=INK, outline=PAPER, width=5)
        draw.text((spine_x, y + 27), num, font=font(25, bold=True), fill=PAPER, anchor="mt")
        # Branch
        draw.line((spine_x + 32, y + 45, 178, y + 45), fill=RULE, width=2)
        # Text
        draw.text((196, y), title, font=font(35, bold=True), fill=INK, anchor="lt")
        draw.text((196, y + 54), body, font=font(23), fill=INK, anchor="lt")
        draw.text((196, y + 104), evidence, font=font(19, bold=True), fill=TEAL, anchor="lt")
        # Icon at right
        icon_fn(draw, 966, y + 12, MUTED)
        # Rule
        if index < 3:
            draw.line((196, y + 166, 1016, y + 166), fill=RULE, width=2)

    # Bottom statement
    band_top = 1112
    draw.rectangle((0, band_top, WIDTH, 1272), fill=DEEP)
    draw.rectangle((64, band_top + 28, 72, band_top + 120), fill=ACCENT)
    draw.text((96, band_top + 26), "先授权、后使用，先合规、后传播", font=font(33, title=True), fill=PAPER, anchor="lt")
    draw.text((96, band_top + 82), "合同里至少写清：权利、范围、期限、平台、AI 使用、转授权", font=font(21), fill="#C7CFD1", anchor="lt")
    draw.text((96, band_top + 120), "缺哪份，补哪份；合同没写到的，补补充协议。", font=font(19), fill=LABEL, anchor="lt")

    # Footer
    draw.text((64, 1298), "一人短剧厂牌整理｜示意图，不构成法律意见", font=font(18), fill=MUTED, anchor="lt")

    image.save(OUTPUT, optimize=True)

    # ── Cover 900×383, central 383×383 safe zone ──
    cw, ch = 900, 383
    cover = Image.new("RGB", (cw, ch), DEEP)
    cd = ImageDraw.Draw(cover)
    cd.rectangle((0, 0, cw, 6), fill=ACCENT)
    # Decorative chain outside the 1:1 crop
    for cx, cy in [(82, 312), (146, 312), (214, 312)]:
        cd.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), outline="#5F7278", width=2)
    cd.line((96, 312, 132, 312), fill="#5F7278", width=2)
    cd.line((160, 312, 200, 312), fill="#5F7278", width=2)
    for cx, cy in [(686, 70), (750, 70), (814, 70)]:
        cd.ellipse((cx - 11, cy - 11, cx + 11, cy + 11), outline="#5F7278", width=2)
    # Central safe-zone block: x 258..642
    cd.text((450, 54), "一人短剧厂牌 · 政策拆解", font=font(18), fill=LABEL, anchor="mt")
    cd.text((450, 92), "先授权、后使用", font=font(48, title=True), fill=PAPER, anchor="mt")
    cd.text((450, 170), "短剧的授权链，该怎么补", font=font(25), fill="#C7CFD1", anchor="mt")
    cd.line((330, 218, 570, 218), fill=ACCENT, width=3)
    cd.text((450, 240), "剧本 · 音乐 · 脸和声音 · 分发", font=font(20), fill=LABEL, anchor="mt")
    cd.text((450, 286), "总局指导 · 版权自律公约 12 条", font=font(18), fill="#9EADB2", anchor="mt")
    cd.text((450, 316), "2026-11-27 发布", font=font(17), fill="#9EADB2", anchor="mt")
    cover.save(COVER, optimize=True)

    # Width checks
    check = ImageDraw.Draw(image)
    checks = [
        ("一部短剧的授权链", font(58, title=True), 950),
        ("从剧本到分发，四道要留证据的关口", font(27), 950),
        ("原著 → 版权方 → 编剧 → 你；“买了剧本”不等于拿到改编权。", font(23), 760),
        ("AI 训练、换脸、换声、数字人；演员、群演、配音都要书面同意。", font(23), 760),
        ("合同里至少写清：权利、范围、期限、平台、AI 使用、转授权", font(21), 900),
        ("先授权、后使用", font(48, title=True), 360),
        ("短剧的授权链，该怎么补", font(25), 360),
        ("总局指导 · 版权自律公约 12 条", font(18), 360),
        ("2026-11-27 发布", font(17), 360),
    ]
    for text, f, limit in checks:
        width = check.textlength(text, font=f)
        print(f"{width:7.1f} / {limit}  {text[:20]}")
        assert width <= limit, text

    print(f"saved {OUTPUT.name} {image.size}")
    print(f"saved {COVER.name} {cover.size}")


if __name__ == "__main__":
    main()
