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


def column(d, x, tag, tag_color, org, facts, gauge, look):
    x1, x2 = x, x + 300
    d.rounded_rectangle((x1, 326, x2, 800), radius=12, outline=LINE, width=2)
    tx = x1 + 18
    text(d, (tx, 342), tag, 22, tag_color, bold=True, bounds=(tx, 338, x2 - 18, 372))
    d.line((tx, 380, x2 - 18, 380), fill=LINE, width=2)
    yy = 394
    for line in org:
        text(d, (tx, yy), line, 19, INK, bold=True, bounds=(tx, yy - 2, x2 - 18, yy + 26))
        yy += 27
    yy = 446
    for line in facts:
        text(d, (tx, yy), line, 17, MUTED, bounds=(tx, yy - 2, x2 - 18, yy + 24))
        yy += 26
    text(d, (tx, 586), '口径', 16, GOLD, bold=True, bounds=(tx, 582, x2 - 18, 610))
    yy = 610
    for line in gauge:
        text(d, (tx, yy), line, 17, INK, bounds=(tx, yy - 2, x2 - 18, yy + 24))
        yy += 27
    text(d, (tx, 678), '进门先问', 16, tag_color, bold=True, bounds=(tx, 674, x2 - 18, 702))
    yy = 702
    for line in look:
        text(d, (tx, yy), line, 17, INK, bounds=(tx, yy - 2, x2 - 18, yy + 24))
        yy += 27


def body():
    im = Image.new('RGB', (1080, 1350), PAPER)
    d = ImageDraw.Draw(im)
    safe = (64, 0, 1016, 1350)
    d.rectangle((0, 0, 1080, 10), fill=GREEN)
    text(d, (64, 41), '一人短剧厂牌 / 园区观察', 24, MUTED, bounds=safe)
    text(d, (1016, 42), '2026.12.10', 24, MUTED, anchor='rt', bounds=safe)
    text(d, (64, 104), '全链路拆开看', 52, serif=True, bounds=safe)
    text(d, (64, 186), '三段接力，三套口径——把“一个园区”还原成三种机构', 26, MUTED, bounds=safe)
    d.line((64, 249, 1016, 249), fill=LINE, width=2)

    text(d, (64, 282), 'A · 三段接力', 28, GREEN, bold=True, bounds=safe)
    column(d, 64, '剧本端', GREEN,
           ['省网络短剧孵化中心', '依托省网络作家协会'],
           ['上千名编剧与', '网络文学创作者'],
           ['资源集聚口径，不是', '签约数，也不是产量'],
           ['版权归谁、怎么分成', '报道未提'])
    column(d, 390, '生产端', AMBER,
           ['麦芽 OPC 社区', '首批签约 50 多家企业'],
           ['近 10 万套人物、道具', '场景资产，价值百万', '平台演示：2 人 1 天 1 部', '满负荷：4—5 人，5—7 天／部', '周约 10 部 ≈ 月 50 部'],
           ['“满负荷”假设下的', '估算，非实际产量'],
           ['资产库对外规则，', '报道未提'])
    column(d, 716, '审核端', RED,
           ['园区审核服务点', '今年 4 月启用'],
           ['一二类成片 2—3 个', '工作日；平均压缩', '60% 以上；累计 69 部'],
           ['限成片审核，规划', '备案等环节另算'],
           ['你的类别在不在', '名单，进门先确认'])
    for gx in (367, 693):
        d.polygon([(gx - 3, 555), (gx + 5, 563), (gx - 3, 571)], fill=MUTED)

    text(d, (64, 828), 'B · 同一园区的慢线', 24, GREEN, bold=True, bounds=safe)
    d.rounded_rectangle((64, 862, 1016, 956), radius=12, outline=LINE, width=2)
    text(d, (84, 878), '峨影集团：《悬崖江城》《浣花笺》《雪堂手札》', 19, INK, bold=True,
         bounds=(84, 874, 996, 906))
    text(d, (84, 914), '三部历史题材作品的集数、成本、上线平台都未给，不与“月产 50 部”比效率', 17, MUTED,
         bounds=(84, 910, 996, 944))

    text(d, (64, 984), 'C · 两条提醒', 24, GREEN, bold=True, bounds=safe)
    d.rounded_rectangle((64, 1018, 1016, 1112), radius=12, outline=LINE, width=2)
    text(d, (84, 1034), '“日前”不是 12 月 7 日：揭牌与投用都早于这条报道', 18, INK, bold=True,
         bounds=(84, 1030, 996, 1064))
    text(d, (84, 1070), '50 部是产能估算（满负荷假设），69 部是审核累计——不同口径，不能相加', 18, INK,
         bounds=(84, 1066, 996, 1100))

    text(d, (64, 1132), '来源：四川观察（四川新闻联播）2026-12-07；同源改写按 1 家信源计。', 18, MUTED, bounds=safe)
    text(d, (64, 1162), '口径：50 部为“满负荷”提问下估算；2—3 个工作日与 60% 限一二类成片；69 部为累计审核。', 18, MUTED, bounds=safe)
    text(d, (64, 1192), '峨影三部作品信息出自同篇报道，未给集数、成本、平台。', 18, MUTED, bounds=safe)
    text(d, (64, 1222), '复算（本号）：周 10 部按 30 天 ≈ 月 43 部，“月 50 部”≈ 5 周口径；69 部 ≈ 月 9 部。', 18, MUTED, bounds=safe)
    text(d, (64, 1252), '本图为示意，园区平面与流程以官方为准。', 18, MUTED, bounds=safe)
    im.save(ROOT / '186_图1_全链路三段_1080.png', optimize=True)
    return im


