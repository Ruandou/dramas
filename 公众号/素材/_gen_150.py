"""Render the case-notice graphic for article 150."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


WIDTH, HEIGHT = 1080, 1120
PAPER = "#EEF3F6"
WHITE = "#FCFDFE"
INK = "#163044"
MUTED = "#485F70"
RULE = "#C9D8DF"
BLUE = "#183E59"
PALE = "#BDEBF7"
LIGHT = "#E5F4F8"

HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
NOTO = Path("/usr/share/fonts/opentype/noto")
OUTPUT = Path(__file__).with_name("150_图1_通报处置对象_1080.png")


def font(size, *, bold=False):
    if HIRAGINO.is_file():
        return ImageFont.truetype(str(HIRAGINO), size, index=2 if bold else 0)
    filename = "NotoSansCJK-Bold.ttc" if bold else "NotoSansCJK-Regular.ttc"
    return ImageFont.truetype(str(NOTO / filename), size, index=2)


def draw_group(draw, *, top, bottom, label, headline, detail, highlight=False):
    fill, label_color, title_color, detail_color = (
        (BLUE, PALE, WHITE, LIGHT) if highlight else (WHITE, BLUE, INK, MUTED)
    )
    draw.rounded_rectangle((58, top, 1022, bottom), radius=19, fill=fill)
    draw.text((96, top + 27), label, font=font(35, bold=True), fill=label_color, anchor="lt")
    draw.text((96, top + 83), headline, font=font(49, bold=True), fill=title_color, anchor="lt")
    draw.text((96, top + 155), detail, font=font(38), fill=detail_color, anchor="lt")


def main():
    image = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(image)

    draw.text((57, 68), "通报里的处置对象", font=font(76, bold=True), fill=INK, anchor="lt")
    draw.text(
        (58, 166), "国家广播电视总局 2026-11-28 通报",
        font=font(34), fill=MUTED, anchor="lt",
    )
    draw.line((58, 230, 1022, 230), fill=RULE, width=2)

    draw_group(
        draw, top=269, bottom=482, label="作品层",
        headline="平台拦截、处置违规剧集",
        detail="通报列举了低俗微短剧案例",
    )
    draw_group(
        draw, top=502, bottom=727, label="制作机构",
        headline="红果对相关机构限期整改",
        detail="整改期内，相关微短剧提级审核", highlight=True,
    )
    draw_group(
        draw, top=747, bottom=960, label="传播端",
        headline="微信处置相关小程序",
        detail="通报举例涉及传播侵权盗版微短剧",
    )

    draw.text(
        (58, 1013), "通报未披露具体整改期限与流程",
        font=font(35), fill=MUTED, anchor="lt",
    )
    draw.text((1022, 1070), "一人短剧厂牌 整理", font=font(28), fill=MUTED, anchor="rt")

    image.save(OUTPUT, optimize=True)


if __name__ == "__main__":
    main()
