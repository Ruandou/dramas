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

MAIN_MINUTES = 40
BRANCH_MINUTES = (20, 20, 20)
TOTAL_MINUTES = MAIN_MINUTES + sum(BRANCH_MINUTES)
THRESHOLDS = (
    ('抖音', '常规≥30；IP·精品≥90', 90),
    ('快手', '磁力新剧·互动掘金', 80),
    ('天马', '11 月商业合作', 120),
)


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
    draw_text(draw, (72, 66), '互动剧成片时长示例', 36, GREEN, bold=True, bounds=safe)
    draw_text(draw, (72, 135), '一部100分钟的互动剧', 72, serif=True, bounds=safe)
    draw_text(draw, (72, 246), '主线 40 分钟，另有三条独立分支', 40, MUTED, bounds=safe)

    labels = ('主线', '分支 A', '分支 B', '分支 C')
    minutes = (MAIN_MINUTES, *BRANCH_MINUTES)
    widths = [duration * 912 // TOTAL_MINUTES for duration in minutes]
    widths[-1] = 912 - sum(widths[:-1])
    left = 72
    for label, duration, width in zip(labels, minutes, widths):
        is_main = label == '主线'
        right = left + width
        draw.rounded_rectangle(
            (left, 323, right, 471),
            radius=20,
            fill=GREEN if is_main else PALE_GREEN,
        )
        bounds = (left, 323, right, 471)
        text_x = left + 22 if is_main else (left + right) // 2
        text_anchor = 'lt' if is_main else 'mt'
        draw_text(draw, (text_x, 345), label, 36, CARD if is_main else GREEN,
                  anchor=text_anchor, bounds=bounds)
        draw_text(draw, (text_x, 404), f'{duration} 分钟', 40, CARD if is_main else INK,
                  anchor=text_anchor, bold=True, bounds=bounds)
        left = right + 8

    draw_text(draw, (72, 516), '分支素材互不重叠，按有效成片时长相加。', 35, MUTED, bounds=safe)
    draw.line((72, 586, 1008, 586), fill=LINE, width=2)
    draw_text(draw, (72, 623), '按公开资料对照时长门槛', 48, bold=True, bounds=safe)

    for index, (platform, route, threshold) in enumerate(THRESHOLDS):
        top = 708 + index * 154
        row = (72, top, 1008, top + 136)
        remaining = threshold - TOTAL_MINUTES
        result = f'还差 {remaining} 分钟' if remaining > 0 else '时长达线'
        result_color = ORANGE if remaining > 0 else GREEN
        result_bg = PALE_ORANGE if remaining > 0 else PALE_GREEN

        draw.rounded_rectangle(row, radius=23, fill=CARD, outline=LINE, width=2)
        draw_text(draw, (101, top + 21), platform, 44, bold=True, bounds=row)
        draw_text(draw, (101, top + 79), route, 35, MUTED, bounds=row)
        draw_text(draw, (975, top + 21), f'至少 {threshold} 分钟', 42,
                  anchor='rt', bold=True, bounds=row)
        badge = (719, top + 74, 975, top + 124)
        draw.rounded_rectangle(badge, radius=22, fill=result_bg)
        draw_text(draw, (847, top + 99), result, 33, result_color, anchor='mm',
                  bold=True, bounds=badge)

    draw_text(draw, (72, 1211), '图中只对照时长，资格与评级另核。', 35, INK, bounds=safe)
    draw_text(draw, (72, 1266), '天马门槛据流媒体网 11 月 20 日汇编。', 34, MUTED, bounds=safe)
    return image


def cover():
    image = Image.new('RGB', (900, 383), INK)
    draw = ImageDraw.Draw(image)
    branch = '#4C7468'
    draw.rectangle((0, 0, 899, 7), fill=GOLD)

    for mirror in (False, True):
        for offset in (69, 0, -69):
            points = [(20, 192 + offset), (101, 192 + offset), (174, 192), (225, 192)]
            if mirror:
                points = [(899 - x, y) for x, y in points]
            draw.line(points, fill=branch, width=3, joint='curve')
            x, y = points[1]
            draw.ellipse((x - 5, y - 5, x + 5, y + 5), fill=GOLD if offset == 0 else branch)

    center = (276, 0, 624, 383)
    draw_text(draw, (450, 77), '100分钟', 83, GOLD, anchor='mt', bold=True, bounds=center)
    draw_text(draw, (450, 187), '互动剧能报哪家？', 41, PAPER, anchor='mt',
              serif=True, bounds=center)
    draw.line((342, 267, 558, 267), fill=branch, width=2)
    draw_text(draw, (450, 292), '抖音 · 快手 · 天马', 29, '#BFDACB', anchor='mt',
              bounds=center)
    return image


def main():
    body_image = body()
    cover_image = cover()
    assert body_image.size == (1080, 1350)
    assert cover_image.size == (900, 383)
    body_image.save(ROOT / '188_图1_三家三账本_1080.png', optimize=True)
    cover_image.save(ROOT / '封面_188_三家三账本_900x383.png', optimize=True)
    print('188 body and cover generated; all text bounds passed')


if __name__ == '__main__':
    main()
