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


def dashed_h(draw, x1, x2, y, color, width=4, dash=16, gap=10):
    x = x1
    while x < x2:
        draw.line((x, y, min(x + dash, x2), y), fill=color, width=width)
        x += dash + gap


def body():
    image = Image.new('RGB', (1080, 1350), PAPER)
    draw = ImageDraw.Draw(image)
    safe = (72, 0, 1008, 1350)
    draw.rectangle((0, 0, 1079, 11), fill=GREEN)

    draw_text(draw, (72, 52), 'AI短剧承制 · 2026-12', 29, GREEN, bold=True, bounds=safe)
    draw_text(draw, (72, 96), '报价往下，成本不动', 68, serif=True, bounds=safe)
    draw_text(draw, (72, 198), '几十元一分钟的报价，已经在成本线以下', 29, MUTED, bounds=safe)

    # 报价 vs 成本线
    card1 = (72, 264, 1008, 770)
    draw.rounded_rectangle(card1, radius=24, fill=CARD, outline=LINE, width=2)
    draw_text(draw, (100, 286), '承制报价 vs 一分钟成本', 38, bold=True, bounds=card1)
    draw_text(draw, (100, 340), 'S级报价可达7000—8000元/分钟（未按比例）', 20, MUTED, bounds=card1)

    # 图表区
    draw.line((150, 390, 150, 680), fill=LINE, width=2)
    draw.line((150, 680, 940, 680), fill=LINE, width=2)
    draw_text(draw, (132, 470), '2000', 19, MUTED, anchor='rm', bounds=card1)
    draw_text(draw, (132, 680), '0', 19, MUTED, anchor='rm', bounds=card1)
    draw_text(draw, (132, 556), '1000', 19, ORANGE, anchor='rm', bold=True, bounds=card1)

    # 倒挂区
    draw.polygon([(566, 556), (902, 648), (902, 556)], fill=PALE_ORANGE)

    dashed_h(draw, 150, 940, 556, ORANGE)
    draw_text(draw, (934, 524), '综合成本 ≥1000元/分钟', 21, ORANGE, anchor='rt', bold=True, bounds=card1)

    points = [(170, 470), (330, 498), (500, 540), (640, 584), (760, 620), (902, 648)]
    draw.line(points, fill=GREEN, width=6, joint='curve')
    for x, y in points:
        draw.ellipse((x - 6, y - 6, x + 6, y + 6), fill=GREEN)
    draw_text(draw, (176, 436), '1500—2000元/分钟', 22, GREEN, bold=True, bounds=card1)
    draw_text(draw, (896, 612), '几十元', 22, ORANGE, anchor='rt', bold=True, bounds=card1)
    draw_text(draw, (934, 700), '时间 / 订单批次 →', 18, MUTED, anchor='rt', bounds=card1)
    draw_text(draw, (100, 738), '阴影区：报价低于成本线', 19, ORANGE, bold=True, bounds=card1)

    # 四个数字
    card2 = (72, 800, 1008, 1096)
    draw.rounded_rectangle(card2, radius=24, fill=CARD, outline=LINE, width=2)
    draw_text(draw, (100, 820), '同一轮调整，四个数字', 36, bold=True, bounds=card2)

    cells = (
        ('7000多部', '单公司下架（含逆袭两三千部）', 100, 870, 530, 966),
        ('300 → 40 部', '月产量，李杰团队', 550, 870, 980, 966),
        ('0.2%—0.3%', '行业爆款率，受访者估算', 100, 982, 530, 1078),
        ('514', '剧本50 / 宣发40 / 制作10', 550, 982, 980, 1078),
    )
    for big, sub, left, top, right, bottom in cells:
        box = (left, top, right, bottom)
        draw.rounded_rectangle(box, radius=16, fill=PALE_GREEN)
        draw_text(draw, (left + 20, top + 14), big, 34, GREEN, bold=True, bounds=box)
        draw_text(draw, (left + 20, top + 62), sub, 20, MUTED, bounds=box)

    # 接单三笔账
    card3 = (72, 1126, 1008, 1276)
    draw.rounded_rectangle(card3, radius=24, fill=CARD, outline=LINE, width=2)
    draw_text(draw, (100, 1142), '接单前先算清成本', 32, bold=True, bounds=card3)
    rows = (
        '人力五六百 + 算力、场地：一分钟综合成本≥1000元',
        '百度承制：100分钟算力8000元，提供6000元算力，先倒贴2000元',
        '承制单不是利润：返工、垫资、仲裁都要进报价单',
    )
    for index, text in enumerate(rows):
        y = 1186 + index * 30
        draw.rectangle((100, y + 7, 108, y + 15), fill=ORANGE)
        draw_text(draw, (120, y), text, 21, bounds=card3)

    draw.line((72, 1292, 1008, 1292), fill=LINE, width=2)
    draw_text(draw, (72, 1304), '价格为受访者经历，不代表行业均价；来源：最话FunTalk（投资界）。', 19, MUTED, bounds=safe)
    return image


def cover():
    image = Image.new('RGB', (900, 383), INK)
    draw = ImageDraw.Draw(image)
    center = (270, 0, 630, 383)
    draw.rectangle((0, 0, 899, 7), fill=GOLD)

    draw_text(draw, (450, 58), '承制价跌到几十元', 44, GOLD, anchor='mt', bold=True, bounds=center)
    draw_text(draw, (450, 144), '一分钟成本至少一千', 30, PAPER, anchor='mt', bounds=center)
    draw.line((342, 206, 558, 206), fill='#4C7468', width=2)
    draw_text(draw, (450, 228), '2000 → 几十', 24, '#BFDACB', anchor='mt', bounds=center)
    draw_text(draw, (450, 282), '单公司7000部下架', 22, PAPER, anchor='mt', bounds=center)
    return image


def main():
    body_image = body()
    cover_image = cover()
    assert body_image.size == (1080, 1350)
    assert cover_image.size == (900, 383)
    body_image.save(ROOT / '192_图1_承制价与成本线_1080.png', optimize=True)
    cover_image.save(ROOT / '封面_192_承制价_900x383.png', optimize=True)
    print('192 body and cover generated; all text bounds passed')


if __name__ == '__main__':
    main()
