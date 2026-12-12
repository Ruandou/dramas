"""第195篇。读取原稿镜长绘制可复算的时间轴、道具走向图和封面，输出离线预览。"""
import base64
import html
import re
from functools import lru_cache
from itertools import accumulate
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from _md2html import convert

HERE = Path(__file__).resolve().parent
ARTICLE = HERE.parent / '文章/195_发布版.md'
SCRIPT = HERE.parents[1] / 'dramas/这间铺子只卖近路/剧本/EP02/EP02_两头响.md'
COVER = HERE / '封面_195_可灵45秒_900x383.png'
FIGURES = [HERE / '195_图1_第14镜切点_1080.png', HERE / '195_图2_两文钱去向_1080.png']
PREVIEW = HERE / '_tmp_preview_195.html'
INK, TEAL, PAPER = '#103E39', '#176C60', '#FAF5E8'
RED, LIGHT, DARK = '#BC3E23', '#D5E9DF', '#0D302D'
GOLD, WHITE, MUTED = '#F3BB61', '#FFFEF9', '#46645D'
SCALE = 2
FACES = {'b': ('Hiragino Sans GB.ttc', 2), 'r': ('Hiragino Sans GB.ttc', 0),
         'song': ('Supplemental/Songti.ttc', 0), 'num': ('Supplemental/DIN Alternate Bold.ttf', 0)}


def read_shots():
    script = SCRIPT.read_text(encoding='utf-8')
    rows = [line.split('|') for line in script.splitlines() if re.match(r'^\| \d+ \| .EP02-S\d+.', line)]
    assert [int(row[1]) for row in rows] == list(range(1, 28))
    points = list(accumulate([0] + [int(row[7]) for row in rows]))
    assert points[::3] == [0, 10, 19, 30, 40, 50, 59, 69, 80, 90]
    assert points[12:16] == [40, 43, 46, 50]
    assert ['左手' in rows[14][11], '西门碗' in rows[15][10], '右手' in rows[16][10],
            '茶末' in rows[17][10], '围裙' in rows[18][10]] == [True] * 5
    return points


@lru_cache(None)
def font(pt, key):
    path, index = FACES[key]
    return ImageFont.truetype('/System/Library/Fonts/' + path, pt*SCALE, index=index)


def scaled(*xy):
    return tuple(round(a*SCALE) for a in xy)


class Page:
    def __init__(self, w=1080, h=1350, bg=PAPER):
        self.size = (w, h)
        self.image = Image.new('RGB', scaled(w, h), bg)
        self.d = ImageDraw.Draw(self.image)

    def rect(self, x, y, w, h, col, radius=0):
        self.d.rounded_rectangle(scaled(x, y, x+w, y+h), round(radius*SCALE), col)

    def oval(self, x, y, rx, ry, col):
        self.d.ellipse(scaled(x-rx, y-ry, x+rx, y+ry), fill=col)

    def poly(self, pts, col):
        self.d.polygon([scaled(*p) for p in pts], fill=col)

    def line(self, pts, col, w=2):
        self.d.line([scaled(*p) for p in pts], fill=col, width=round(w*SCALE), joint='curve')

    def text(self, x, y, s, pt, col=INK, key='b', anchor='mt', bounds=None):
        xy = scaled(x, y)
        f = font(pt, key)
        box = self.d.textbbox(xy, s, font=f, anchor=anchor)
        a, b, c, d = scaled(*(bounds or (0, 0, *self.size)))
        assert a <= box[0] < box[2] <= c and b <= box[1] < box[3] <= d, (s, box, bounds)
        self.d.text(xy, s, font=f, fill=col, anchor=anchor)

    def save(self, path):
        self.image.resize(self.size, Image.Resampling.LANCZOS).save(path)
        with Image.open(path) as saved:
            assert saved.size == self.size and saved.mode == 'RGB'
            saved.verify()
        print(path.name, path.stat().st_size)


