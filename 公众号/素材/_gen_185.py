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


def length_bar(d, y, label, sub, value, px, color, safe, inside=False):
    text(d, (64, y), label, 20, INK, bold=True, bounds=(64, y - 4, 300, y + 26))
    text(d, (64, y + 24), sub, 16, MUTED, bounds=(64, y + 20, 300, y + 46))
    x1 = 316 + px
    d.rounded_rectangle((316, y + 2, x1, y + 38), radius=6, fill=color)
    if inside:
        text(d, (x1 - 16, y + 20), value, 20, PAPER, anchor='rt', bold=True,
             bounds=(316, y, x1, y + 40))
    else:
        text(d, (x1 + 12, y + 6), value, 20, INK, bold=True, bounds=(x1 + 12, y, safe[2], y + 34))


def body():
    im = Image.new('RGB', (1080, 1350), PAPER)
    d = ImageDraw.Draw(im)
    safe = (64, 0, 1016, 1350)
    d.rectangle((0, 0, 1080, 10), fill=GREEN)
    text(d, (64, 41), '一人短剧厂牌 / 市场观察', 24, MUTED, bounds=safe)
    text(d, (1016, 42), '2026.12.10', 24, MUTED, anchor='rt', bounds=safe)
    text(d, (64, 104), '1000集有多长', 52, serif=True, bounds=safe)
    text(d, (64, 186), '按每集50秒折算 · 同一把尺子量门槛与超长', 26, MUTED, bounds=safe)
    d.line((64, 249, 1016, 249), fill=LINE, width=2)

    text(d, (64, 282), 'A · 等比长度（集）', 28, GREEN, bold=True, bounds=safe)
    scale = 0.70
    length_bar(d, 334, '抖音原生侧门槛 70 分钟', '≈ 84 集', '84', 84 * scale, MUTED, safe)
    length_bar(d, 392, '红果重点品类 100 分钟', '门槛 · ≈ 120 集', '120', 120 * scale, GREEN, safe)
    length_bar(d, 450, '一部电影 120 分钟', '≈ 144 集', '144', 144 * scale, SOFT, safe)
    length_bar(d, 514, '一部千集短剧', '1000 集 × 50 秒 ≈ 13.9 小时', '1000 集', 1000 * scale, AMBER, safe, inside=True)

    text(d, (64, 596), '门槛区 84–120 集；一部千集 ≈ 门槛上限的 8.3 倍', 24, GREEN, bold=True,
         bounds=(64, 590, 1016, 630))

    text(d, (64, 648), 'B · 三笔账', 28, GREEN, bold=True, bounds=safe)
    cards = [
        ('制作账', '多一集几乎不加钱', ['AI 沿用造型/场景/配音', '边际成本趋近于零']),
        ('续集账', '冷启动最贵', ['自带预约/推荐权重', '用户基础要先攒']),
        ('分账账', '时长是计价器', ['广告分账看播放时长', '门槛 70/100 分钟']),
    ]
    for i, (tag, head, rows) in enumerate(cards):
        x1 = 64 + i * 322
        rect = (x1, 688, x1 + 306, 872)
        d.rounded_rectangle(rect, radius=12, outline=LINE, width=2)
        text(d, (x1 + 18, 704), tag, 22, GREEN, bold=True, bounds=(x1 + 18, 700, x1 + 288, 734))
        text(d, (x1 + 18, 742), head, 24, INK, bold=True, bounds=(x1 + 18, 738, x1 + 288, 776))
        yy = 792
        for row in rows:
            text(d, (x1 + 18, yy), row, 18, MUTED, bounds=(x1 + 18, yy - 2, x1 + 288, yy + 24))
            yy += 32
        cx = x1 + 153
        d.line((cx, 872, cx, 890), fill=MUTED, width=3)
        d.polygon([(cx - 7, 890), (cx + 7, 890), (cx, 900)], fill=MUTED)

    d.rounded_rectangle((64, 900, 1016, 980), radius=12, fill=INK)
    text(d, (96, 914), '三笔账都指向更长', 30, PAPER, bold=True, bounds=(96, 908, 984, 950))
    text(d, (96, 950), '但账最后落在观众的耐心上', 22, GOLD, bounds=(96, 946, 984, 976))

    text(d, (64, 1006), 'C · 账的另一头', 24, GREEN, bold=True, bounds=safe)
    d.rounded_rectangle((64, 1044, 1016, 1140), radius=12, outline=LINE, width=2)
    text(d, (84, 1058), '七日留存 -17pp（原文“有媒体报道”，方向参考）', 20, RED, bold=True,
         bounds=(84, 1054, 996, 1090))
    text(d, (84, 1096), '深圳律师：最极端一天 16 小时，最终卸载 App', 20, INK,
         bounds=(84, 1092, 996, 1128))

    text(d, (64, 1170), '来源：潮新闻 2026-12-09（施航昱、王智勇访谈）；央视财经 2026-09-06；36氪 2026-11-04。', 18, MUTED,
         bounds=safe)
    text(d, (64, 1204), '复算（本号）：1000 集 × 50 秒 ≈ 13.9 小时；100 分钟 ≈ 120 集；70 分钟 ≈ 84 集。', 18, MUTED,
         bounds=safe)
    text(d, (64, 1238), '11 月红果漫剧激励：完结剧偏向 90-180 分钟，超 300 分钟系数归零（活动激励口径）。', 18, MUTED,
         bounds=safe)
    text(d, (64, 1272), '100/70 分钟为“重点品类/原生侧”报道口径，与上述激励非同一规则。', 18, MUTED,
         bounds=safe)
    im.save(ROOT / '185_图1_1000集有多长_1080.png', optimize=True)
    return im


