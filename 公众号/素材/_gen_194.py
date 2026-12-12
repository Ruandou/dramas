"""绘制第 194 篇的封面和正文图，另存含图的本地手机预览。"""
import base64
import html
import re
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from _md2html import convert

ROOT = Path(__file__).resolve().parent
ARTICLE = ROOT.parent / '文章/194_发布版.md'
COVER = ROOT / '封面_194_AI短剧课_900x383.png'
FIGURE = ROOT / '194_图1_试稿结算对照_1080.png'
PREVIEW = ROOT / '_tmp_preview_194.html'
SANS = '/System/Library/Fonts/Hiragino Sans GB.ttc'
SERIF = '/System/Library/Fonts/Supplemental/Songti.ttc'
INK, DEEP, BLUE = '#142E46', '#0D2137', '#2A4E6D'
CREAM, WHITE, GOLD = '#F6F2E8', '#FFFDF7', '#FFC061'
MUTED, RUST, PALE = '#506374', '#91400F', '#DDE6EB'
TUITION, PRICE, COST, BATCH = 5980, 100, 30, 10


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
    # 字样收进居中的 383 像素，两翼单独绘制道具，横版和方形裁剪共用。
    img = Image.new('RGB', (900, 383), INK)
    d = ImageDraw.Draw(img)
    for i in range(-400, 1000, 34):
        d.line((i, 383, i+383, 0), fill='#1A3751', width=1)
    for y in (16, 357):
        for x in range(11, 891, 23):
            d.rounded_rectangle((x, y, x+11, y+9), radius=2, fill='#36536B')

    def place(layer, center, tilt):
        rotated = layer.rotate(tilt, resample=Image.Resampling.BICUBIC, expand=True)
        rotated.thumbnail((238, 248), Image.Resampling.LANCZOS)
        xy = (center[0]-rotated.width//2, center[1]-rotated.height//2)
        img.paste(rotated, xy, rotated)

    # 左侧场记板
    slate = Image.new('RGBA', (242, 245))
    p = ImageDraw.Draw(slate)
    p.rounded_rectangle((18, 94, 237, 239), 15, DEEP)
    p.rounded_rectangle((9, 84, 230, 230), 13, WHITE)
    p.rounded_rectangle((18, 106, 221, 220), 8, BLUE)
    p.rounded_rectangle((9, 74, 230, 104), 5, GOLD)
    for x in range(19, 205, 44):
        p.polygon([(x, 74), (x+20, 74), (x+35, 104), (x+15, 104)], DEEP)
    p.polygon([(99, 130), (99, 195), (154, 162)], GOLD)
    p.polygon([(7, 47), (218, 1), (225, 30), (13, 76)], WHITE)
    for j in range(5):
        x, y = 25+43*j, 43-9.4*j
        p.polygon([(x, y), (x+19, y-4), (x+11, y+28), (x-8, y+32)], DEEP)
    p.polygon([(8, 57), (24, 53), (49, 103), (9, 103)], '#7999B0')
    p.ellipse((13, 62, 23, 72), fill=DEEP)
    p.ellipse((19, 84, 29, 94), fill=DEEP)
    place(slate, (130, 197), 9)

    # 右侧计算器
    calc = Image.new('RGBA', (208, 260))
    p = ImageDraw.Draw(calc)
    p.rounded_rectangle((6, 9, 202, 257), 22, DEEP)
    p.rounded_rectangle((5, 4, 201, 245), 22, '#87A4B7')
    p.rounded_rectangle((5, 0, 201, 236), 22, WHITE)
    p.rounded_rectangle((21, 18, 185, 79), 8, INK)
    label(p, 171, 30, '0.00', 42, GOLD, (23, 18, 185, 79), anchor='rt')
    for i in range(3):
        for j in range(4):
            x, y = 22+j*42, 95+i*44
            p.rounded_rectangle((x, y, x+34, y+34), 7, BLUE if j < 3 else GOLD)
            if j < 3:
                p.ellipse((x+13, y+13, x+21, y+21), fill=WHITE)
            else:
                p.line((x+7, y+17, x+27, y+17), fill=INK, width=4)
                if i == 0:
                    p.line((x+17, y+7, x+17, y+27), fill=INK, width=4)
                if i == 2:
                    p.line((x+7, y+12, x+27, y+12), fill=INK, width=4)
                    p.line((x+7, y+17, x+27, y+17), fill=GOLD, width=4)
                    p.line((x+7, y+22, x+27, y+22), fill=INK, width=4)
    place(calc, (770, 197), -11)

    safe = (268, 32, 632, 350)
    label(d, 450, 51, f'{TUITION}元', 86, GOLD, safe, anchor='mt')
    label(d, 450, 152, 'AI短剧课', 78, WHITE, safe, anchor='mt')
    d.rounded_rectangle((283, 254, 617, 329), 13, GOLD)
    label(d, 455, 270, '接几单才回本？', 43, DEEP, safe, anchor='mt')
    return img


def body():
    img = Image.new('RGB', (1080, 1350), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 1080, 276), INK)
    head = (44, 22, 1040, 270)
    label(d, 57, 42, '一人短剧厂牌   /   学费试算', 35, PALE, head)
    label(d, 1020, 42, '假设算例', 35, GOLD, head, anchor='rt')
    label(d, 54, 112, '交10份试稿，能剩多少钱？', 72, WHITE, head)
    label(d, 56, 211, f'每份平均花{COST}元（含返工），结清一份收{PRICE}元', 41, GOLD, head)

    def row(y, paid):
        area = (72, y+16, 1010, y+296)
        income, outlay = PRICE * paid, COST * BATCH
        net = income - outlay
        d.rounded_rectangle((42, y, 1038, y+303), 25, WHITE, outline='#DEDACF', width=2)
        label(d, 82, y+38, f'结清{paid}份', 56, INK, area)
        label(d, 995, y+39, f'余下{BATCH-paid}份没收入', 40, MUTED, area, anchor='rt')
        for i in range(BATCH):
            x, top = 82+92*i, y+121
            d.rounded_rectangle((x, top, x+82, top+66), 11, BLUE if i < paid else PALE)
            if i < paid:
                d.line((x+21, top+33, x+36, top+48, x+62, top+18), fill=GOLD, width=9, joint='curve')
            else:
                d.rounded_rectangle((x+25, top+30, x+57, top+36), 3, MUTED)
        label(d, 82, y+229, f'实收{income}元，花费{outlay}元', 43, INK, area)
        label(d, 994, y+218, f'剩{net}元', 58, RUST, area, anchor='rt')
        return net

    paid = 6
    gain = row(309, paid)
    breakeven = row(637, 3)
    assert gain == 300 and breakeven == 0
    batches = (TUITION+gain-1)//gain
    assert batches == 20 and batches*gain-TUITION == 20
    bottom = (65, 967, 1010, 1218)
    d.rounded_rectangle((42, 973, 1038, 1219), 26, INK)
    label(d, 82, 1014, f'若每组结清{paid}份，抵回{TUITION}元学费需', 46, WHITE, bottom)
    label(d, 82, 1097, f'{batches}组  /  交{batches*BATCH}份  /  结清{batches*paid}份', 57, GOLD, bottom)
    label(d, 540, 1266, '按整组计算，未计工时和固定开支。单价为假设。', 37, MUTED,
          (40, 1250, 1040, 1330), style='normal', anchor='mt')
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
    display_title = title.replace('，', '，</span><span>', 1)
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
*{{box-sizing:border-box}}body{{margin:0;background:#f6f2e8;color:#182531;font:17px/1.85 -apple-system,"PingFang SC",sans-serif}}
main{{max-width:680px;margin:auto;background:white;padding-bottom:32px}}
header img,figure img{{width:100%;height:auto;display:block}}
article,footer{{padding:0 20px}}h1{{font-size:24px;line-height:1.45;margin:23px 0 8px}}h1 span{{display:inline-block}}
small{{font-size:14px;color:#506374}}p{{margin:1.05em 0}}strong{{color:#91400f}}
h2{{font-size:20px;line-height:1.5;margin:30px 0 14px;color:#142e46;text-wrap:pretty}}
figure{{margin:24px -7px}}footer{{font-size:14px;color:#526273;overflow-wrap:anywhere}}
footer h2{{border-top:1px solid #e4e9e5;padding-top:18px;font-size:17px}}
ul{{padding-left:1.2em}}li{{margin:8px 0}}a{{color:#315e71;text-underline-offset:3px}}
</style>
<main><header><img src="{data_url(COVER)}" alt="{title}"></header>
<article><h1><span>{display_title}</span></h1><small>一人短剧厂牌　·　本地预览</small>
{body}</article><footer><h2>来源与边界</h2>{refs}</footer></main></html>"""
    PREVIEW.write_text(page, encoding='utf-8')
    assert PREVIEW.read_text(encoding='utf-8') == page
    print(PREVIEW.name, PREVIEW.stat().st_size)


if __name__ == '__main__':
    save_checked(cover(), COVER, (900, 383))
    save_checked(body(), FIGURE, (1080, 1350))
    preview()