def basket(p, x):
    # 两侧同一根扁担的茶篓。绳索、压盖、经纬篾和封绳按几何坐标绘制。
    for side in (-1, 1):
        p.line([(x, 67), (x+side*79, 196)], INK, 6)
        p.line([(x, 68), (x+side*78, 194)], '#B78640', 2)
    p.oval(x, 315, 72, 6, '#DCCFAE')
    p.poly([(x-84, 192), (x+84, 192), (x+62, 299), (x-62, 299)], DARK)
    p.oval(x, 294, 63, 14, DARK)
    for j in range(10):
        y, r = 199+j*10, 79-j*2
        p.line([(x+r*t/24, y+11*(1-(t/24)**2)) for t in range(-24, 25)], '#BC9049', 5)
    for j in range(-8, 9):
        a = j/9
        p.line([(x+82*a, 199+11*(1-a*a)), (x+62*a, 295+10*(1-a*a))], INK, 3)
    p.oval(x, 191, 88, 20, DARK)
    p.oval(x, 189, 85, 16, '#BF8D42')
    p.oval(x, 187, 75, 13, INK)
    p.oval(x, 185, 67, 10, TEAL)
    p.line([(x-59, 186), (x+58, 186)], GOLD, 2)
    p.line([(x-35, 182), (x-45, 204), (x-33, 301)], INK, 9)
    p.line([(x+35, 182), (x+45, 204), (x+33, 301)], INK, 9)
    p.line([(x-76, 230), (x-35, 238), (x+35, 238), (x+76, 230)], DARK, 9)
    p.line([(x, 70), (x, 205), (x-8, 227)], RED, 5)
    p.oval(x, 204, 8, 7, RED)
    p.poly([(x-7, 215), (x+3, 215), (x+2, 254), (x-16, 250)], RED)
    for j in range(4):
        p.rect(x-9, 60+j*5, 18, 4, RED if j < 3 else INK, 2)


def cover():
    p = Page(900, 383)
    for x in range(0, 901, 10):
        h = 14 if x % 50 == 0 else 6
        p.rect(x, 0, 1.6, h, '#A9AEA0')
        p.rect(x, 383-h, 1.6, h, '#A9AEA0')
    for x in (132, 768):
        p.oval(x, 193, 114, 114, '#E4E8D6')
    pole = [(x, 43+35*((x-450)/400)**2) for x in range(35, 866)]
    p.line(pole, DARK, 13)
    p.line([(x, y-2) for x, y in pole], '#9D7438', 3)
    for x in (132, 768):
        basket(p, x)
    safe = (270, 20, 630, 355)
    p.text(450, 69, '可灵内测', 60, INK, 'b', bounds=safe)
    p.text(394, 144, '45', 168, RED, 'num', bounds=safe)
    p.text(545, 170, '秒', 104, RED, 'song', bounds=safe)
    p.text(450, 290, '90秒短剧怎么切', 44, INK, bounds=safe)
    p.poly([(440, 383), (460, 383), (450, 360)], RED)
    p.save(COVER)


def heading(p, n, title, desc):
    p.rect(0, 0, 1080, 247, INK)
    p.text(60, 42, '一人短剧厂牌  /  分镜推演', 34, LIGHT, anchor='lt')
    p.text(1020, 42, '0' + str(n) + '   /   02', 34, GOLD, anchor='rt')
    p.text(55, 100, title, 70, WHITE, 'song', 'lt')
    p.text(60, 191, desc, 35, GOLD, anchor='lt')
    p.line([(56, 1257), (1024, 1257)], '#B4BDAF', 2)
    p.text(54, 1283, '《这间铺子只卖近路》第二集《两头响》', 30, MUTED, anchor='lt')
    p.text(1023, 1283, '据分镜稿绘制', 30, MUTED, anchor='rt')


