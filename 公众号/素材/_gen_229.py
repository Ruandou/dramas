"""229 自制示意图、横封面、单文件预览。运行 python3 公众号/素材/_gen_229.py。"""
import base64
import json
import math
import re
from functools import lru_cache
from hashlib import sha256
from html import escape
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from _md2html import convert

HERE = Path(__file__).resolve().parent
MD = HERE.parent / '文章/229_发布版.md'
FIGS = [HERE / '229_图1_三集的三种进度_1080.png', HERE / '229_图2_两场报送条件对照_1080.png']
COVER = HERE / '封面_229_三集投哪边_900x383.png'
PREVIEW = HERE / '229_图文预览.html'
META = HERE / '229_编辑信息.json'
PROOF = HERE.parents[1] / 'samples/229_封面与配图验收.png'
INK, TEAL, CORAL, GOLD = '#112F3A', '#146A68', '#B4402C', '#F7B84E'
PALE, PAPER, LINE, MUTED = '#DDEAE5', '#FFF9ED', '#C0CFCA', '#425D63'
S = 2


@lru_cache(None)
def font(size, style):
    face, i = {'r': ('Hiragino Sans GB.ttc', 0), 'b': ('Hiragino Sans GB.ttc', 2),
               's': ('Supplemental/Songti.ttc', 0), 'n': ('Supplemental/DIN Alternate Bold.ttf', 0)}[style]
    return ImageFont.truetype('/System/Library/Fonts/' + face, size*S, index=i)


def points(coords):
    return tuple(round(x*S) for x in coords)


class Sheet:
    def __init__(self, w, h, bg):
        self.i = Image.new('RGB', (w*S, h*S), bg)
        self.d = ImageDraw.Draw(self.i)
        self.w, self.h = w, h

    def box(self, xy, color, radius=0):
        self.d.rounded_rectangle(points(xy), radius*S, fill=color)

    def poly(self, xy, color):
        self.d.polygon(points(xy), fill=color)

    def line(self, xy, color, width=2):
        self.d.line(points(xy), fill=color, width=round(width*S))

    def circle(self, x, y, r, color):
        self.d.ellipse(points((x-r, y-r, x+r, y+r)), fill=color)

    def label(self, x, y, txt, size, color=INK, style='b', pos='l', region=None):
        f = font(size, style)
        a, b, c, d = self.d.textbbox((0, 0), txt, font=f)
        x0 = x*S - (c-a)*{'l': 0, 'm': .5, 'r': 1}[pos]
        y0 = y*S - (d-b)*.5
        l, t, r, bottom = region or (0, 0, self.w, self.h)
        assert x0 >= S*l and y0 >= S*t and x0+c-a <= S*r and y0+d-b <= S*bottom, (txt, x0/S, (x0+c-a)/S)
        self.d.text((round(x0-a), round(y0-b)), txt, font=f, fill=color)

    def save(self, file):
        img = self.i.resize((self.w, self.h), Image.Resampling.LANCZOS)
        img.save(file, optimize=True)
        with Image.open(file) as check:
            assert check.size == (self.w, self.h) and check.tobytes() == img.tobytes()
        return img


