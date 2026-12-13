"""深圳两批微短剧拟资助项目。按附件序号复算、制图、生成可离线核对的本地预览。"""
import base64
import html
import re
from functools import lru_cache
from math import cos, sin, pi
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from _md2html import convert

HERE = Path(__file__).resolve().parent
ARTICLE = HERE.parent / '文章/196_发布版.md'
COVER = HERE / '封面_196_深圳短剧扶持_900x383.png'
FIGS = [HERE / '196_图1_项目数与金额_1080.png', HERE / '196_图2_剧目金额排序_1080.png']
PREVIEW = HERE / '_tmp_preview_196.html'
PDF = 'https://www.sz.gov.cn/attachment/1/1756/1756341/13021044.pdf'
XLSX = 'https://wtl.sz.gov.cn/attachment/1/1778/1778667/13108660.xlsx'

# 第一批 PDF 序号 1 至 12。单位为百元，整数相加，展示时转回万元。
# 多方向同一行只取一次。两批中仅这些行属于创作生产。
PLAYS = [
    ('神·笔', 2860), ('来了就是深圳人之立正，永不稍息', 3000), ('喜欢你的声音', 2000),
    ('孩有孩样', 33), ('我比奶奶大三岁', 2128), ('暗处', 15000), ('盲女', 2596),
    ('白蛇传', 840), ('牛郎织女', 360), ('梁山伯与祝英台', 970), ('一路长安', 1995),
    ('我在古代叱咤风云', 575),
]
# PDF 序号 13 至 25 的服务项目用方向简写。第二批 XLSX Sheet1 仅 E3 一个金额。
SERVICES = [
    ('园区 / 深圳湾', 15000), ('园区 / 智恒', 15000), ('拍摄空间', 7124),
    ('播放平台 / 七果', 10000), ('播放平台 / 漫森', 8136), ('公共服务 / 剧查查', 15000),
    ('公共服务 / 译制分发', 3029), ('技术研发', 10000), ('活动 / 智恒分会场', 4929),
    ('活动 / 新桥分会场', 539), ('活动 / 剧查查大会', 10000),
    ('经纪代理 / 海外发行', 4908), ('经纪代理 / 发行与出海', 2074),
]
SECOND = [('活动 / 短片节开幕式暨专场', 24717)]
ROWS = PLAYS + SERVICES + SECOND
DRAMA = sum(x for _, x in PLAYS)
TOTAL = sum(x for _, x in ROWS)
FIRST = TOTAL - SECOND[0][1]
SHARE = DRAMA / TOTAL
ORDER = sorted(PLAYS, key=lambda x: -x[1])


def money(value):
    return f'{value // 100}.{value % 100:02d}'


def verify(md):
    assert (len(PLAYS), len(ROWS), FIRST, TOTAL) == (12, 26, 138096, 162813)
    assert (DRAMA, FIRST-DRAMA, TOTAL-DRAMA) == (32357, 105739, 130456)
    assert ORDER[:2] == [('暗处', 15000), ('来了就是深圳人之立正，永不稍息', 3000)]
    assert sum(x <= 3000 for _, x in PLAYS) == 11
    assert sum(x*len(PLAYS) < DRAMA for _, x in PLAYS) == 9 and "9部低于" in md
    # 第一批“扶持方向”含 AIGC 的行，金额为项目整行总额。
    tech = [PLAYS[i-1] for i in (1, 8, 9, 10, 11)]
    tech_total = sum(value for _, value in tech)
    other_total = DRAMA-ORDER[0][1]
    assert tech_total == 7025 and other_total == 17357
    assert '5个项目' in md and '其余11部合计' in md
    for name, _ in tech:
        assert f'《{name}》' in md
    assert '，'.join(f'《{name}》{money(value)}万元' for name, value in PLAYS[7:10]) in md
    for val in [FIRST, DRAMA, TOTAL, TOTAL-DRAMA, SECOND[0][1], ROWS[11][1]+ROWS[15][1],
                other_total, tech_total]:
        assert money(val) in md
    for fraction in [SHARE, DRAMA/FIRST, ORDER[0][1]/DRAMA, len(PLAYS)/len(ROWS)]:
        assert f'{fraction:.1%}' in md
    for amount, count in [(DRAMA, len(PLAYS)), (other_total, len(PLAYS)-1)]:
        assert f'{amount/100/count:.2f}' in md
    assert '《' + ORDER[1][0] + '》' in md


INK, MUTED, PAPER = '#10244A', '#485F79', '#F7F6F0'
BLUE, DARK, PALE = '#194DBC', '#0C2250', '#DCE5F6'
GOLD, WHITE, RED = '#FFC958', '#FFFDF6', '#AD452B'
S = 3
FACES = {'b': ('Hiragino Sans GB.ttc', 2), 'r': ('Hiragino Sans GB.ttc', 0),
         'num': ('Supplemental/DIN Alternate Bold.ttf', 0)}


