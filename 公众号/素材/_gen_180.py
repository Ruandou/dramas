from pathlib import Path
from math import atan2, cos, sin, pi
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
PAPER, INK = '#F5F1E8', '#1B302F'
GREEN, AMBER, RED = '#257568', '#A16A21', '#AB4D3C'
MUTED, LINE = '#607370', '#D4DCD4'
FONT = '/System/Library/Fonts/Hiragino Sans GB.ttc'
SERIF = '/System/Library/Fonts/Supplemental/Songti.ttc'


def text(d, xy, value, size, color=INK, *, anchor='lt', bold=False, serif=False, bounds=None):
    f = ImageFont.truetype(SERIF if serif else FONT, size, index=0 if serif or not bold else 2)
    box = d.textbbox(xy, value, font=f, anchor=anchor)
    if bounds:
        l, t, r, b = bounds
        assert l <= box[0] <= box[2] <= r and t <= box[1] <= box[3] <= b, (value, box, bounds)
    d.text(xy, value, fill=color, font=f, anchor=anchor)


def arrow(d, points, color, width=5):
    d.line(points, fill=color, width=width, joint='curve')
    x, y = points[-1]
    a = atan2(y - points[-2][1], x - points[-2][0])
    d.polygon([(x, y), (x - 16*cos(a-pi/6), y - 16*sin(a-pi/6)),
               (x - 16*cos(a+pi/6), y - 16*sin(a+pi/6))], fill=color)


def reel(d, x, y, letter, color, r=50):
    d.ellipse((x-r, y-r, x+r, y+r), fill=color)
    for dx, dy in ((-r*.68, 0), (r*.68, 0), (0, -r*.68), (0, r*.68)):
        d.ellipse((x+dx-4, y+dy-4, x+dx+4, y+dy+4), fill=PAPER)
    text(d, (x, y), letter, int(r*.86), PAPER, anchor='mm', bold=True)


def phone(d, x, y, w=204, h=290):
    d.rounded_rectangle((x, y, x+w, y+h), radius=24, fill=INK)
    d.rounded_rectangle((x+10, y+12, x+w-10, y+h-12), radius=17, fill='#E3EDE4')
    d.rounded_rectangle((x+w*.33, y+18, x+w*.67, y+25), radius=3, fill=INK)
    for j, color in enumerate((GREEN, '#498F82', GREEN)):
        yy = y+48+j*68
        d.rounded_rectangle((x+25, yy, x+69, yy+48), radius=5, fill=color)
        d.polygon(((x+40, yy+14), (x+40, yy+34), (x+56, yy+24)), fill=PAPER)
        d.line((x+84, yy+12, x+w-26, yy+12), fill=INK, width=4)
        d.line((x+84, yy+26, x+w-46, yy+26), fill=MUTED, width=3)
        d.line((x+84, yy+39, x+w-36, yy+39), fill=LINE, width=3)