def cover():
    # 电影胶片里的两座城市。中间一格单独裁切后保留完整标题。
    p = Sheet(900, 383, INK)
    for k in range(30):
        x = 8 + 30*k
        for y in (10, 359):
            p.box((x, y, x+14, y+13), '#F3E8CC', 2)
    p.box((0, 34, 251, 348), '#F8BF67')
    p.box((649, 34, 899, 348), '#97C9C5')
    p.circle(164, 121, 57, '#FFEDB1')
    p.circle(727, 115, 50, '#FDF1CC')
    for delta in (0, 25):
        x = 47+delta
        y = 92-delta/2
        p.line((x-10, y-5, x, y, x+9, y-7), CORAL, 2)
    p.poly((0,193,32,184,73,172,97,192,160,210,191,194,251,159,251,348,0,348), '#E88F48')
    p.poly((0,216,34,201,94,215,139,196,190,221,251,199,251,348,0,348), '#BF5434')
    p.box((0, 279, 251, 348), '#F1934B')
    # 层檐与城墙
    p.line((110, 82, 110, 121), INK, 3)
    p.circle(110, 92, 3, INK)
    for j in range(5):
        x, y, w = 110, 106+j*29, 22+j*5
        p.poly((x, y-5, x+w*.55, y+8, x+w, y+11, x+w+5, y+7, x+w-1, y+15,
                x-w+1, y+15, x-w-5, y+7, x-w, y+11, x-w*.55, y+8), INK)
        p.box((x-w*.61, y+14, x+w*.61, y+39), INK)
        for i in (-1, 0, 1):
            p.box((x+i*w*.38-2,y+18,x+i*w*.38+2,y+26), GOLD)
    for x in (0, 22, 39, 61, 167, 178, 201, 228, 246):
        p.circle(x, 259, 10+(x%17), INK)
    p.box((0, 259, 251, 281), INK)
    for j in range(7):
        x = 110+math.sin(j*4)*6
        p.line((x-39+j*4, 284+j*7, x+39-j*4, 284+j*7), CORAL, 4)
    # 山墙、拱窗与尖塔
    p.poly((649,231,677,204,698,218,746,168,777,185,820,140,852,168,882,132,
            899,141,899,348,649,348), '#5AA5A2')
    for x, y in ((804, 91), (782, 158), (826, 158)):
        p.poly((x-11, y+63, x, y, x+11, y+63), INK)
        p.box((x-9, y+60, x+9, 281), INK)
        for yy in range(y+69, 247, 22):
            p.box((x-3, yy, x+3, yy+11), '#F7D692', 3)
    p.line((804, 68, 804, 99), INK, 2)
    p.poly((805, 68, 823, 73, 805, 78), CORAL)
    for x, y in ((666,190), (707,154), (748,197), (854,161), (895,197)):
        for k in range(4):
            w = 4+k*5
            p.box((x-w, y+k*7, x+w, 288), INK)
        for yy in range(y+32, 268, 22):
            for xx in (x-8, x+8):
                p.box((xx-3, yy, xx+3, yy+11), '#F1BF75', 3)
    p.box((649, 282, 899, 348), TEAL)
    for j in range(6):
        p.line((765+j*3, 293+j*7, 848-j*7, 293+j*7), '#97C9C5', 2)
    for xlo, xhi in ((0,251), (649,899)):
        for j in range(15):
            x = xlo + (j*73)%211
            p.line((x,292+(j*19)%54,min(x+10+j%4*6,xhi),292+(j*19)%54), PAPER, 1)
    p.box((260, 34, 640, 348), PAPER)
    safe = (278, 48, 622, 331)
    p.label(450, 80, '紫金奖   /   中欧影节', 25, TEAL, 'b', 'm', safe)
    p.line((304, 110, 596, 110), TEAL, 1)
    p.label(450, 165, '三集AI短剧', 60, INK, 's', 'm', safe)
    p.label(460, 250, '投哪边？', 77, CORAL, 's', 'm', safe)
    for x in (319, 581):
        p.line((x-21,313,x+21,313), TEAL, 1)
    p.label(450, 313, '一 人 短 剧 厂 牌', 15, TEAL, 'b', 'm', safe)
    return p.save(COVER)


def sheet(num, title, subtitle):
    p = Sheet(1080, 1400, PAPER)
    p.box((0, 0, 1080, 90), INK)
    p.label(55, 45, '一人短剧厂牌    /    投稿指南', 32, PAPER)
    p.label(1025, 45, f'0{num}    /    02', 33, GOLD, 'n', 'r')
    p.label(54, 184, title, 65, INK, 's')
    p.label(57, 275, subtitle, 35, MUTED, 'r')
    if num == 1:
        p.line((56, 335, 1024, 335), INK, 4)
    p.line((56, 1270, 1024, 1270), LINE, 3)
    p.label(56, 1314, '依据  ·  紫金奖官网及征集类表单、中欧影节公告' +
            ('第 2、3 节' if num==1 else '第 1–3、7 节'), 29, MUTED, 'r')
    note = '假设案例，非报名系统截图' if num==1 else '已完成的两集系列，中欧影节可交两集。'
    p.label(56, 1360, '2026.12.26 核对    /    '+note, 29, MUTED, 'r')
    return p


