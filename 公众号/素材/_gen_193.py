"""绘制第 193 篇的封面和正文图，另存含图的本地手机预览。"""
import base64
import html
import re
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from _md2html import convert

ROOT = Path(__file__).resolve().parent
ARTICLE = ROOT.parent / '文章/193_发布版.md'
COVER = ROOT / '封面_193_微信短剧授权_900x383.png'
FIGURE = ROOT / '193_图1_代上传和自营播出_1080.png'
PREVIEW = ROOT / '_tmp_preview_193.html'
SANS = '/System/Library/Fonts/Hiragino Sans GB.ttc'
SERIF = '/System/Library/Fonts/Supplemental/Songti.ttc'
INK, DEEP, GREEN = '#142F2B', '#093D36', '#116253'
CREAM, WHITE, GOLD = '#F7F3E8', '#FFFDF5', '#FFCA72'
MINT, RUST = '#97DDC3', '#963C26'


@lru_cache(None)
def font(size, style):
    if style == 'song':
        return ImageFont.truetype(SERIF, size, index=0)
    return ImageFont.truetype(SANS, size, index=2 if style == 'bold' else 0)


def label(draw, x, y, value, size, color, box, style='bold', anchor='lt'):
    face = font(size, style)
    l, t, r, b = draw.textbbox((x, y), value, font=face, anchor=anchor)
    assert box[0] <= l < r <= box[2] and box[1] <= t < b <= box[3], (value, (l, t, r, b), box)
    draw.text((x, y), value, font=face, fill=color, anchor=anchor)


def cover():
    # 大画幅左右两侧为手绘图标，所有文字都放在方形裁切的安全区。
    img = Image.new('RGB', (900, 383), DEEP)
    d = ImageDraw.Draw(img)
    for x in (-74, 965):
        for radius, color in ((360, '#0B453D'), (309, '#104E44'), (260, '#14584C')):
            d.ellipse((x-radius, 191-radius, x+radius, 191+radius), fill=color)
        for radius in (237, 248, 320):
            d.ellipse((x-radius, 191-radius, x+radius, 191+radius), outline='#28675B', width=1)
    # 纸页和放大镜
    page = Image.new('RGBA', (300, 342))
    a = ImageDraw.Draw(page)
    a.rounded_rectangle((61, 56, 227, 292), 12, fill='#092F2B')
    a.rounded_rectangle((49, 44, 215, 280), 11, fill='#B2DECB')
    a.polygon([(36, 30), (167, 30), (201, 64), (201, 264), (36, 264)], fill=CREAM)
    a.polygon([(167, 30), (167, 64), (201, 64)], fill='#A2C7B4')
    a.rectangle((56, 60, 111, 70), fill=GREEN)
    for y, end in [(93, 176), (112, 156), (131, 181), (150, 148), (205, 160), (224, 130)]:
        a.rounded_rectangle((56, y, end, y+5), 2, fill='#92B3A2')
    a.line((202, 208, 230, 260), fill=INK, width=26)
    a.ellipse((217, 247, 243, 273), fill=INK)
    a.line((202, 208, 230, 260), fill=GOLD, width=15)
    a.ellipse((223, 253, 237, 267), fill=GOLD)
    a.ellipse((109, 112, 230, 233), fill=INK)
    a.ellipse((114, 117, 225, 228), fill=WHITE, outline=GOLD, width=8)
    a.rectangle((132, 160, 206, 189), fill='#FFDE96')
    label(a, 169, 155, '自营', 34, INK, (123, 136, 218, 210), anchor='mt')
    page = page.rotate(10, resample=Image.Resampling.BICUBIC)
    img.paste(page, (-7, 26), page)

    # 以电影播放页为轮廓，画面只用山和落日。
    phone = Image.new('RGBA', (252, 340))
    a = ImageDraw.Draw(phone)
    a.rounded_rectangle((54, 32, 218, 319), 30, fill='#0B3029')
    a.rounded_rectangle((43, 23, 207, 310), 30, fill=INK, outline=MINT, width=5)
    a.rounded_rectangle((55, 36, 195, 297), 20, fill='#285F52')
    a.rectangle((55, 65, 195, 250), fill=GOLD)
    a.ellipse((136, 78, 176, 118), fill=WHITE)
    a.polygon([(55, 184), (96, 122), (140, 172), (172, 144), (195, 173), (195, 250), (55, 250)], fill='#C96E46')
    a.polygon([(55, 153), (102, 202), (153, 167), (195, 194), (195, 250), (55, 250)], fill=GREEN)
    a.polygon([(55, 209), (119, 228), (195, 192), (195, 250), (55, 250)], fill='#113C35')
    a.ellipse((92, 127, 158, 193), fill=WHITE)
    a.polygon([(117, 144), (117, 176), (141, 160)], fill=DEEP)
    a.rounded_rectangle((100, 45, 150, 51), 3, fill=INK)
    a.line((71, 271, 176, 271), fill=MINT, width=4)
    a.line((71, 271, 112, 271), fill=GOLD, width=4)
    a.ellipse((107, 266, 117, 276), fill=GOLD)
    phone = phone.rotate(-11, resample=Image.Resampling.BICUBIC)
    img.paste(phone, (648, 23), phone)
    safe = (272, 20, 628, 363)
    label(d, 450, 76, '微信短剧', 72, WHITE, safe, 'song', 'mt')
    label(d, 461, 169, '谁能播？', 82, GOLD, safe, 'bold', 'mt')
    label(d, 450, 289, '换家公司，原授权还管用吗', 24, '#D5ECE0', safe, 'bold', 'mt')
    return img


