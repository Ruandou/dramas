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

TOTAL = 85000
BLOCKED = 27000
RESCAN = 58000
INFRINGE = 16044
PORTRAIT = 14602
VOICE = 139
OTHER = 1303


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


def body():
    image = Image.new('RGB', (1080, 1350), PAPER)
    draw = ImageDraw.Draw(image)
    safe = (72, 0, 1008, 1350)
    draw.rectangle((0, 0, 1079, 11), fill=GREEN)

    draw_text(draw, (72, 56), '红果短剧 · 治理公告', 32, GREEN, bold=True, bounds=safe)
    draw_text(draw, (72, 104), '11月以来 8.5万部', 76, serif=True, bounds=safe)
    draw_text(draw, (72, 224), '两种处置动作的合计，不是新增违规总量', 33, MUTED, bounds=safe)

    # 8.5万 = 2.7万 + 5.8万
    card1 = (72, 306, 1008, 570)
    draw.rounded_rectangle(card1, radius=24, fill=CARD, outline=LINE, width=2)
    draw_text(draw, (100, 328), '违规微短剧 · 两种处置', 28, MUTED, bounds=card1)
    badge = (770, 320, 950, 368)
    draw.rounded_rectangle(badge, radius=24, fill=GREEN)
    draw_text(draw, (860, 344), '合计 8.5万部', 28, CARD, anchor='mm', bold=True, bounds=badge)

    block_a = (100, 386, 500, 546)
    block_b = (540, 386, 940, 546)
    draw.rounded_rectangle(block_a, radius=20, fill=PALE_GREEN)
    draw.rounded_rectangle(block_b, radius=20, fill=PALE_ORANGE)
    draw_text(draw, (124, 400), '2.7万部', 54, GREEN, bold=True, bounds=block_a)
    draw_text(draw, (124, 472), '审核拦截', 32, INK, bounds=block_a)
    draw_text(draw, (124, 512), '未上线播出', 26, MUTED, bounds=block_a)
    draw_text(draw, (564, 400), '5.8万部', 54, ORANGE, bold=True, bounds=block_b)
    draw_text(draw, (564, 472), '回扫下架', 32, INK, bounds=block_b)
    draw_text(draw, (564, 512), '低俗有害、同质化等', 25, MUTED, bounds=block_b)
    draw_text(draw, (520, 466), '+', 46, MUTED, anchor='mm', bold=True, bounds=safe)

    # 侵权账
    card2 = (72, 600, 1008, 940)
    draw.rounded_rectangle(card2, radius=24, fill=CARD, outline=LINE, width=2)
    draw_text(draw, (100, 620), '侵权违规内容 16044 部', 42, bold=True, bounds=card2)
    draw_text(draw, (100, 676), '按三个分项复算占比', 26, MUTED, bounds=card2)

    rows = (
        ('肖像侵权', PORTRAIT, '91.0%', ORANGE),
        ('声音侵权', VOICE, '0.9%', MUTED),
        ('抄袭盗版等', OTHER, '8.1%', MUTED),
    )
    for index, (label, value, share, color) in enumerate(rows):
        top = 712 + index * 72
        draw_text(draw, (100, top), label, 30, INK, bounds=card2)
        draw_text(draw, (975, top), f'{value} 部 · {share}', 29, color,
                  anchor='rt', bold=True, bounds=card2)
        bar_left, bar_right = 100, 980
        width = max(4, int((bar_right - bar_left) * value / INFRINGE))
        draw.rounded_rectangle((bar_left, top + 40, bar_right, top + 56), radius=8, fill=LINE)
        draw.rounded_rectangle((bar_left, top + 40, bar_left + width, top + 56), radius=8, fill=color)

    # 剧名与儿童
    small_a = (72, 970, 520, 1120)
    small_b = (560, 970, 1008, 1120)
    for box in (small_a, small_b):
        draw.rounded_rectangle(box, radius=20, fill=CARD, outline=LINE, width=2)
    draw_text(draw, (98, 988), '违规剧名', 26, MUTED, bounds=small_a)
    draw_text(draw, (98, 1022), '11534 个', 48, bold=True, bounds=small_a)
    draw_text(draw, (98, 1084), '不是11534部剧', 23, MUTED, bounds=small_a)
    draw_text(draw, (586, 988), '涉儿童违规', 26, MUTED, bounds=small_b)
    draw_text(draw, (586, 1022), '300 余部', 48, bold=True, bounds=small_b)
    draw_text(draw, (586, 1084), '11月以来拦截并处置', 23, MUTED, bounds=small_b)

    # 口径提醒
    draw.line((72, 1150, 1008, 1150), fill=LINE, width=2)
    draw_text(draw, (72, 1162), '口径提醒', 28, GREEN, bold=True, bounds=safe)
    draw_text(draw, (72, 1202), '11月公告43992部（截至2026年10月，疑似肖像，99%前置）', 26, INK, bounds=safe)
    draw_text(draw, (72, 1238), '与8.5万不是同一统计期，不能相加或推升降。', 26, INK, bounds=safe)
    draw_text(draw, (72, 1274), '总局今年以来19.5万、28万部次与红果8.5万部单位不同，不能相除。', 26, INK, bounds=safe)
    draw_text(draw, (72, 1318), '来源：红果公告，北京日报2026-12-10转述。', 20, MUTED, bounds=safe)
    return image


def cover():
    image = Image.new('RGB', (900, 383), INK)
    draw = ImageDraw.Draw(image)
    center = (270, 0, 630, 383)
    draw.rectangle((0, 0, 899, 7), fill=GOLD)

    draw_text(draw, (450, 46), '8.5万部', 86, GOLD, anchor='mt', bold=True, bounds=center)
    draw_text(draw, (450, 170), '拦下2.7万 回扫5.8万', 33, PAPER, anchor='mt', bounds=center)
    draw_text(draw, (450, 226), '不是新增违规总量', 27, '#BFDACB', anchor='mt', bounds=center)
    draw.line((342, 286, 558, 286), fill='#4C7468', width=2)
    draw_text(draw, (450, 302), '红果治理账单', 26, PAPER, anchor='mt', bounds=center)
    return image


def main():
    body_image = body()
    cover_image = cover()
    assert body_image.size == (1080, 1350)
    assert cover_image.size == (900, 383)
    body_image.save(ROOT / '189_图1_红果治理账单_1080.png', optimize=True)
    cover_image.save(ROOT / '封面_189_红果治理账单_900x383.png', optimize=True)
    print('189 body and cover generated; all text bounds passed')


if __name__ == '__main__':
    main()