@lru_cache(None)
def font(size, face):
    path, index = FACES[face]
    return ImageFont.truetype('/System/Library/Fonts/' + path, size*S, index=index)


def xy(*coords):
    return tuple(round(x*S) for x in coords)


class Canvas:
    def __init__(self, w, h, bg=PAPER):
        self.size = (w, h)
        self.im = Image.new('RGB', xy(w, h), bg)
        self.d = ImageDraw.Draw(self.im)

    def box(self, x, y, w, h, c, radius=0):
        self.d.rounded_rectangle(xy(x, y, x+w, y+h), round(radius*S), c)

    def disk(self, x, y, r, c):
        self.d.ellipse(xy(x-r, y-r, x+r, y+r), fill=c)

    def poly(self, pts, c):
        self.d.polygon([xy(*p) for p in pts], fill=c)

    def line(self, pts, c, width=2):
        self.d.line([xy(*p) for p in pts], fill=c, width=round(width*S), joint='curve')

    def text(self, x, y, s, size, c=INK, face='b', anchor='lt', bounds=None):
        f = font(size, face)
        area = self.d.textbbox(xy(x, y), s, anchor=anchor, font=f)
        a, b, u, v = xy(*(bounds or (0, 0, *self.size)))
        assert a <= area[0] < area[2] <= u and b <= area[1] < area[3] <= v, (s, area, bounds)
        self.d.text(xy(x, y), s, fill=c, font=f, anchor=anchor)

    def save(self, path):
        self.im.resize(self.size, Image.Resampling.LANCZOS).save(path)
        with Image.open(path) as im:
            assert im.size == self.size and im.mode == 'RGB'
            im.verify()
        print(path.name, path.stat().st_size)


def reel(p, x, y, r):
    for scale, color in [(1, DARK), (.968, '#5984CF'), (.942, DARK), (.90, '#2C5FB1'), (.865, '#194DA8')]:
        p.disk(x, y, r*scale, color)
    for i in range(6):
        a = pi*(i/3+.1)
        cx, cy = x+r*.565*cos(a), y+r*.565*sin(a)
        p.disk(cx, cy+2, .223*r, '#6D95DE')
        p.disk(cx, cy, .223*r, DARK)
        p.disk(x+r*.668*cos(a+pi/6), y+r*.668*sin(a+pi/6), .025*r, '#9ABAF2')
    for radius, color in [(.25, DARK), (.20, '#81A7ED'), (.16, BLUE), (.08, DARK)]:
        p.disk(x, y, r*radius, color)


def cover():
    p = Canvas(900, 383, DARK)
    p.poly([(0, 184), (900, -190), (900, 425), (0, 223)], '#113270')
    p.poly([(0, 193), (900, -50), (900, 369), (0, 220)], '#163C87')
    p.line([(0, 193), (900, -50)], '#285399', 1)
    # 右侧以几何线条绘制深圳城市轮廓。
    p.disk(815, 163, 83, GOLD)
    for j in range(5):
        p.box(721, 179+j*12, 186, j+1, '#EEA141')
    for x, y, w in [(621,317,33), (654,267,39), (704,246,31), (743,198,51), (854,154,24), (881,219,28)]:
        p.box(x, y, w, 388-y, '#2454A8')
        p.box(x, y, 4, 380-y, '#4876BF')
    p.poly([(686,374), (696,140), (704,87), (711,140), (724,374)], DARK)
    p.line([(698,279),(701,142),(704,90),(709,144),(716,310)], '#80A5DB', 2)
    p.poly([(756,356),(772,121),(784,73),(794,35),(804,73),(815,121),(833,356)], DARK)
    for dx in range(-3,4):
        p.line([(794+dx*10,343), (794+dx*5.8,122), (794+dx*2.5,76), (794,39)], '#4275C9', 1.6)
    for x, y, w in [(624,355,39),(660,305,32),(721,285,30),(752,239,24),(826,219,45),(871,274,35)]:
        p.box(x, y, w, 383-y, DARK)
        for j in range(6):
            p.box(x+5, y+10+j*10, w-10, 2, '#456BB4')
    p.poly([(0,278), (0,383), (299,383), (229,276)], DARK)
    reel(p, 51, 199, 168)
    # 从卷盘延伸出的弧形胶片
    def band(t, v):
        return (t, 290+45*sin((t-100)/102)+max(t-158,0)**2/193+v)
    for off, height, c in [(-6, 103, DARK), (-2, 95, '#5287D4'), (1, 89, DARK)]:
        p.poly([band(i, off) for i in range(-5,335)] +
               [band(i, off+height) for i in range(334,-6,-1)], c)
    for i in range(-10,325,15):
        for v in (6,77):
            p.poly([band(i,v),band(i+9,v),band(i+9,v+7),band(i,v+7)], '#90B8EB')
    for i in range(-50,320,76):
        p.poly([band(k,19) for k in range(i,i+70)]+[band(k,71) for k in range(i+69,i-1,-1)], '#305BA5')
    square = (274, 23, 626, 354)
    p.text(450, 58, '深圳短剧扶持', 49, WHITE, 'b', 'mt', square)
    p.text(450, 135, f'{SHARE:.1%}', 127, GOLD, 'num', 'mt', square)
    p.text(450, 269, '两批公示中剧目金额占比', 30, WHITE, 'b', 'mt', square)
    p.save(COVER)