def cover():
    im = Image.new('RGB', (900, 383), INK)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 900, 6), fill=GREEN)

    nodes = [('剧本端', '孵化中心', GOLD), ('生产端', 'OPC 资产库', GREEN), ('审核端', '审核服务点', SOFT)]
    for i, (label, sub, color) in enumerate(nodes):
        y = 96 + i * 64
        if i:
            d.line((52, y - 64 + 6, 52, y - 6), fill='#3E544E', width=2)
        d.ellipse((46, y - 6, 58, y + 6), fill=color)
        text(d, (74, y - 19), label, 16, PAPER, bold=True, bounds=(72, y - 22, 240, y + 2))
        text(d, (74, y + 2), sub, 13, '#8FA69E', bounds=(72, y - 1, 240, y + 22))

    chips = [('月产 50 部 *', '满负荷估算', 104), ('审核 2—3 工作日 *', '一二类成片', 168)]
    for line, sub, y in chips:
        d.rounded_rectangle((676, y, 880, y + 48), radius=8, outline='#628A7C', width=2)
        text(d, (688, y + 7), line, 16, GOLD, bold=True, bounds=(688, y + 2, 872, y + 32))
        text(d, (688, y + 29), sub, 13, SOFT, bounds=(688, y + 26, 872, y + 47))
    text(d, (676, 228), '* 报道口径', 12, '#8FA69E', bounds=(674, 224, 872, 246))

    center = (259, 0, 641, 383)
    text(d, (450, 44), '一人短剧厂牌 · 园区观察', 20, SOFT, anchor='mt', bounds=center)
    text(d, (450, 88), '全链路跑进一个园区', 40, PAPER, serif=True, anchor='mt', bounds=center)
    text(d, (450, 152), '剧本 · 生产 · 审核', 22, GOLD, anchor='mt', bounds=center)
    d.line((330, 224, 570, 224), fill='#628A7C', width=2)
    text(d, (450, 240), '2026.12.10', 18, PAPER, anchor='mt', bounds=center)
    im.save(ROOT / '封面_186_全链路_900x383.png', optimize=True)
    return im


def main():
    im, im_cover = body(), cover()
    assert im.size == (1080, 1350) and im_cover.size == (900, 383)
    print('186 body and cover generated; all text bounds passed')


if __name__ == '__main__':
    main()
