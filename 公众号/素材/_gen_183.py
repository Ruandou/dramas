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


def card(d, rect, title, rows, source, source_size=20):
    x1, y1, x2, y2 = rect
    d.rounded_rectangle(rect, radius=12, outline=LINE, width=2)
    text(d, (x1 + 24, y1 + 20), title, 28, INK, bold=True)
    y = y1 + 58
    for value, size, color in rows:
        text(d, (x1 + 24, y), value, size, color, bold=True)
        y += size + 14
    text(d, (x1 + 24, y2 - 28), source, source_size, MUTED)


def body():
    im = Image.new('RGB', (1080, 1350), PAPER)
    d = ImageDraw.Draw(im)
    safe = (64, 0, 1016, 1350)
    d.rectangle((0, 0, 1080, 10), fill=GREEN)
    text(d, (64, 41), '一人短剧厂牌 / 市场观察', 24, MUTED, bounds=safe)
    text(d, (1016, 42), '2026.12.09', 24, MUTED, anchor='rt', bounds=safe)
    text(d, (64, 106), '一日拍戏的账', 56, serif=True, bounds=safe)
    text(d, (64, 190), '北京“竖店”与横店 · 报道口径与复算', 26, MUTED, bounds=safe)
    d.line((64, 253, 1016, 253), fill=LINE, width=2)

    text(d, (64, 290), '一天流程（中国旅游报口径）', 30, GREEN, bold=True, bounds=safe)
    chips = [('09:00', '开拍'), ('选剧本', '围读分角'), ('1 小时', '表演课'),
             ('实景拍摄', '剧组盒饭'), ('19:00', '收工')]
    for i, (top, bottom) in enumerate(chips):
        x1 = 72 + i * 190
        d.rounded_rectangle((x1, 338, x1 + 176, 462), radius=10, outline=LINE, width=2)
        text(d, (x1 + 88, 366), top, 26, GREEN, anchor='mt', bold=True, bounds=safe)
        text(d, (x1 + 88, 412), bottom, 24, INK, anchor='mt', bounds=safe)
    text(d, (64, 486), '3 天内交付：成片 + 花絮 + 定妆照（进基地即拍花絮、开拍前拍定妆照）', 24, INK, bounds=safe)

    text(d, (64, 545), '两组价目（报道口径）', 30, GREEN, bold=True, bounds=safe)
    card(d, (64, 590, 520, 790), '北京醉影场', [('400 多元 / 人', 40, GREEN),
         ('4 人一组 · 一天全流程', 24, INK)], '来源：中国旅游报')
    card(d, (544, 590, 1016, 790), '横店影视城', [('218 元起（暑期）', 32, AMBER),
         ('388 元起（11 月现场）', 32, AMBER)],
         '1-2 小时快拍；来源：中国旅游报 / 极目新闻', source_size=18)

    text(d, (64, 810), '复算（本号，非披露口径）', 30, GREEN, bold=True, bounds=safe)
    d.rounded_rectangle((64, 856, 1016, 1160), radius=14, fill=INK)
    text(d, (96, 880), '100 多位体验者 × 400 多元', 30, PAPER, bold=True, bounds=safe)
    text(d, (96, 922), '≈ 数万元级收入（未扣成本）', 30, GOLD, bounds=safe)
    text(d, (96, 980), '十余部成片 × 4 人一组', 30, PAPER, bold=True, bounds=safe)
    text(d, (96, 1022), '≈ 44 至 76 人次', 30, GOLD, bounds=safe)
    text(d, (96, 1078), '与“100 多位体验者”对不上', 26, SOFT, bounds=safe)
    text(d, (96, 1116), '单人/双人/重复体验或未成片，原文未解释 → 待核', 22, SOFT, bounds=safe)

    text(d, (64, 1198), '来源：中国旅游报 2026-11-17（记者郝宁）；极目新闻 2026-11-26（记者张奇）', 22, MUTED, bounds=safe)
    text(d, (64, 1240), '218 元与 388 元来自不同报道、不同时点，服务差异未公开，不作排序。', 22, MUTED, bounds=safe)
    text(d, (64, 1282), '朝阳区 20 条为区域政策背景，非本项目补贴承诺。', 22, MUTED, bounds=safe)
    im.save(ROOT / '183_图1_一日体验的账_1080.png', optimize=True)
    return im


def clapper(d):
    x1, y1, x2, y2 = 96, 118, 232, 268
    d.rounded_rectangle((x1, y1 + 38, x2, y2), radius=8, outline=SOFT, width=3)
    d.rectangle((x1, y1, x2, y1 + 34), fill=SOFT)
    for k in range(4):
        x = x1 + 12 + k * 34
        d.polygon([(x, y1), (x + 14, y1), (x + 2, y1 + 34), (x - 12, y1 + 34)], fill=INK)
    for k in range(3):
        yy = y1 + 62 + k * 26
        d.line((x1 + 16, yy, x2 - 16, yy), fill=SOFT, width=3)


def cover():
    im = Image.new('RGB', (900, 383), INK)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 900, 6), fill=GREEN)
    clapper(d)
    for i, yy in enumerate((112, 186, 260)):
        d.rounded_rectangle((700, yy, 858, yy + 46), radius=8, outline='#628A7C', width=2)
        d.rectangle((712, yy + 13, 721, yy + 33), fill=(GREEN, AMBER, GOLD)[i])
        d.line((736, yy + 16, 844, yy + 16), fill='#628A7C', width=3)
        d.line((736, yy + 30, 820, yy + 30), fill='#3A4F4A', width=3)

    center = (259, 0, 641, 383)
    text(d, (450, 46), '一人短剧厂牌 · 市场观察', 20, SOFT, anchor='mt', bounds=center)
    text(d, (450, 100), '北京“竖店”', 58, PAPER, serif=True, anchor='mt', bounds=center)
    text(d, (450, 192), '400 多元拍一天，谁在买单', 26, PAPER, anchor='mt', bounds=center)
    text(d, (450, 238), '100 多位体验 · 数万元级收入（复算）', 20, GOLD, anchor='mt', bounds=center)
    d.line((330, 294, 570, 294), fill='#628A7C', width=2)
    text(d, (450, 316), '2026.12.09 · 价目、客群与三道坎', 18, PAPER, anchor='mt', bounds=center)
    im.save(ROOT / '封面_183_竖店_900x383.png', optimize=True)
    return im


def main():
    im, im_cover = body(), cover()
    assert im.size == (1080, 1350) and im_cover.size == (900, 383)
    print('183 body and cover generated; all text bounds passed')


if __name__ == '__main__':
    main()