def header(p, n, title, sub):
    p.box(0, 0, 1080, 235, DARK)
    p.box(58, 43, 32, 7, GOLD)
    p.text(108, 30, '深圳微短剧扶持   /   2026 年公示', 32, WHITE)
    p.text(1020, 26, f'0{n} / 02', 41, GOLD, 'num', 'rt')
    p.text(56, 90, title, 57, WHITE)
    p.text(60, 174, sub, 33, '#C8DBFF', 'r')


def footer(p, source):
    p.box(58, 1243, 964, 2, '#BBC6D7')
    p.text(58, 1277, source, 28, MUTED, 'r')


def comparison():
    p = Canvas(1080, 1350)
    header(p, 1, '剧目接近一半，金额约占两成', '根据深圳市文化广电旅游体育局两批公示逐项相加')
    for x, color, title in [(60, BLUE, '创作生产（剧目）'), (600, GOLD, '产业服务')]:
        p.box(x, 293, 36, 36, color)
        p.text(x+54, 292, title, 36)
    for i, (label, left, right, fraction) in enumerate([
        ('项目数', '12 部剧', '14 个服务项目', len(PLAYS)/len(ROWS)),
        ('拟资助额', money(DRAMA)+' 万元', money(TOTAL-DRAMA)+' 万元', SHARE),
    ]):
        y = 400+i*333
        p.text(60, y, label, 44)
        p.text(1020, y+3, ['共 26 个项目', f'共 {money(TOTAL)} 万元'][i], 36, MUTED, 'r', 'rt')
        cut = round(960*fraction)
        p.box(60, y+80, 960, 120, GOLD)
        p.box(60, y+80, cut, 120, BLUE)
        p.text(60+cut/2, y+118, f'{fraction:.1%}', 57, WHITE, 'num', 'mt')
        p.text(540+cut/2, y+118, f'{1-fraction:.1%}', 57, INK, 'num', 'mt')
        p.text(60, y+230, left, 39, BLUE)
        p.text(1020, y+230, right, 39, INK, 'b', 'rt')
    p.box(60, 1070, 960, 135, PALE, 14)
    p.text(88, 1090, '第一批有 12 部剧、13 个产业服务项目。', 36)
    p.text(88, 1148, '第二批仅新增短片节活动，拟资助 247.17 万元。', 36)
    footer(p, '据第一批、第二批拟资助清单复算。多方向项目按一项计。')
    p.save(FIGS[0])


def ranked():
    p = Canvas(1080, 1350)
    header(p, 2, '《暗处》占剧目拟资助额的46.4%', '12 部剧均在第一批公示，合计 323.57 万元')
    p.text(59, 268, '剧名', 32, MUTED)
    p.text(1021, 268, '拟资助金额（万元）', 32, MUTED, 'b', 'rt')
    y = 333
    for n, (name, value) in enumerate(ORDER):
        lines = [name] if len(name) <= 9 else ['来了就是深圳人之', '立正，永不稍息']
        assert ''.join(lines) == name
        boxh = 113 if len(lines) == 2 else 72
        c = RED if n == 0 else BLUE
        p.box(58, y-3, 964, 1, '#D6D9DA')
        for j, line in enumerate(lines):
            p.text(58, y+16+j*43, line, 37, INK, 'b', 'lt', (55, y, 420, y+boxh))
        cy = y+boxh/2-1
        p.box(423, cy-12, 426, 24, '#E3E6E9')
        p.box(423, cy-12, 426*value/ORDER[0][1], 24, c)
        p.text(1019, cy-18, money(value), 45, c, 'num', 'rt')
        y += boxh
    assert y < 1243
    footer(p, '据深圳市文化广电旅游体育局第一批公示清单第 1 至 12 项绘制。')
    p.save(FIGS[1])

def image_tag(path, alt):
    encoded = base64.b64encode(path.read_bytes()).decode('ascii')
    with Image.open(path) as im:
        w, h = im.size
    return (f'<img alt="{html.escape(alt)}" width="{w}" height="{h}" '
            f'src="data:image/png;base64,{encoded}">')


