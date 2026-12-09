from pathlib import Path
from math import atan2, cos, sin, pi
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
PAPER, INK = '#F5F1E8', '#1B302F'
GREEN, AMBER, RED = '#257568', '#A16A21', '#AB4D3C'
MUTED, LINE = '#607370', '#D4DCD4'
GOLD, SOFT = '#D6B06A', '#B4CBC2'
FONT = '/System/Library/Fonts/Hiragino Sans GB.ttc'
SERIF = '/System/Library/Fonts/Supplemental/Songti.ttc'


def text(d, xy, value, size, color=INK, *, anchor='lt', bold=False, serif=False, bounds=None):
    f = ImageFont.truetype(SERIF if serif else FONT, size, index=0 if serif or not bold else 2)
    box = d.textbbox(xy, value, font=f, anchor=anchor)
    if bounds:
        l, t, r, b = bounds
        assert l <= box[0] <= box[2] <= r and t <= box[1] <= box[3] <= b, (value, box, bounds)
    d.text(xy, value, fill=color, font=f, anchor=anchor)


def arrow(d, points, color, width=4):
    d.line(points, fill=color, width=width, joint='curve')
    x, y = points[-1]
    a = atan2(y - points[-2][1], x - points[-2][0])
    d.polygon([(x, y), (x - 14*cos(a-pi/6), y - 14*sin(a-pi/6)),
               (x - 14*cos(a+pi/6), y - 14*sin(a+pi/6))], fill=color)


def body():
    im = Image.new('RGB', (1080, 1350), PAPER)
    d = ImageDraw.Draw(im)
    safe = (64, 0, 1016, 1350)
    d.rectangle((0, 0, 1080, 10), fill=GREEN)
    text(d, (64, 41), '一人短剧厂牌 / 资本动作观察', 24, MUTED, bounds=safe)
    text(d, (1016, 42), '2026.12.09', 24, MUTED, anchor='rt', bounds=safe)
    text(d, (64, 106), '摘牌程序，与一笔增资', 56, serif=True, bounds=safe)
    text(d, (64, 190), '时刻互动 · 公告与 2026 半年报 · 截至 12 月 9 日', 26, MUTED, bounds=safe)
    d.line((64, 253, 1016, 253), fill=LINE, width=2)

    text(d, (64, 290), '资本动作时间线', 30, GREEN, bold=True, bounds=safe)
    d.line((118, 360, 118, 690), fill=LINE, width=4)
    events = [
        (360, GREEN, '11.24', '对港子公司追加 130 万美元（70→200 万）'),
        (470, AMBER, '11.26', '董事会通过拟摘牌议案，待股东会与股转审批'),
        (580, AMBER, '12.07', '披露停牌公告（据澎湃号·DataEye，原文未取得）'),
        (690, RED, '12.08', '股票在新三板停牌'),
    ]
    for y, col, date, desc in events:
        d.ellipse((118-13, y-13, 118+13, y+13), fill=col)
        text(d, (180, y-36), date, 28, col, bold=True, bounds=safe)
        text(d, (180, y+2), desc, 26, INK, bounds=safe)

    text(d, (64, 780), '10.92 亿元营收的构成（2026 上半年）', 30, GREEN, bold=True, bounds=safe)
    bar_y, bar_h = 830, 72
    x1, x2 = 64, 1016
    split = round((x2 - x1) * 0.7527)
    d.rectangle((x1, bar_y, x1 + split, bar_y + bar_h), fill=GREEN)
    d.rectangle((x1 + split, bar_y, x2, bar_y + bar_h), fill=GOLD)
    text(d, ((x1 + x1 + split) // 2, bar_y + bar_h // 2), '数字营销 8.22 亿 · 75.3%', 28, PAPER, anchor='mm', bold=True)
    text(d, ((x1 + split + x2) // 2, bar_y + bar_h // 2), '微短剧', 24, INK, anchor='mm', bold=True)
    text(d, (64, 926), '毛利率 2.61%', 24, MUTED, bounds=safe)
    text(d, (1016, 926), '24.7% · 毛利率 8.65%', 24, MUTED, anchor='rt', bounds=safe)

    d.rounded_rectangle((64, 986, 1016, 1112), radius=14, fill=INK)
    text(d, (96, 1006), '归母净利 976.79 万元', 34, PAPER, bold=True, bounds=safe)
    text(d, (96, 1060), '净利率 0.89%（复算）', 30, GOLD, bounds=safe)
    text(d, (984, 1004), '营收同比 +243.04%', 26, SOFT, anchor='rt', bounds=safe)
    text(d, (984, 1052), '净利同比 +13.53%', 26, SOFT, anchor='rt', bounds=safe)

    text(d, (64, 1150), '144 部真人 + 839 部 AI 漫剧 = 983 部', 26, INK, bounds=safe)
    text(d, (64, 1194), '2.70 亿 ÷ 983 ≈ 每部 27.5 万元（收入÷作品数，不等于单部利润）', 24, MUTED, bounds=safe)

    text(d, (64, 1246), '来源：公司公告（2026-060、2026-055）、界面新闻（DataEye 研究院）', 22, MUTED, bounds=safe)
    text(d, (64, 1290), '占比、净利率、单部均值为本号复算；停牌据澎湃号·DataEye，公告原文未取得。', 22, MUTED, bounds=safe)
    im.save(ROOT / '182_图1_摘牌与营收_1080.png', optimize=True)
    return im


def cover():
    im = Image.new('RGB', (900, 383), INK)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 900, 6), fill=GREEN)

    d.line((120, 120, 120, 264), fill='#628A7C', width=4)
    for yy, col in ((120, GREEN), (192, AMBER), (264, RED)):
        d.ellipse((120-9, yy-9, 120+9, yy+9), fill=col)
    arrow(d, [(140, 192), (212, 192)], '#9FC2B2', 3)

    for i, yy in enumerate((120, 190, 260)):
        d.rounded_rectangle((700, yy, 858, yy+46), radius=8, outline='#628A7C', width=2)
        d.rectangle((712, yy+13, 721, yy+33), fill=(GREEN, AMBER, RED)[i])
        d.line((736, yy+16, 844, yy+16), fill='#628A7C', width=3)
        d.line((736, yy+30, 820, yy+30), fill='#3A4F4A', width=3)

    center = (259, 0, 641, 383)
    text(d, (450, 46), '一人短剧厂牌 · 资本动作观察', 20, SOFT, anchor='mt', bounds=center)
    text(d, (450, 100), '时刻互动', 62, PAPER, serif=True, anchor='mt', bounds=center)
    text(d, (450, 196), '拟摘牌 · 10.92亿营收', 26, PAPER, anchor='mt', bounds=center)
    text(d, (450, 240), '977万净利 · 净利率0.89%', 22, GOLD, anchor='mt', bounds=center)
    d.line((330, 296, 570, 296), fill='#628A7C', width=2)
    text(d, (450, 318), '2026.12.09 · 公告与半年报拆解', 18, PAPER, anchor='mt', bounds=center)
    im.save(ROOT / '封面_182_摘牌_900x383.png', optimize=True)
    return im


def main():
    im, im_cover = body(), cover()
    assert im.size == (1080, 1350) and im_cover.size == (900, 383)
    print('182 body and cover generated; all text bounds passed')


if __name__ == '__main__':
    main()