def progress():
    p = sheet(1, '三集在手，先看全剧进度', '以下集数仅为举例，已播作品也能考虑中欧影节。')
    rows = [
        ('全剧 3 集，完结未播', '先看中欧影节', '确认完成日期、AI 参与情况和展映许可。', TEAL),
        ('全剧 12 集，已播选 3 集', '先查紫金奖征集类', '核对首播日期、备案号和正片播出链接。', CORAL),
        ('计划 12 集，只做完 3 集', '先别按成片投', '中欧影节要求已完成，试片先问组委会。', INK),
    ]
    for j, (case, action, tip, color) in enumerate(rows):
        y = 394+302*j
        p.label(56, y, case, 42, INK)
        p.label(1020, y, action, 39, color, 'b', 'r')
        for k in range(1, (3 if j==0 else 12)+1):
            x = 56+(k-1)*81
            active = k in (1, 5, 12) if j==1 else k<=3
            if active or j==1:
                p.box((x, y+61, x+73, y+139), color if active else PALE, 6)
                p.label(x+36, y+99, f'{k:02d}', 37, PAPER if active else MUTED, 'n', 'm')
            else:
                p.box((x,y+61,x+73,y+139),LINE,6)
                p.box((x+3,y+64,x+70,y+136),PAPER,4)
                p.line((x+27,y+100,x+46,y+100),LINE,4)
        if j==0:
            p.line((323,y+60,323,y+140), TEAL, 4)
            p.label(350,y+100,'第 3 集就是大结局', 35,TEAL)
        p.label(56,y+206,tip,39,INK,'r')
        if j<2:
            p.line((56,y+246,1024,y+246), LINE, 2)
    return p.save(FIGS[0])


def comparison():
    p = sheet(2, '紫金奖与中欧影节报送对照', '投 AI 短剧，先核资格与授权，再准备样片和字幕。')
    widths = [(46,209), (209,615), (615,1034)]
    for (lo,hi), head, bg in zip(widths, ['核对项','紫金奖 · 征集类','中欧影节 · AI 微短剧'],[INK,CORAL,TEAL]):
        p.box((lo,330,hi,425),bg)
        p.label((lo+hi)/2,378,head,37,PAPER,'b','m',(lo+4,330,hi-4,425))
    rows = [
        ('作品', ('2026.1.1 起上线','须有备案号'), ('2024.1.1 起完成','未要求先上线')),
        ('AI 参与', ('生成内容占比','原则上不低于 80%'), ('实质参与创作','不设最低比例')),
        ('选集', ('精选 3 至 5 集','样片至少 720P'), ('通常交 3 至 5 集','代表集须完整')),
        ('链接', ('正片播出链接',), ('完整作品观看','或下载链接')),
        ('交付', ('配中文字幕','剧照选填'), ('非英语对白内嵌英文字幕','剧照至少一张')),
        ('许可', ('公益传播、展播、','宣传报道等'), ('全球非商业展映等','正式提交起三年')),
        ('截止', ('2027 年 3 月 31 日','24 时'), ('2027 年 3 月 16 日','北京时间 06:59')),
    ]
    for row, (title, left, right) in enumerate(rows):
        y = 425+118*row
        p.box((46,y,1034,y+118),('#F2F1E8' if row%2==0 else PAPER))
        p.box((46,y,209,y+118),PALE)
        p.label(127,y+59,title,36,INK,'b','m',(47,y,208,y+118))
        for (lo,hi), lines, accent in zip(widths[1:],(left,right),(CORAL,TEAL)):
            for i,line in enumerate(lines):
                mid = y+59+(i-(len(lines)-1)/2)*48
                p.label((lo+hi)/2,mid,line,34 if len(line)==11 else 37,accent if row==6 else INK,
                        'b' if row==6 else 'r','m',(lo+8,y,hi-8,y+118))
        p.line((46,y+117,1034,y+117),LINE,2)
    for x in [209,615]:
        p.line((x,425,x,1251), LINE,2)
    return p.save(FIGS[1])


