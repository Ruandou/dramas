from pathlib import Path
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


def team_card(d, rect, tag, name, rows):
    x1, y1, x2, y2 = rect
    d.rounded_rectangle(rect, radius=12, outline=LINE, width=2)
    text(d, (x1 + 20, y1 + 18), tag, 20, MUTED, bounds=(x1 + 20, y1 + 10, x2 - 20, y1 + 46))
    text(d, (x1 + 20, y1 + 52), name, 26, INK, bold=True, bounds=(x1 + 20, y1 + 46, x2 - 20, y1 + 92))
    y = y1 + 108
    for value, size, color, gap in rows:
        text(d, (x1 + 20, y), value, size, color, bold=True,
             bounds=(x1 + 20, y - 4, x2 - 20, y + size + 12))
        y += size + gap
    text(d, (x1 + 20, y2 - 30), '来源：半月谈', 18, MUTED, bounds=(x1 + 20, y2 - 40, x2 - 20, y2 - 8))


def body():
    im = Image.new('RGB', (1080, 1350), PAPER)
    d = ImageDraw.Draw(im)
    safe = (64, 0, 1016, 1350)
    d.rectangle((0, 0, 1080, 10), fill=GREEN)
    text(d, (64, 41), '一人短剧厂牌 / 市场观察', 24, MUTED, bounds=safe)
    text(d, (1016, 42), '2026.12.09', 24, MUTED, anchor='rt', bounds=safe)
    text(d, (64, 104), '三支AI短剧团队，三种分工', 52, serif=True, bounds=safe)
    text(d, (64, 186), '同一代技术 · 半月谈报道口径 + 本号复算', 26, MUTED, bounds=safe)
    d.line((64, 249, 1016, 249), fill=LINE, width=2)

    text(d, (64, 286), '三条路线（报道口径）', 30, GREEN, bold=True, bounds=safe)
    cards = [
        (64, '路线一', '网文作者 · 杨光', [('16 人 · 平均 23 岁', 26, INK, 14),
                                         ('不到 2 天 / 50 集', 30, GREEN, 14),
                                         ('16部 · 多部千万热度', 24, INK, 14)]),
        (389, '路线二', '辅导员出身 · 王宇森', [('3 人 → 70 余人', 26, INK, 14),
                                               ('15季 · 1200+集', 28, GREEN, 16),
                                               ('首季报废近 1/3', 24, AMBER, 14)]),
        (714, '路线三', '工程师 · 何方', [('10 余人', 26, INK, 14),
                                          ('海外首部未回本', 30, AMBER, 14),
                                          ('转向情绪定位 50 万+赞', 24, INK, 14)]),
    ]
    for x1, tag, name, rows in cards:
        team_card(d, (x1, 334, x1 + 301, 666), tag, name, rows)

    text(d, (64, 712), '复算（本号，非报道口径）', 30, GREEN, bold=True, bounds=safe)
    d.rounded_rectangle((64, 758, 1016, 1074), radius=14, fill=INK)
    text(d, (96, 782), '两天 50 集 ÷ 16 人', 30, PAPER, bold=True, bounds=safe)
    text(d, (96, 824), '≈ 人均每天 1.6 集（产能，非上线量）', 26, GOLD, bounds=safe)
    text(d, (96, 886), '1200 多集 ÷ 15 季', 30, PAPER, bold=True, bounds=safe)
    text(d, (96, 928), '≈ 每季 80 集，与“两天 50 集”是两种节奏', 26, GOLD, bounds=safe)
    text(d, (96, 992), '报道中的代价：报废近 1/3、海外首部未回本', 24, SOFT, bounds=safe)
    text(d, (96, 1030), '未披露：单集成本 / 收入 / 分账 / 回本周期', 24, SOFT, bounds=safe)

    text(d, (64, 1116), '来源：京报网转载半月谈 2026-12-09；人物、规模与产量为报道口径。', 22, MUTED, bounds=safe)
    text(d, (64, 1158), '“百亿播放”“千万热度”“50 万+点赞”统计口径不一，不作行业均值。', 22, MUTED, bounds=safe)
    text(d, (64, 1200), '王宇森团队的公司名、作品名该报道未披露，不与其他公开材料直接等同。', 22, MUTED, bounds=safe)
    text(d, (64, 1242), '“不到两天”“近三分之一”为报道或受访者口径，复算仅用于核对，不构成收入预测。', 22, MUTED, bounds=safe)
    im.save(ROOT / '184_图1_三支团队的分工_1080.png', optimize=True)
    return im


def org_chart(d):
    top = (128, 116, 188, 154)
    d.rounded_rectangle(top, radius=8, outline=SOFT, width=3)
    d.line((158, 154, 158, 172), fill=SOFT, width=3)
    d.line((88, 172, 228, 172), fill=SOFT, width=3)
    for i, cx in enumerate((88, 158, 228)):
        d.line((cx, 172, cx, 190), fill=SOFT, width=3)
        d.rounded_rectangle((cx - 22, 190, cx + 22, 220), radius=6, outline=SOFT, width=3)
        d.rectangle((cx - 14, 224, cx + 14, 231), fill=(GREEN, AMBER, GOLD)[i])
    for k in range(2):
        yy = 250 + k * 18
        d.line((66, yy, 250, yy), fill='#3A4F4A', width=3)


def chips(d):
    for i, yy in enumerate((112, 186, 260)):
        d.rounded_rectangle((700, yy, 858, yy + 46), radius=8, outline='#628A7C', width=2)
        d.rectangle((712, yy + 13, 721, yy + 33), fill=(GREEN, AMBER, GOLD)[i])
        d.line((736, yy + 16, 844, yy + 16), fill='#628A7C', width=3)
        d.line((736, yy + 30, 820, yy + 30), fill='#3A4F4A', width=3)


def cover():
    im = Image.new('RGB', (900, 383), INK)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 900, 6), fill=GREEN)
    org_chart(d)
    chips(d)

    center = (259, 0, 641, 383)
    text(d, (450, 40), '一人短剧厂牌 · 市场观察', 20, SOFT, anchor='mt', bounds=center)
    text(d, (450, 84), '不到两天 50 集', 50, PAPER, serif=True, anchor='mt', bounds=center)
    text(d, (450, 158), '三支团队怎么分工', 32, PAPER, anchor='mt', bounds=center)
    text(d, (450, 210), '16 人 · 70 余人 · 10 余人', 20, GOLD, anchor='mt', bounds=center)
    d.line((330, 276, 570, 276), fill='#628A7C', width=2)
    text(d, (450, 298), '2026.12.09 · 产量、代价与门槛', 18, PAPER, anchor='mt', bounds=center)
    im.save(ROOT / '封面_184_三支团队_900x383.png', optimize=True)
    return im


def main():
    im, im_cover = body(), cover()
    assert im.size == (1080, 1350) and im_cover.size == (900, 383)
    print('184 body and cover generated; all text bounds passed')


if __name__ == '__main__':
    main()
