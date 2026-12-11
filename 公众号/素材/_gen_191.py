from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FONT = '/System/Library/Fonts/Hiragino Sans GB.ttc'
SERIF = '/System/Library/Fonts/Supplemental/Songti.ttc'

PAPER = '#F6F2E9'
CARD = '#FFFCF6'
INK = '#182F2C'
MUTED = '#50635D'
GREEN = '#256754'
PALE_GREEN = '#DCE9DD'
ORANGE = '#8E3B2D'
PALE_ORANGE = '#F4E0D4'
GOLD = '#F0BE77'
LINE = '#D3DAD0'


def draw_text(draw, xy, value, size, color=INK, *, anchor='lt', bold=False,
              serif=False, bounds=None):
    font_path = SERIF if serif else FONT
    font_index = 2 if bold and not serif else 0
    font = ImageFont.truetype(font_path, size, index=font_index)
    if bounds is not None:
        left, top, right, bottom = draw.textbbox(xy, value, font=font, anchor=anchor)
        assert bounds[0] <= left <= right <= bounds[2], (value, (left, right), bounds)
        assert bounds[1] <= top <= bottom <= bounds[3], (value, (top, bottom), bounds)
    draw.text(xy, value, fill=color, font=font, anchor=anchor)


def arrow(draw, x1, y, x2, color=MUTED):
    draw.line((x1, y, x2 - 8, y), fill=color, width=4)
    draw.polygon([(x2 - 10, y - 8), (x2, y), (x2 - 10, y + 8)], fill=color)


def body():
    image = Image.new('RGB', (1080, 1350), PAPER)
    draw = ImageDraw.Draw(image)
    safe = (72, 0, 1008, 1350)
    draw.rectangle((0, 0, 1079, 11), fill=GREEN)

    draw_text(draw, (72, 52), '分账剧年报 · 截至 2026-12-07', 29, GREEN, bold=True, bounds=safe)
    draw_text(draw, (72, 96), 'AI中剧：供给到了，收入没到', 62, serif=True, bounds=safe)
    draw_text(draw, (72, 198), '2026上半年：13部，均未进中剧热播前十', 29, MUTED, bounds=safe)

    # 三道口子
    card1 = (72, 264, 1008, 566)
    draw.rounded_rectangle(card1, radius=24, fill=CARD, outline=LINE, width=2)
    draw_text(draw, (100, 288), '供给 → 播放 → 分账，三道口子', 30, bold=True, bounds=card1)

    stages = (
        ('供给', '约两成', 'AI中剧占中剧数量', PALE_GREEN, GREEN, 100, 370),
        ('播放', '不足 1%', '累计有效播放占比', PALE_ORANGE, ORANGE, 400, 670),
        ('分账', '破 100 万', '《试婚丫鬟》最高', PALE_GREEN, GREEN, 700, 970),
    )
    for label, big, sub, fill, color, left, right in stages:
        box = (left, 340, right, 508)
        draw.rounded_rectangle(box, radius=18, fill=fill)
        draw_text(draw, (left + 20, 356), label, 25, MUTED, bounds=box)
        draw_text(draw, (left + 20, 394), big, 44, color, bold=True, bounds=box)
        draw_text(draw, (left + 20, 470), sub, 20, MUTED, bounds=box)

    arrow(draw, 372, 424, 398)
    arrow(draw, 672, 424, 698)
    draw_text(draw, (100, 526), '两成是数量口径，不是播放或收入口径。', 22, MUTED, bounds=card1)

    # 分账量级对照
    card2 = (72, 596, 1008, 980)
    draw.rounded_rectangle(card2, radius=24, fill=CARD, outline=LINE, width=2)
    draw_text(draw, (100, 616), '同一张年榜，两个量级', 40, bold=True, bounds=card2)
    draw_text(draw, (100, 668), '分账票房（万元）', 22, MUTED, bounds=card2)

    draw_text(draw, (100, 708), '真人中剧《重案六组》', 24, bold=True, bounds=card2)
    draw_text(draw, (100, 744), '投入约1000万元', 20, MUTED, bounds=card2)
    draw.rounded_rectangle((400, 706, 930, 746), radius=8, fill=GREEN)
    draw_text(draw, (910, 726), '6070万元', 22, CARD, anchor='rt', bold=True, bounds=card2)

    draw_text(draw, (100, 822), 'AI中剧《试婚丫鬟》', 24, bold=True, bounds=card2)
    draw_text(draw, (100, 858), '目前可查最高', 20, MUTED, bounds=card2)
    draw.rounded_rectangle((400, 820, 409, 860), radius=3, fill=ORANGE)
    draw_text(draw, (425, 840), '破100万元', 26, ORANGE, bold=True, bounds=card2)

    draw_text(draw, (100, 906), '同一比例尺下，百万级只剩一条细线。', 22, MUTED, bounds=card2)
    draw_text(draw, (100, 944), '真人长剧冠军《老舅》7747万元，同为真人项目。', 20, MUTED, bounds=card2)

    # 激励门槛
    card3 = (72, 1010, 1008, 1240)
    draw.rounded_rectangle(card3, radius=24, fill=CARD, outline=LINE, width=2)
    draw_text(draw, (100, 1030), '平台的激励，都带门槛', 40, bold=True, bounds=card3)
    rows = (
        '腾讯：分账超100万元的部分，才补15%',
        '芒果：票房超100万元，才享120%系数',
        '爱奇艺：120%系数给独家作品',
    )
    for index, text in enumerate(rows):
        y = 1088 + index * 40
        draw.rectangle((100, y + 8, 110, y + 18), fill=GREEN)
        draw_text(draw, (126, y), text, 24, bounds=card3)
    draw_text(draw, (100, 1200), '奖励是给过线项目的，不是普惠补贴。', 24, ORANGE, bold=True, bounds=card3)

    draw.line((72, 1256, 1008, 1256), fill=LINE, width=2)
    draw_text(draw, (72, 1268), '两成为数量口径；13部/不足1%为2026上半年；来源：影视独舌、传媒内参。', 19, MUTED, bounds=safe)
    draw_text(draw, (72, 1304), '《试婚丫鬟》破百万元为传媒内参口径，未见平台逐项公开。', 19, MUTED, bounds=safe)
    return image


def cover():
    image = Image.new('RGB', (900, 383), INK)
    draw = ImageDraw.Draw(image)
    center = (270, 0, 630, 383)
    draw.rectangle((0, 0, 899, 7), fill=GOLD)

    draw_text(draw, (450, 60), '两成供给', 58, GOLD, anchor='mt', bold=True, bounds=center)
    draw_text(draw, (450, 146), '不足 1% 播放', 34, PAPER, anchor='mt', bounds=center)
    draw.line((342, 212, 558, 212), fill='#4C7468', width=2)
    draw_text(draw, (450, 236), 'AI中剧的分账账本', 23, '#BFDACB', anchor='mt', bounds=center)
    draw_text(draw, (450, 290), '13部 · 最高破百万', 22, PAPER, anchor='mt', bounds=center)
    return image


def main():
    body_image = body()
    cover_image = cover()
    assert body_image.size == (1080, 1350)
    assert cover_image.size == (900, 383)
    body_image.save(ROOT / '191_图1_AI中剧三道口子_1080.png', optimize=True)
    cover_image.save(ROOT / '封面_191_两成供给_900x383.png', optimize=True)
    print('191 body and cover generated; all text bounds passed')


if __name__ == '__main__':
    main()
