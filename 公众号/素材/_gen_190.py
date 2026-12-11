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


def body():
    image = Image.new('RGB', (1080, 1350), PAPER)
    draw = ImageDraw.Draw(image)
    safe = (72, 0, 1008, 1350)
    draw.rectangle((0, 0, 1079, 11), fill=GREEN)

    draw_text(draw, (72, 52), '长视频分账 · 2026-12-10', 29, GREEN, bold=True, bounds=safe)
    draw_text(draw, (72, 96), '剧好看上首页', 74, serif=True, bounds=safe)
    draw_text(draw, (72, 202), '中剧、短剧集、网络故事片，多一条会员外的分账路', 29, MUTED, bounds=safe)

    # 两步：大屏 → 四平台首页
    card1 = (72, 276, 1008, 506)
    draw.rounded_rectangle(card1, radius=24, fill=CARD, outline=LINE, width=2)
    draw_text(draw, (100, 296), '两步：先从大屏，再进四平台首页', 26, MUTED, bounds=card1)

    left = (100, 338, 490, 480)
    right = (590, 338, 980, 480)
    draw.rounded_rectangle(left, radius=18, fill=PALE_GREEN)
    draw.rounded_rectangle(right, radius=18, fill=PALE_ORANGE)
    draw_text(draw, (120, 354), '6月26日', 28, GREEN, bold=True, bounds=left)
    draw_text(draw, (120, 394), '大屏专区', 40, bold=True, bounds=left)
    draw_text(draw, (120, 448), '31省有线 / 7大OTT / 6省IPTV', 23, MUTED, bounds=left)
    draw_text(draw, (620, 354), '12月10日', 28, ORANGE, bold=True, bounds=right)
    draw_text(draw, (620, 394), '爱优腾芒首页', 37, bold=True, bounds=right)
    draw_text(draw, (620, 448), '入口在「电视剧」之后', 23, MUTED, bounds=right)

    draw.line((510, 410, 565, 410), fill=MUTED, width=4)
    draw.polygon([(565, 396), (585, 410), (565, 424)], fill=MUTED)
    draw_text(draw, (537, 376), '升级', 22, MUTED, anchor='mm', bounds=safe)

    # 分账方式
    card2 = (72, 540, 1008, 866)
    draw.rounded_rectangle(card2, radius=24, fill=CARD, outline=LINE, width=2)
    draw_text(draw, (100, 558), '怎么分账', 42, bold=True, bounds=card2)
    draw_text(draw, (100, 610), '会员体系之外：单点付费 + 广告分账', 25, MUTED, bounds=card2)

    screen_a = (100, 650, 500, 786)
    screen_b = (540, 650, 940, 786)
    draw.rounded_rectangle(screen_a, radius=18, fill=PALE_GREEN)
    draw.rounded_rectangle(screen_b, radius=18, fill=PALE_ORANGE)
    draw_text(draw, (120, 664), '大屏', 26, MUTED, bounds=screen_a)
    draw_text(draw, (120, 700), '单片付费分账', 36, GREEN, bold=True, bounds=screen_a)
    draw_text(draw, (120, 750), '以单片付费为主', 23, MUTED, bounds=screen_a)
    draw_text(draw, (560, 664), '小屏', 26, MUTED, bounds=screen_b)
    draw_text(draw, (560, 700), '单点付费 + 广告分账', 30, ORANGE, bold=True, bounds=screen_b)
    draw_text(draw, (560, 750), '按集或按部解锁', 23, MUTED, bounds=screen_b)

    strip = (100, 806, 940, 844)
    draw.rounded_rectangle(strip, radius=19, fill=GREEN)
    draw_text(draw, (520, 825), '四平台统一规则 · 分账/播出数据受总局监管', 23, CARD,
              anchor='mm', bold=True, bounds=strip)

    # 重点品类
    card3 = (72, 898, 1008, 1156)
    draw.rounded_rectangle(card3, radius=24, fill=CARD, outline=LINE, width=2)
    draw_text(draw, (100, 916), '重点品类', 40, bold=True, bounds=card3)
    draw_text(draw, (100, 966), '“网剧新三样”', 25, MUTED, bounds=card3)

    chips = (
        ('中剧', '单集 15—30 分钟', 100, 1010, 410),
        ('短剧集', '', 430, 1010, 590),
        ('网络故事片', '', 610, 1010, 810),
    )
    for title, sub, left_x, top, right_x in chips:
        box = (left_x, top, right_x, top + 62)
        draw.rounded_rectangle(box, radius=31, fill=PALE_GREEN)
        text = f'{title}  {sub}'.strip()
        draw_text(draw, ((left_x + right_x) // 2, top + 31), text, 24, GREEN,
                  anchor='mm', bold=True, bounds=box)

    draw_text(draw, (100, 1088), '兼容长剧、电影、纪录片、动画、AI作品', 23, MUTED, bounds=card3)
    draw_text(draw, (100, 1118), '不是 1—3 分钟微短剧', 28, ORANGE, bold=True, bounds=card3)

    draw.line((72, 1170, 1008, 1170), fill=LINE, width=2)
    draw_text(draw, (72, 1182), '先问条件，不先报项目；等细则，不赌比例。', 27, GREEN, bold=True, bounds=safe)
    draw_text(draw, (72, 1224), '分账细则未公布；46 部为 6 月首批片单。', 23, MUTED, bounds=safe)
    draw_text(draw, (72, 1262), '来源：流媒体网、澎湃新闻、总局官网。', 20, MUTED, bounds=safe)
    return image


def cover():
    image = Image.new('RGB', (900, 383), INK)
    draw = ImageDraw.Draw(image)
    center = (270, 0, 630, 383)
    draw.rectangle((0, 0, 899, 7), fill=GOLD)

    draw_text(draw, (450, 52), '剧好看上首页', 56, GOLD, anchor='mt', bold=True, bounds=center)
    draw_text(draw, (450, 150), '中剧多了一条分账路', 34, PAPER, anchor='mt', bounds=center)
    draw.line((342, 218, 558, 218), fill='#4C7468', width=2)
    draw_text(draw, (450, 238), '大屏单片 · 小屏单点+广告', 23, '#BFDACB', anchor='mt', bounds=center)
    draw_text(draw, (450, 292), '12·10 爱优腾芒', 22, PAPER, anchor='mt', bounds=center)
    return image


def main():
    body_image = body()
    cover_image = cover()
    assert body_image.size == (1080, 1350)
    assert cover_image.size == (900, 383)
    body_image.save(ROOT / '190_图1_剧好看分账_1080.png', optimize=True)
    cover_image.save(ROOT / '封面_190_剧好看_900x383.png', optimize=True)
    print('190 body and cover generated; all text bounds passed')


if __name__ == '__main__':
    main()