def main():
    im = Image.new('RGB', (1080, 1350), PAPER)
    d = ImageDraw.Draw(im)
    safe = (0, 0, 1080, 1350)
    d.rectangle((0, 0, 1080, 10), fill=GREEN)
    text(d, (64, 41), '一人短剧厂牌 / 推荐机制', 24, MUTED, bounds=safe)
    text(d, (1016, 42), '2026.12.08', 24, MUTED, anchor='rt', bounds=safe)
    text(d, (64, 106), '分档之后，走向哪里？', 58, serif=True, bounds=safe)
    text(d, (64, 190), '按媒体附载管理提示整理 · 路径示意，不代表流量分配', 26, MUTED, bounds=safe)
    d.line((64, 253, 1016, 253), fill=LINE, width=2)

    reel(d, 118, 354, 'A', GREEN)
    reel(d, 118, 484, 'B', GREEN)
    d.line((174, 354, 218, 354, 218, 484, 174, 484), fill=GREEN, width=4)
    arrow(d, [(218, 419), (300, 419)], GREEN)
    d.line((344, 350, 344, 478), fill=GREEN, width=8)
    d.line((324, 350, 364, 350), fill=GREEN, width=6)
    d.line((324, 478, 364, 478), fill=GREEN, width=6)
    text(d, (406, 326), '进入推荐内容池', 40, GREEN, bold=True, bounds=safe)
    text(d, (406, 390), '复核 · 调整 · 页面编排', 26, MUTED, bounds=safe)
    arrow(d, [(393, 455), (742, 455)], GREEN)
    text(d, (406, 496), '入池不等于承诺曝光', 28, GREEN, bounds=safe)
    phone(d, 782, 293)
    text(d, (884, 608), '首页 / 首推 / 榜单等', 24, MUTED, anchor='mt', bounds=safe)

    d.line((64, 676, 1016, 676), fill=LINE, width=2)
    reel(d, 118, 776, 'C', AMBER)
    for x in range(186, 525, 29):
        d.line((x, 776, x+15, 776), fill=AMBER, width=4)
    for x, y, r in ((592, 758, 10), (648, 800, 7), (703, 744, 9), (735, 815, 6), (786, 769, 6)):
        d.ellipse((x-r, y-r, x+r, y+r), outline=AMBER, width=3)
    text(d, (221, 714), '原则上自然传播', 36, AMBER, bold=True, bounds=safe)
    text(d, (221, 813), '不入推荐池；不在重要版面和推荐位呈现', 27, MUTED, bounds=safe)

    d.line((64, 898, 1016, 898), fill=LINE, width=2)
    reel(d, 118, 990, 'D', RED)
    d.line((185, 990, 304, 990), fill=RED, width=5)
    d.line((303, 962, 303, 1018), fill=RED, width=7)
    text(d, (353, 949), '不得上线传播', 37, RED, bold=True, bounds=safe)
    text(d, (353, 1010), '不是“流量少一点”的另一档', 27, MUTED, bounds=safe)

    d.rounded_rectangle((64, 1104, 1016, 1218), radius=12, fill=INK)
    text(d, (93, 1130), '成片之外，标题、图片、视频、音效也要审核', 31, PAPER, bounds=safe)
    text(d, (93, 1179), '入池作品推广素材同样在审核范围内', 24, '#B4CBC2', bounds=safe)
    text(d, (64, 1255), '依据：中广互联12月8日刊载图片（落款11月4日），来源广电业内。', 22, MUTED, bounds=safe)
    text(d, (64, 1300), '尚未取得官方公开发布原件；具体分档与执行向合作平台核实。', 22, MUTED, bounds=safe)
    im.save(ROOT / '180_图1_推荐路径_1080.png', optimize=True)

    cover = Image.new('RGB', (900, 383), INK)
    c = ImageDraw.Draw(cover)
    c.rectangle((0, 0, 900, 6), fill=GREEN)
    reel(c, 98, 133, 'A', GREEN, 37)
    reel(c, 98, 245, 'B', GREEN, 37)
    c.line((145, 133, 180, 133, 180, 245, 145, 245), fill='#628A7C', width=3)
    arrow(c, [(180, 189), (221, 189)], '#9FC2B2', 3)
    phone(c, 714, 57, 136, 270)
    center = (259, 0, 641, 383)
    text(c, (450, 43), '一人短剧厂牌 · 媒体附图解读', 20, '#B4CBC2', anchor='mt', bounds=center)
    text(c, (450, 106), '短剧分档', 62, PAPER, serif=True, anchor='mt', bounds=center)
    text(c, (450, 206), '上线 ≠ 入池', 49, '#D6B06A', anchor='mt', bounds=center)
    c.line((330, 290, 570, 290), fill='#628A7C', width=2)
    text(c, (450, 321), '推荐资格，不是曝光承诺', 26, PAPER, anchor='mt', bounds=center)
    cover.save(ROOT / '封面_180_推荐池_900x383.png', optimize=True)
    assert im.size == (1080, 1350) and cover.size == (900, 383)
    print('180 body and cover generated; all text bounds passed')


if __name__ == '__main__':
    main()
