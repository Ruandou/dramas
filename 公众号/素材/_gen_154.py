"""Render the three-episode 'payment shift' graphic for article 154."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


WIDTH, HEIGHT = 1080, 1180
PAPER = "#F5EBDC"
INK = "#2A1D18"
DEEP = "#2A1D18"
ACCENT = "#B65A35"
MUTED = "#6E574B"
RULE = "#D3BFA8"

HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
NOTO = Path("/usr/share/fonts/opentype/noto")
OUTPUT = Path(__file__).with_name("154_图1_改命账单_1080.png")


def font(size, *, title=False, bold=False):
    if title and SONGTI.is_file():
        return ImageFont.truetype(str(SONGTI), size, index=0)
    if HIRAGINO.is_file():
        return ImageFont.truetype(str(HIRAGINO), size, index=2 if bold else 0)
    family = "Serif" if title else "Sans"
    weight = "Bold" if title or bold else "Regular"
    return ImageFont.truetype(str(NOTO / f"Noto{family}CJK-{weight}.ttc"), size, index=2)


def main():
    image = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(image)

    draw.rectangle((0, 0, WIDTH, 252), fill=DEEP)
    draw.text((58, 52), "三集改命，三次换人付账", font=font(72, title=True), fill=PAPER, anchor="lt")
    draw.text((62, 158), "《天地男儿》第 4–6 集", font=font(34), fill="#D9BE9D", anchor="lt")

    rows = [
        ("第 4 集", "救回女儿", "古臻父母被张航杀害", "钩子：谁家被改写"),
        ("第 5 集", "让宋阳抓张航", "秘密漏给张洛阳", "钩子：对手开始反制"),
        ("第 6 集", "报警抓张航", "父母死于正阳集团强拆", "钩子：神仙身份要穿帮"),
    ]
    top = 296
    for index, (ep, action, cost, hook) in enumerate(rows):
        draw.text((58, top + 4), ep, font=font(48, bold=True), fill=ACCENT, anchor="lt")
        draw.text((250, top), action, font=font(40, bold=True), fill=INK, anchor="lt")
        draw.text((250, top + 56), "代价：" + cost, font=font(33), fill=MUTED, anchor="lt")
        draw.text((250, top + 108), hook, font=font(29), fill=ACCENT, anchor="lt")
        if index < len(rows) - 1:
            draw.line((58, top + 188, 1022, top + 188), fill=RULE, width=2)
        top += 238

    draw.rectangle((58, 1014, 1022, 1104), fill="#EAD6BF")
    draw.text((82, 1036), "每次改命，编剧都换一个付款人", font=font(34, bold=True), fill=INK, anchor="lt")

    draw.text((60, 1122), "来源：爱奇艺《天地男儿》分集剧情", font=font(26), fill=MUTED, anchor="lt")
    draw.text((60, 1154), "第 4–6 集 ｜ 一人短剧厂牌整理", font=font(26), fill=MUTED, anchor="lt")

    image.save(OUTPUT, optimize=True)


if __name__ == "__main__":
    main()