def workings():
    """本地校对用。微信只用正文及两图。"""
    entries = []
    for batch, start, group, items in [
        ('第一批', 1, '创作生产', PLAYS),
        ('第一批', 13, '产业服务', SERVICES),
        ('第二批', 1, '产业服务', SECOND),
    ]:
        rows = ''.join(f'<tr><td>{i}</td><td>{html.escape(name)}</td><td>{money(amount)}</td></tr>'
                       for i, (name, amount) in enumerate(items, start))
        total = money(sum(x for _, x in items))
        entries.append(f'<h3>{batch}　{group}</h3><table><thead><tr><th>序号</th>'
                       '<th>剧名或服务简称</th><th>万元</th></tr></thead>'
                       f'<tbody>{rows}</tbody><tfoot><tr><td colspan="2">小计</td>'
                       f'<td>{total}</td></tr></tfoot></table>')
    return ('<aside><details><summary>核对两批公示的 26 项金额（仅本地）</summary>'
            f'<p>按附件顺序列出拟资助金额。<a href="{PDF}">第一批原表</a>　'
            f'<a href="{XLSX}">第二批原表</a></p>' + ''.join(entries) +
            f'<p>两批合计 {money(TOTAL)} 万元。剧目金额占比为 {money(DRAMA)} ÷ {money(TOTAL)} ≈ {SHARE:.1%}。</p>'
            '<p>第一批第 1、8、9、10、11 项的扶持方向含 AIGC，项目合计 70.25 万元。'
            '第 1、11 项还列了其他扶持方向，无法分离各方向金额。</p>'
            '<p>扣除第 6 项《暗处》后，余下 11 部合计 173.57 万元，每部平均约 15.78 万元。</p>'
            '</details></aside>')


def preview(md):
    title = html.escape(md.splitlines()[0][2:])
    # 本地窄屏按语义换行，微信编辑器仍使用纯文本标题和原文。
    heading = re.sub(r'深圳短剧两批拟资助|约\d+万，|剧目金额占近两成',
                     r'<span class="keep">\g<0></span>', title)
    content, sources = convert(md).split('<h2>来源与边界</h2>')
    def wrap_text(m):
        return re.sub(r'搜到5行“AIGC”，|能算出AI剧的补贴吗？|\d+(?:\.\d+)?万元[。，]?',
                      r'<span class="keep">\g<0></span>', m[0])

    content = re.sub(r'<p>(?!【图 ).*?</p>|<h2>.*?</h2>', wrap_text, content)
    for i, path in enumerate(FIGS, 1):
        content, n = re.subn(rf'<p>【图 {i}：([^】]+)】</p>',
                             lambda m: '<figure>'+image_tag(path, m[1])+'</figure>', content)
        assert n == 1
    assert '【图' not in content and content.count('<img ') == len(FIGS)
    style = """*{box-sizing:border-box}
body{background:#e9edf3;margin:0;font:17px/1.85 -apple-system,"PingFang SC",sans-serif;color:#172742}
main{max-width:680px;margin:auto;background:#fff;padding-bottom:36px}
article,footer,aside{padding:0 21px}figure{margin:24px -8px}img{display:block;width:100%;height:auto}
h1,h2{color:#0c2250;line-height:1.43;text-wrap:balance}.keep{white-space:nowrap}
h1{font-size:24px;margin:23px 0 6px}small,footer,aside{font-size:14px;color:#50627a}
h2{font-size:21px;margin:32px 0 15px}p{margin:1em 0}strong{color:#194daf}
footer h2{border-top:1px solid #cbd6e4;padding-top:20px;font-size:17px}
ul{padding-left:1.25em}li{margin-bottom:10px}a{color:#184ead;text-underline-offset:3px}
summary{cursor:pointer;color:#1748a3;font-weight:600;padding:12px 0}
h3{margin:22px 0 6px;color:#0c2250}table{font-variant-numeric:tabular-nums;width:100%;border-collapse:collapse}
th,td{text-align:left;padding:7px 5px;border-bottom:1px solid #e0e5ed}
th:first-child{width:3.3em}th:last-child,td:last-child{text-align:right}tfoot,th{font-weight:600;background:#edf2fc}"""
    page = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · 一人短剧厂牌</title><style>{style}</style></head><body>
<main><header>{image_tag(COVER,title)}</header><article>
<h1>{heading}</h1><small>一人短剧厂牌　·　本地预览</small>{content}</article>
<footer><h2>来源与边界</h2>{sources}</footer>{workings()}</main></body></html>"""
    PREVIEW.write_text(page, encoding='utf-8')
    assert PREVIEW.read_text(encoding='utf-8') == page
    print(PREVIEW.name, PREVIEW.stat().st_size)


if __name__ == '__main__':
    article = ARTICLE.read_text(encoding='utf-8')
    verify(article)
    cover()
    comparison()
    ranked()
    preview(article)
