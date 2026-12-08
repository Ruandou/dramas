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


def arrow(d, points, color, width=5):
    d.line(points, fill=color, width=width, joint='curve')
    x, y = points[-1]
    a = atan2(y - points[-2][1], x - points[-2][0])
    d.polygon([(x, y), (x - 16*cos(a-pi/6), y - 16*sin(a-pi/6)),
               (x - 16*cos(a+pi/6), y - 16*sin(a+pi/6))], fill=color)


def node(d, x, y, num, color, r=34):
    d.ellipse((x-r, y-r, x+r, y+r), fill=color)
    text(d, (x, y), num, 36, PAPER, anchor='mm', bold=True)


def body():
    im = Image.new('RGB', (1080, 1350), PAPER)
    d = ImageDraw.Draw(im)
    safe = (0, 0, 1080, 1350)
    d.rectangle((0, 0, 1080, 10), fill=GREEN)
    text(d, (64, 41), '一人短剧厂牌 / 治理落地第一周', 24, MUTED, bounds=safe)
    text(d, (1016, 42), '2026.12.08', 24, MUTED, anchor='rt', bounds=safe)
    text(d, (64, 106), '压力沿这条链往下走', 56, serif=True, bounds=safe)
    text(d, (64, 190), '12月1日推进会后的公开报道 · 截至12月8日 · 机制示意', 26, MUTED, bounds=safe)
    d.line((64, 253, 1016, 253), fill=LINE, width=2)

    d.line((118, 330, 118, 836), fill=LINE, width=5)

    node(d, 118, 330, '1', GREEN)
    text(d, (180, 272), '决策端 · 12月1日推进会', 34, GREEN, bold=True, bounds=safe)
    for i, line in enumerate(('降低“霸总”“重生”等题材内容占比',
                              '落实“凡播必审”“全量人审”',
                              '严控同质化题材在榜数量')):
        text(d, (180, 336 + i * 50), line, 26, INK, bounds=safe)

    node(d, 118, 590, '2', AMBER)
    text(d, (180, 532), '平台端 · 审核与推荐', 34, AMBER, bold=True, bounds=safe)
    for i, line in enumerate(('审核周期拉长，有创作者看到“2027”',
                              '平台停收“批量剧”',
                              '配额传闻：每日约200部，未获确认')):
        text(d, (180, 596 + i * 50), line, 26, INK, bounds=safe)

    node(d, 118, 836, '3', RED)
    text(d, (180, 778), '承接端 · 编剧与承制', 34, RED, bold=True, bounds=safe)
    for i, line in enumerate(('编剧：改本，还是开新本',
                              '承制：项目暂缓、团队解散、降薪',
                              '返工、停滞成本落在自己账上')):
        text(d, (180, 842 + i * 50), line, 26, INK, bounds=safe)

    d.rounded_rectangle((64, 992, 1016, 1206), radius=14, fill=INK)
    d.rectangle((96, 1022, 108, 1056), fill=GOLD)
    text(d, (126, 1016), '另一侧：扶持流向哪里', 30, PAPER, bold=True, bounds=safe)
    text(d, (96, 1062), '精品创作传播计划 · 精品专栏、固定首页入口', 26, PAPER, bounds=safe)
    text(d, (96, 1102), '11省、6家平台至少60亿元 —— 限“优秀真人”，承诺口径', 26, PAPER, bounds=safe)
    text(d, (96, 1146), '流向已具备精品能力的团队；与批量团队之间，存在衔接缺口', 24, SOFT, bounds=safe)

    text(d, (64, 1246), '依据：蓝鲸新闻、界面新闻、第一财经、同花顺iNews（转引每日经济新闻）', 22, MUTED, bounds=safe)
    text(d, (64, 1290), '机制示意；配额与“2027”等说法未获平台确认，不代表实际执行。', 22, MUTED, bounds=safe)
    im.save(ROOT / '181_图1_治理传导链_1080.png', optimize=True)
    return im


def cover():
    im = Image.new('RGB', (900, 383), INK)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 900, 6), fill=GREEN)

    d.line((120, 120, 120, 264), fill='#628A7C', width=4)
    for yy, col in ((120, GREEN), (192, GREEN), (264, AMBER)):
        d.ellipse((120-9, yy-9, 120+9, yy+9), fill=col)
    arrow(d, [(140, 192), (212, 192)], '#9FC2B2', 3)

    for i, yy in enumerate((96, 168, 240)):
        d.rounded_rectangle((706, yy, 862, yy+48), radius=8, outline='#628A7C', width=2)
        d.rectangle((718, yy+14, 728, yy+34), fill=(GREEN, AMBER, RED)[i])
        d.line((742, yy+17, 848, yy+17), fill='#628A7C', width=3)
        d.line((742, yy+31, 826, yy+31), fill='#3A4F4A', width=3)

    center = (259, 0, 641, 383)
    text(d, (450, 46), '一人短剧厂牌 · 治理落地第一周', 20, SOFT, anchor='mt', bounds=center)
    text(d, (450, 104), '治理第一周', 62, PAPER, serif=True, anchor='mt', bounds=center)
    text(d, (450, 200), '编剧在改本', 30, PAPER, anchor='mt', bounds=center)
    text(d, (450, 242), '承制在等审核', 30, GOLD, anchor='mt', bounds=center)
    d.line((330, 296, 570, 296), fill='#628A7C', width=2)
    text(d, (450, 318), '2026.12.08 · 公开报道综述', 20, PAPER, anchor='mt', bounds=center)
    im.save(ROOT / '封面_181_治理第一周_900x383.png', optimize=True)
    return im


def main():
    im, im_cover = body(), cover()
    assert im.size == (1080, 1350) and im_cover.size == (900, 383)
    print('181 body and cover generated; all text bounds passed')


if __name__ == '__main__':
    main()