def timeline(times):
    p = Page()
    heading(p, 1, '第45秒，切在了哪儿？', '按原分镜计时，假设每次可取用的画面不超过45秒')
    total, mid = times[-1], times[-1]//2
    a, b, c, d = times[12:16]
    x = lambda t: 72 + 936*t/total
    zoom = lambda t: 72 + 936*(t-a)/(d-a)
    p.text(72, 294, '全片 90 秒', 39, anchor='lt')
    p.text(1008, 294, '9 段  /  27 镜', 37, MUTED, anchor='rt')
    for i, (t, end) in enumerate(zip(times[::3], times[3::3])):
        p.rect(x(t)+2, 362, x(end)-x(t)-4, 51, GOLD if i==4 else (TEAL if i%2 else INK), 4)
    for t in times:
        p.line([(x(t), 403), (x(t), 413)], PAPER, 2)
    p.poly([(x(a), 417), (x(d), 417), (zoom(d), 530), (zoom(a), 530)], '#EFE3C8')
    p.text(540, 458, '放大中间 10 秒', 37)
    p.text(72, 440, '0', 34, MUTED)
    p.text(1008, 440, str(total), 34, MUTED)
    for i, (u, v, task) in enumerate([(a,b,'拢绳'), (b,c,'扶担松手'), (c,d,'亮钱')]):
        center = (zoom(u)+zoom(v))/2
        p.rect(zoom(u)+3, 530, zoom(v)-zoom(u)-6, 159, GOLD if i==1 else LIGHT, 7)
        p.text(center, 555, f'第{13+i}镜', 36)
        p.text(center, 614, task, 48, INK, 'song')
    for t in (a,b,c,d):
        p.line([(zoom(t), 689), (zoom(t), 714)], INK, 3)
        p.text(zoom(t), 727, str(t), 39)
    p.line([(zoom(b), 674), (zoom(c), 674)], INK, 8)
    p.line([(zoom(mid), 700), (zoom(mid), 776)], RED, 7)
    p.poly([(zoom(mid)-18, 709), (zoom(mid)+18, 709), (zoom(mid), 676)], RED)
    p.text(zoom(mid), 792, '45 秒', 51, RED)
    p.text(540, 874, f'同一近景，前面留 {mid-b} 秒，后面接 {c-mid} 秒', 44)
    p.rect(54, 968, 972, 245, INK, 17)
    p.text(540, 1002, '若沿着第14镜的两端切', 46, WHITE)
    for j, t in enumerate((b,c)):
        y = 1077+65*j
        p.text(102, y, f'{t} 秒切', 41, GOLD, anchor='lt')
        p.text(301, y, f'前 {t} 秒 ＋ 后 {total-t} 秒', 40, WHITE, anchor='lt')
        side = '后段' if t < mid else '前段'
        p.text(978, y, f'{side}超 {abs(t-mid)} 秒', 40, GOLD, anchor='rt')
    p.save(FIGURES[0])


def coin(p, x, y, r, bg, leaf=False):
    for s, color in ((1, '#75491F'), (.93, GOLD), (.81, '#A85D1C'), (.76, '#F4B959')):
        p.oval(x, y, r*s, r*s, color)
    for s, color in ((.31,'#794822'), (.22, bg)):
        p.rect(x-r*s, y-r*s, 2*r*s, 2*r*s, color)
    if leaf:
        p.poly([(x+16,y-17), (x+12,y-35), (x+30,y-44), (x+30,y-29)], DARK)
        p.oval(x+39,y-17,4,3,TEAL)


