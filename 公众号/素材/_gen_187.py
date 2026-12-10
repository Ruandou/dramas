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


def price_rows(d, safe):
    rows = [
        ('近似脸照片', '约 200 元/张', AMBER, '只交一张可编辑 PSD；不保证像，不承诺过审'),
        ('视频代做', '500—600 元/分钟', AMBER, '只交视频；不给底图、人物资产；修改不超过两次'),
        ('素人授权', '5—6 千元/部（含税）', GREEN, '含服务费最高 8—9 千元；范围、时长、权限单独谈'),
        ('小演员授权', '最高 5 万元/部', GREEN, '仅限该剧，不含商务代言；永久、全球'),
        ('明星本人授权', '几十万元', RED, '经纪人说法；未签合同、未见授权文本'),
    ]
    for i, (tier, price, color, note) in enumerate(rows):
        y = 322 + i * 88
        d.line((64, y, 1016, y), fill=LINE, width=2)
        text(d, (64, y + 10), tier, 20, INK, bold=True, bounds=(64, y + 6, 290, y + 38))
        text(d, (300, y + 8), price, 21, color, bold=True, bounds=(300, y + 4, 700, y + 38))
        text(d, (64, y + 46), note, 16, MUTED, bounds=(64, y + 42, 1016, y + 74))
    d.line((64, 322 + 5 * 88, 1016, 322 + 5 * 88), fill=LINE, width=2)


def body():
    im = Image.new('RGB', (1080, 1350), PAPER)
    d = ImageDraw.Draw(im)
    safe = (64, 0, 1016, 1350)
    d.rectangle((0, 0, 1080, 10), fill=GREEN)
    text(d, (64, 41), '一人短剧厂牌 / 行业观察', 24, MUTED, bounds=safe)
    text(d, (1016, 42), '2026.12.10', 24, MUTED, anchor='rt', bounds=safe)
    text(d, (64, 104), '一张明星脸的价目表', 52, serif=True, bounds=safe)
    text(d, (64, 186), '从 200 元到几十万，钱买到的不是脸，是许可', 26, MUTED, bounds=safe)
    d.line((64, 249, 1016, 249), fill=LINE, width=2)

    text(d, (64, 274), 'A · 五层报价', 28, GREEN, bold=True, bounds=safe)
    price_rows(d, safe)

    text(d, (64, 792), 'B · 律师的边界', 26, GREEN, bold=True, bounds=safe)
    d.rounded_rectangle((64, 830, 1016, 948), radius=12, outline=LINE, width=2)
    text(d, (84, 846), '看成品，不看底图：公众能否稳定认出，才是侵权判定的核心', 19, INK, bold=True,
         bounds=(84, 842, 996, 876))
    text(d, (84, 884), '素人授权 ≠ 免责金牌；模型还可能混入明星特征（北京威诺律所 杨兆全）', 17, MUTED,
         bounds=(84, 880, 996, 912))
    text(d, (84, 910), '四项义务：禁指向性提示词 · 人工比对 · 剔除近似画面 · 留存生成修改记录', 17, MUTED,
         bounds=(84, 906, 996, 938))

    text(d, (64, 980), 'C · 平台处置', 26, GREEN, bold=True, bounds=safe)
    d.rounded_rectangle((64, 1018, 1016, 1120), radius=12, outline=LINE, width=2)
    text(d, (84, 1034), '红果 2026.4—10：拦截/下架/修复 43992 部（含“疑似”，99% 前置拦截）', 18, INK,
         bounds=(84, 1030, 996, 1062))
    text(d, (84, 1074), '预检工具：检测物料近 80 万例，提前拦截 9 万余例；受理投诉 1500 余起', 17, MUTED,
         bounds=(84, 1070, 996, 1104))

    text(d, (64, 1142), '来源：中新经纬 2026-12-09（以制片方身份电话询价，受访者匿名）；同文转载按 1 家信源计。', 17, MUTED, bounds=safe)
    text(d, (64, 1172), '红果公告：红果短剧官方账号 2026-11-17 发布，北京日报转载（原文已读）。', 17, MUTED, bounds=safe)
    text(d, (64, 1202), '口径：43992 部为“拦截、下架、修复”三种处置合计、含“疑似”，不是确认侵权剧数。', 17, MUTED, bounds=safe)
    text(d, (64, 1232), '报价为市场叫价，不代表全行业成交价；本图仅示意。', 17, MUTED, bounds=safe)
    im.save(ROOT / '187_图1_明星脸价目表_1080.png', optimize=True)
    return im


def cover():
    im = Image.new('RGB', (900, 383), INK)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 900, 6), fill=GREEN)

    tags = ['200 元/张', '500—600 元/分', '素人 5—6 千/部', '小演员 ≤5 万/部', '本人授权 几十万']
    for i, tag in enumerate(tags):
        y = 84 + i * 44
        d.rounded_rectangle((36, y, 228, y + 32), radius=7, outline='#628A7C', width=2)
        text(d, (48, y + 16), tag, 14, GOLD if i == 0 else SOFT, anchor='lm', bold=True, bounds=(48, y + 2, 220, y + 30))

    center = (259, 0, 641, 383)
    text(d, (450, 44), '一人短剧厂牌 · 行业观察', 20, SOFT, anchor='mt', bounds=center)
    text(d, (450, 88), '一张脸的价目表', 40, PAPER, serif=True, anchor='mt', bounds=center)
    text(d, (450, 152), '买到的不是脸，是许可', 22, GOLD, anchor='mt', bounds=center)
    d.line((330, 224, 570, 224), fill='#628A7C', width=2)
    text(d, (450, 240), '2026.12.10', 18, PAPER, anchor='mt', bounds=center)

    d.rounded_rectangle((660, 120, 880, 208), radius=8, outline='#628A7C', width=2)
    text(d, (676, 132), '素人授权 ≠ 免责', 20, GOLD, bold=True, bounds=(676, 128, 868, 162))
    text(d, (676, 164), '看成品可识别性', 13, SOFT, bounds=(676, 161, 868, 184))
    text(d, (676, 182), '律师口径', 13, SOFT, bounds=(676, 179, 868, 202))
    text(d, (660, 224), '* 报价为媒体报道口径', 12, '#8FA69E', bounds=(658, 220, 884, 244))
    im.save(ROOT / '封面_187_价目表_900x383.png', optimize=True)
    return im


def main():
    im, im_cover = body(), cover()
    assert im.size == (1080, 1350) and im_cover.size == (900, 383)
    print('187 body and cover generated; all text bounds passed')


if __name__ == '__main__':
    main()