def arrow(d, x1, y, x2, color):
    d.line((x1, y, x2-7, y), fill=color, width=5)
    d.polygon([(x2-17, y-11), (x2, y), (x2-17, y+11)], fill=color)


def body():
    img = Image.new('RGB', (1080, 1350), CREAM)
    d = ImageDraw.Draw(img)
    safe = (54, 0, 1026, 1330)
    d.rectangle((0, 0, 1079, 11), fill=GREEN)
    label(d, 65, 58, '微信小程序  /  短剧发行', 35, GREEN, safe)
    label(d, 1015, 58, '虚构示例', 35, GREEN, safe, 'regular', 'rt')
    label(d, 59, 131, '同一部剧，谁在播？', 83, INK, safe, 'song')
    label(d, 65, 260, '甲是版权方，乙做发行，丙负责上传。', 43, INK, safe, 'regular')

    paper = (60, 358, 1020, 537)
    d.rounded_rectangle(paper, 18, fill=WHITE, outline='#D5D7C9', width=2)
    d.rounded_rectangle((60, 358, 70, 537), 4, fill='#D79A3F')
    label(d, 102, 392, '甲给乙的授权范围', 35, '#78511D', paper)
    d.rectangle((98, 448, 247, 505), fill='#FFDF94')
    label(d, 104, 452, '乙自营的微信小程序  ·  全 60 集点播', 48, INK, paper)
    d.line([(540, 538), (540, 579), (287, 579), (287, 620)], width=5, fill=GREEN)
    d.line([(540, 579), (793, 579), (793, 620)], width=5, fill=GREEN)
    for x in [287, 793]:
        d.polygon([(x-13, 606), (x, 624), (x+13, 606)], fill=GREEN)

    for x, fg, bg, operator, title, line1, line2 in [
        (60, GREEN, '#DFEDE3', '乙', '丙代乙上传', '看乙的委托范围', '原合同允许代办吗？'),
        (566, RUST, '#F6E0D2', '丙', '丙在自家播', '仅凭上面这句话', '还证明不了丙能播。'),
    ]:
        rect = (x, 637, x+454, 963)
        d.rounded_rectangle(rect, 22, fill=bg)
        mid = x+227
        label(d, mid, 683, title, 54, fg, rect, 'bold', 'mt')
        label(d, mid, 769, f'运营方为{operator}公司', 39, INK, rect, 'bold', 'mt')
        d.line((x+36, 831, x+418, 831), fill='#A9B9AA' if fg==GREEN else '#CFAD99', width=2)
        label(d, mid, 858, line1, 37, INK, rect, 'regular', 'mt')
        label(d, mid, 907, line2, 37, INK, rect, 'regular', 'mt')

    panel = (60, 1003, 1020, 1298)
    d.rounded_rectangle(panel, 22, fill=DEEP)
    label(d, 99, 1041, '丙自己播，可以查哪份约定？', 45, GOLD, panel)
    for y, names, description in [(1156, '甲丙', '甲直接许可丙播出'), (1241, '甲乙丙', '甲同意乙转授，乙再授权给丙')]:
        for i, name in enumerate(names):
            x = 130 + i * (208 if len(names) == 2 else 104)
            if i:
                arrow(d, x-(168 if len(names) == 2 else 68), y, x-36, MINT)
            d.ellipse((x-31, y-31, x+31, y+31), fill=MINT if name != '丙' else GOLD)
            label(d, x, y-16, name, 35, DEEP, (x-29, y-29, x+29, y+29), anchor='mt')
        label(d, 415, y-20, description, 40, WHITE, panel, 'regular')
    return img