def draw_all():
    banner = cover()
    figures = [progress(), comparison()]
    proof = Image.new('RGB', (1350,1320), '#E7EAEB')
    proof.paste(banner, (20,20))
    proof.paste(banner.crop((259,0,642,383)), (946,20))
    for j, fig in enumerate(figures):
        proof.paste(fig.resize((648,840), Image.Resampling.LANCZOS), (20+662*j,440))
    proof.save(PROOF)


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def embedded(file):
    return 'data:image/png;base64,' + base64.b64encode(file.read_bytes()).decode('ascii')


def package():
    md = MD.read_text()
    card = (HERE/'229_增量卡.md').read_text()
    title = md.splitlines()[0][2:]
    desc = '三集已经完结，还没上线，能投哪边？紫金奖要填正片播出链接，中欧影节接受私密观看链接。附两家报送条件对照图，含字幕、展映许可和截止时间。'
    main, ref = md.split('## 来源\n')
    boundary = main.rstrip().split('\n')[-1]
    plain = re.sub(r'^# .*?$|^【图 .*?】$', '', main, flags=re.M)
    han = len(re.findall(r'[\u4e00-\u9fff]', plain))
    anchors = re.findall(r'^【图 \d：[^】]+】$', main, re.M)
    refs = re.findall(r'\]\((https://[^)]+)\)', ref)
    assert len(set(refs))==len(refs)==7 and all(x in card for x in refs)
    assert len(anchors)==2 and len(title)<=24 and len(desc)<=120 and len(boundary)<=120
    assert title in card and md.count('内容由AI生成')==1 and md.count('**')<=12
    bad = r'值得注意的是|值得一提的是|事实上|实际上|毫无疑问|众所周知|不难看出|由此可见|综上所述|总而言之|总的来说|换言之|换句话说|在这个.{0,8}时代|随着.{0,12}的发展|让我们|赋能|抓手|闭环|颗粒度|底层逻辑|组合拳|颠覆|引爆|风口|首先|其次|最后|一方面|另一方面'
    assert not re.findall(bad, md), re.findall(bad, md)
    assert not re.search(r'VOLC_SECRET|ARK_API_KEY|access_token|token=|ticket=|uuid=|__biz=', md + card)
    for term in ['正片播出链接', '原则上不低于80%', '按时长算只有50%', '每项5万元',
                 '2024年1月1日', '2026年1月1日', '3月16日早上6时59分', '2027年3月31日24时',
                 '第1、5、12集', '3至5集', '内嵌英文字幕', '正式提交当天', '三年', 'info@eucnff.com',
                 '1000欧元', '私密观看链接', '非商业公开展映', '剧照至少一张']:
        assert term in md, term
    assert all(str(x)+'分钟' in md for x in [3*2,12*2,(12-3)*2])
    html = convert(md)
    captions = ['同样是三个文件，区分完结未播、已播选集和在制未完结。依据紫金奖征集类表单及中欧影节公告第2、3节。',
                '紫金奖AI短剧征集类与中欧影节AI微短剧作品竞赛的资格、材料、授权及截止时间。依据大赛官网、征集类表单和电影节公告第1至3、7节。']
    images = []
    for i, (file, anchor, caption) in enumerate(zip(FIGS, anchors, captions)):
        tag = '<p>'+anchor+'</p>'
        assert html.count(tag)==1
        html = html.replace(tag, f'<figure><img alt="{escape(caption)}" width="1080" height="1400" src="{embedded(file)}"></figure>')
        images.append(dict(order=i+1,anchor=anchor,file=file.name,size=[1080,1400],credit=caption,sha256=digest(file)))
    assert '【图' not in html and html.count('<img ')==2 and html.count('<h2>')==5
    html = html.replace('<h2>来源</h2>','<footer><h2>来源</h2>')+'</footer>'
    style = """
    *{box-sizing:border-box}
    body{margin:0;background:#eff3f2;color:#202a2d;font:17px/1.9 -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB",sans-serif}
    main{width:100%;max-width:730px;margin:auto;padding:34px 34px 60px;background:white;overflow-wrap:anywhere}
    header{margin-bottom:26px} h1{line-height:1.38;font-size:clamp(22px,4vw,29px);margin:0 0 10px}
    small,details{font-size:14px;color:#61767a} small b,summary{color:#186764} summary{cursor:pointer}
    img{max-width:100%;display:block;width:100%;height:auto} header img{margin:19px 0 10px}
    p{margin:0 0 19px;text-align:justify} strong{color:#9e3826}
    h2{color:#133840;font-size:1.23em;line-height:1.48;margin:2em 0 1em;padding-left:12px;border-left:4px solid #bd4b30}
    blockquote{margin:22px 0 28px;border-left:3px solid #1d7470;background:#f0f6f5;padding:16px 21px;color:#15494b}
    figure{margin:28px 0} a{color:#176764;text-underline-offset:.22em;text-decoration-thickness:1px}
    footer{border-top:1px solid #c1d4cf;color:#536669;margin-top:32px;font-size:14px}
    footer h2{margin-top:22px;border:0;padding:0} footer p{text-align:left}
    @media(max-width:500px){main{padding:24px 17px 44px}body{font-size:16.5px}figure{margin:21px -5px}small{font-size:13px}}
    """
    page = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{escape(title)}</title><style>{style}</style></head>
    <body><main><header><h1>{escape(title)}</h1><small><b>一人短剧厂牌</b>　2026年12月26日　稿件预览</small>
    <img src="{embedded(COVER)}" width="900" height="383" alt="三集AI短剧投哪边？紫金奖和中欧影节">
    <details><summary>查看分享摘要</summary>{escape(desc)}</details></header>
    <article>{html}</article></main></body></html>"""
    PREVIEW.write_text(page)
    raw = PREVIEW.read_text()
    assert raw == page
    found = re.findall(r'src="data:image/png;base64,([^"]+)"', raw)
    assert [base64.b64decode(x) for x in found] == [f.read_bytes() for f in [COVER]+FIGS]
    stats = dict(han_characters=han, count_method='含小标题，不含主标题、图锚点及来源节',
                 h2_including_sources=html.count('<h2>'), bold=html.count('<strong>'),
                 title_characters=len(title),description_characters=len(desc),boundary_chars=len(boundary),image_count=len(FIGS))
    info = dict(number=229, title=title, description=desc, prepared_date='2026-12-26',
                status='本地稿，未上传微信、未发表、未定时、未群发',
                article_path='公众号/文章/'+MD.name, article_sha256=digest(MD),
                preview_path='公众号/素材/'+PREVIEW.name, body_stats=stats,
                images=images, cover=dict(file=COVER.name,size=[900,383],square_crop=[259,0,642,383],
                                          sha256=digest(COVER),style='胶片三联画，城市剪影与居中标题'),
                sources=refs, related_post='https://mp.weixin.qq.com/s/xb8LDr4DZ0hUoBPT4HmNWA',
                increment_card='公众号/素材/229_增量卡.md',
                source_notes='核对紫金奖首页与B类表单标注、电影节同源中英法公告及隐私告知。未登录测试表单校验。字幕范围按全剧预留是编辑建议，镜头和片长均为假设。',
                planned_settings=dict(creation_source='含AI生成内容',original=False,
                                     mid_article_ad_count=int(han>=1500 and main.count('## ')>=3),
                                     mid_article_ad_position='第二节末，样片规格和创作说明段落后。未插入本地预览。'),
                local_validation=dict(image_sizes_checked=True,preview_image_bytes_checked=True,
                                      text_bounds_checked=True, ai_phrase_scan_matches=0,
                                      preflight='发前核对微信已发表、草稿、同题冷却、来源现状与平台实际裁切。'))
    # 微信草稿创建后，重新生成预览应保留后台核验和发表记录。
    if META.exists():
        existing = json.loads(META.read_text())
        if existing.get('draft_id') or existing.get('published_at'):
            print(stats, '保留已有微信编辑记录')
            return
    META.write_text(json.dumps(info, ensure_ascii=False, indent=2)+'\n')
    assert json.loads(META.read_text())==info
    print(stats)


if __name__ == '__main__':
    draw_all()
    package()