def tick_grid(d):
    for j in range(20):
        for i in range(50):
            n = j * 50 + i
            color = GOLD if n < 120 else '#3E544E'
            x, y = 30 + i * 4, 100 + j * 4
            d.rectangle((x, y, x + 2, y + 2), fill=color)


def chips(d):
    labels = [
        ('制作账', '多一集几乎不加钱'),
        ('续集账', '冷启动最贵'),
        ('分账账', '时长是计价器'),
    ]
    for i, (tag, line) in enumerate(labels):
        yy = 96 + i * 64
        d.rounded_rectangle((664, yy, 872, yy + 46), radius=8, outline='#628A7C', width=2)
        text(d, (676, yy + 6), tag, 16, GOLD, bold=True, bounds=(676, yy + 2, 860, yy + 28))
        text(d, (676, yy + 26), line, 14, SOFT, bounds=(676, yy + 22, 860, yy + 46))


def cover():
    im = Image.new('RGB', (900, 383), INK)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 900, 6), fill=GREEN)
    tick_grid(d)
    text(d, (30, 196), '1000 个点 = 1000 集', 14, SOFT, bounds=(28, 192, 250, 218))
    text(d, (30, 220), '金色 = 门槛区 ≈ 120 集', 14, GOLD, bounds=(28, 216, 250, 242))
    chips(d)

    center = (259, 0, 641, 383)
    text(d, (450, 40), '一人短剧厂牌 · 市场观察', 20, SOFT, anchor='mt', bounds=center)
    text(d, (450, 82), '短剧越拍越长', 48, PAPER, serif=True, anchor='mt', bounds=center)
    text(d, (450, 152), '1000集背后的三笔账', 28, PAPER, anchor='mt', bounds=center)
    text(d, (450, 200), '制作 · 续集 · 分账', 18, GOLD, anchor='mt', bounds=center)
    d.line((330, 268, 570, 268), fill='#628A7C', width=2)
    text(d, (450, 288), '2026.12.10 · 三笔账', 18, PAPER, anchor='mt', bounds=center)
    im.save(ROOT / '封面_185_三笔账_900x383.png', optimize=True)
    return im


def main():
    im, im_cover = body(), cover()
    assert im.size == (1080, 1350) and im_cover.size == (900, 383)
    print('185 body and cover generated; all text bounds passed')


if __name__ == '__main__':
    main()