def save_checked(img, path, size):
    assert img.size == size
    img.save(path, optimize=True)
    with Image.open(path) as written:
        assert written.size == size and written.mode == 'RGB'
        written.verify()
    print(path.name, size, path.stat().st_size)


def data_url(path):
    return 'data:image/png;base64,' + base64.b64encode(path.read_bytes()).decode('ascii')


def preview():
    md = ARTICLE.read_text(encoding='utf-8')
    title = html.escape(md.splitlines()[0].removeprefix('# '))
    fragment = convert(md)
    body, refs = fragment.split('<h2>来源与边界</h2>')
    body, n = re.subn(r'<p>【图 1：([^】]+)】</p>',
                      lambda m: f'<figure><img src="{data_url(FIGURE)}" alt="{m[1]}"></figure>', body)
    assert n == 1 and '【图' not in body and body.count('<img ') == 1
    page = f"""<!doctype html>
<html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#f3f5f3;color:#202422;font:17px/1.85 -apple-system,"PingFang SC",sans-serif}}
main{{max-width:680px;margin:auto;background:white;padding-bottom:32px}}
header img,figure img{{width:100%;height:auto;display:block}}
article,footer{{padding:0 20px}}h1{{font-size:24px;line-height:1.45;margin:23px 0 8px;text-wrap:pretty}}
small{{font-size:14px;color:#637b71}}p{{margin:1.05em 0}}strong{{color:#115e4a}}
h2{{font-size:20px;line-height:1.5;margin:30px 0 14px;color:#133e34;text-wrap:pretty}}
blockquote{{margin:20px 0;padding:14px 16px;border-left:3px solid #367f67;background:#f3f7f4}}
figure{{margin:24px -7px}}footer{{font-size:14px;color:#62736c;overflow-wrap:anywhere}}
footer h2{{border-top:1px solid #e4e9e5;padding-top:18px;font-size:17px}}
ul{{padding-left:1.2em}}li{{margin:8px 0}}a{{color:#315e71;text-underline-offset:3px}}
</style>
<main><header><img src="{data_url(COVER)}" alt="微信短剧，谁能播？"></header>
<article><h1>{title}</h1><small>一人短剧厂牌　·　本地预览</small>
{body}</article><footer><h2>来源与边界</h2>{refs}</footer></main></html>"""
    PREVIEW.write_text(page, encoding='utf-8')
    assert PREVIEW.read_text(encoding='utf-8') == page
    print(PREVIEW.name, PREVIEW.stat().st_size)


if __name__ == '__main__':
    save_checked(cover(), COVER, (900, 383))
    save_checked(body(), FIGURE, (1080, 1350))
    preview()