def money(times):
    p = Page()
    heading(p, 2, '过两道门，花了几文钱？', '从第15镜到第19镜，沿着叶婆的左右手往下看')
    p.text(540, 300, '第15镜   /   叶婆取出两文钱', 43)
    for x, side, color in [(280, '左手', TEAL), (800, '右手', RED)]:
        p.rect(x-225, 388, 450, 646, WHITE, 19)
        p.rect(x-225, 388, 450, 92, color, 19)
        p.rect(x-225, 455, 450, 25, color)
        p.text(x, 411, side+'一文', 48, WHITE)
        coin(p, x, 575, 64, WHITE)
        p.text(x, 675, '亮给门里人看' if x==280 else '攥钱扶住担头', 46, color)
        p.line([(x,742),(x,795)], color, 7)
        p.poly([(x-16,783), (x+16,783), (x,806)], color)
    # 第16镜，铜钱入碗。第18镜，东门外掌心的铜钱还沾着茶末。
    p.rect(247, 918, 66, 17, INK, 4)
    p.oval(280, 874, 100, 56, TEAL)
    p.rect(178, 816, 204, 53, WHITE)
    p.oval(280, 870, 102, 26, INK)
    p.oval(280, 869, 94, 17, LIGHT)
    coin(p, 280, 849, 30, LIGHT)
    p.poly([(185,879), (375,879), (352,902), (208,902)], TEAL)
    p.line([(200,889),(237,899),(323,899),(360,889)], GOLD, 5)
    coin(p, 800, 877, 61, WHITE, leaf=True)
    p.text(280, 963, '16镜 · 落入西碗', 42)
    p.text(800, 963, '18镜 · 出东门亮钱', 42)
    p.text(540, 1080, '第19镜，右手这一文收回围裙。', 53, INK, 'song')
    p.text(540, 1170, f'{times[14]}–{times[19]} 秒    /    带两文出发，过门只花一文', 39, RED)
    p.save(FIGURES[1])


def preview():
    md = ARTICLE.read_text(encoding='utf-8')
    title = html.escape(md.splitlines()[0][2:])
    text, sources = convert(md).split('<h2>来源与边界</h2>')

    def uri(path):
        return 'data:image/png;base64,' + base64.b64encode(path.read_bytes()).decode('ascii')

    for i, figure in enumerate(FIGURES, 1):
        text, n = re.subn(rf'<p>【图 {i}：([^】]+)】</p>',
                          lambda m: f'<figure><img alt="{m[1]}" width="1080" height="1350" src="{uri(figure)}"></figure>',
                          text)
        assert n == 1
    assert '【图' not in text and text.count('<img ') == 2
    page = f"""<!doctype html>
<html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · 一人短剧厂牌</title>
<style>
*{{box-sizing:border-box}}
body{{background:#edece4;margin:0;font:17px/1.87 -apple-system,"PingFang SC",sans-serif;color:#223631}}
main{{max-width:680px;margin:auto;background:white;padding-bottom:36px}}
figure{{margin:24px -8px}}img{{display:block;width:100%;height:auto}}
article,footer{{padding:0 21px}}h1,h2{{color:#103e39;line-height:1.47;text-wrap:balance}}
h1{{font-size:24px;margin:22px 0 6px}}small,footer{{font-size:14px;color:#53645f}}
h2{{font-size:21px;margin:33px 0 15px}}p{{margin:1em 0}}strong{{color:#9c341d}}
footer h2{{border-top:1px solid #cadcd7;padding-top:20px;font-size:17px}}
ul{{padding-left:1.2em}}li{{margin-bottom:10px}}a{{color:#176c60;text-underline-offset:3px}}
</style>
<main><header><img width="900" height="383" alt="可灵内测45秒，90秒短剧怎么切" src="{uri(COVER)}"></header>
<article><h1>{title}</h1><small>一人短剧厂牌　·　本地预览</small>
{text}</article><footer><h2>来源与边界</h2>{sources}</footer></main></html>"""
    PREVIEW.write_text(page, encoding='utf-8')
    assert PREVIEW.read_text(encoding='utf-8') == page
    print(PREVIEW.name, PREVIEW.stat().st_size)


if __name__ == '__main__':
    points = read_shots()
    cover()
    timeline(points)
    money(points)
    preview()
