"""230 自制示意图、横封面、单文件预览。运行 python3 公众号/素材/_gen_230.py。"""
import base64
import json
import re
from functools import lru_cache
from hashlib import sha256
from html import escape
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from _md2html import convert

HERE = Path(__file__).resolve().parent
MD = HERE.parent / '文章/230_发布版.md'
FIGS = [HERE / '230_图1_上架数与上传额度_1080.png', HERE / '230_图2_发行方的六部排期_1080.png']
COVER = HERE / '封面_230_AI短剧上传限额_900x383.png'
PREVIEW = HERE / '230_图文预览.html'
META = HERE / '230_编辑信息.json'
PROOF = HERE.parents[1] / 'samples/230_封面与配图验收.png'
INK, BLUE, GOLD, PAPER = '#12274C', '#2451AD', '#FFBF43', '#FCFAF5'
LIGHT, MUTED, RULE, WARM = '#E8EFFB', '#415574', '#BCCCE2', '#AC411C'
S = 2


@lru_cache(None)
def font(size, style):
    face, i = {'r': ('Hiragino Sans GB.ttc', 0), 'b': ('Hiragino Sans GB.ttc', 2),
               's': ('Supplemental/Songti.ttc', 0), 'n': ('Supplemental/DIN Alternate Bold.ttf', 0)}[style]
    return ImageFont.truetype('/System/Library/Fonts/' + face, size*S, index=i)


def points(coords):
    return tuple(round(x*S) for x in coords)


@lru_cache(None)
def supported(char, style):
    f = font(37, style)
    return bytes(f.getmask(char)) != bytes(f.getmask('\uffff'))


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
        missing = [ch for ch in txt if not ch.isspace() and not supported(ch, style)]
        assert not missing, (txt, missing)
        f = font(size, style)
        a, b, c, d = self.d.textbbox((0, 0), txt, font=f)
        x0 = x*S - (c-a)*{'l': 0, 'm': .5, 'r': 1}[pos]
        y0 = y*S - (d-b)*.5
        l, t, r, bottom = region or (0, 0, self.w, self.h)
        if self.h == 1400:
            bottom = min(bottom, 1300)  # 底部留给微信水印
        assert x0 >= S*l and y0 >= S*t and x0+c-a <= S*r and y0+d-b <= S*bottom, (txt, x0/S, (x0+c-a)/S)
        self.d.text((round(x0-a), round(y0-b)), txt, font=f, fill=color)

    def save(self, file):
        img = self.i.resize((self.w, self.h), Image.Resampling.LANCZOS)
        img.save(file, optimize=True)
        with Image.open(file) as check:
            assert check.size == (self.w, self.h) and check.tobytes() == img.tobytes()
        return img


def tick(p, x, y, size, color, width):
    p.line((x-size, y, x-size*.24, y+size*.72, x+size, y-size*.72),color,width)


def cover():
    p = Sheet(900,383,INK)
    # 左侧是待上传的片子，右侧是排期本，横版两端不放必读文字。
    for x in (68,832):
        for r,col in [(243,'#162E59'),(191,'#193666'),(143,'#1B3E78')]:
            p.circle(x,191,r,col)
    for x in (26, 77, 813, 864):
        for y in (32,58,325,351):
            p.circle(x,y,2.3,'#7694C5')
    for x,y in [(46,99),(207,61),(707,329),(855,83)]:
        p.line((x-7,y,x+7,y),GOLD,3)
        p.line((x,y-7,x,y+7),GOLD,3)
    # 叠放的胶片
    p.box((93,80,218,253),'#729FF0',12)
    p.box((76,97,204,267),INK,13)
    p.box((77,100,201,264),'#B8D8FF',11)
    p.box((50,116,185,293),INK,13)
    p.box((54,120,181,288),PAPER,10)
    for x in (60,165):
        for y in range(131,279,21):
            p.box((x,y,x+10,y+11),INK,2)
    p.box((76,129,159,232),BLUE,4)
    p.poly((103,157,103,202,136,179),PAPER)
    p.box((76,239,159,280),BLUE,3)
    p.circle(187,253,54,INK)
    p.circle(187,253,49,GOLD)
    p.poly((187,220,159,248,174,248,174,263,200,263,200,248,215,248),INK)
    p.box((162,270,212,276),INK,2)
    # 活页日历
    p.box((674,118,855,292),'#0B1C39',19)
    p.box((669,106,850,282),'#88ADE6',17)
    p.box((669,98,850,272),PAPER,17)
    p.box((669,98,850,148),GOLD,17)
    p.box((669,122,850,148),GOLD)
    for x in (711,808):
        p.circle(x,117,11,INK)
        p.box((x-6,81,x+6,119),PAPER,6)
    for j in range(2):
        for k in range(3):
            x,y=712+47*k,186+46*j
            p.box((x-18,y-18,x+18,y+18),[BLUE,BLUE,'#B1CBF2','#B1CBF2','#B1CBF2',GOLD][3*j+k],6)
            if j==0 and k<2:
                tick(p,x,y,10,PAPER,4)
            elif j*k==2:
                p.line((x-9,y,x+9,y),INK,4)
                p.line((x,y-9,x,y+9),INK,4)
            else:
                p.circle(x,y,5,BLUE)
    safe = (278,18,622,360)
    p.label(450,69,'抖音集团AI短剧',43,PAPER,'b','m',safe)
    p.label(450,174,'上传限额',79,GOLD,'b','m',safe)
    p.label(457,270,'怎么算？',72,PAPER,'b','m',safe)
    p.poly((323,329,392,321,518,318,578,321,478,324,347,334),GOLD)
    return p.save(COVER)


def heading(p, title, sub, kind):
    p.box((0,0,1080,14),BLUE)
    p.label(65,88,'一人短剧厂牌',33,BLUE)
    p.line((302,66,302,110),RULE,3)
    p.label(330,87,'抖音集团AI短剧上传限额',33,MUTED,'r','l',(326,52,774,124))
    p.box((786,53,1016,123),INK,35)
    p.label(901,88,kind,34,PAPER,'b','m')
    p.label(62,216,title,67,INK)
    p.label(66,314,sub,37,MUTED,'r')
    p.line((66,383,1014,383),RULE,3)


def quota():
    p = Sheet(1080,1400,PAPER)
    heading(p,'从上架的10部算起','假设账号已纳入治理，上月共上传12部新剧。','假设算例')
    # 两排同位置表示同一部作品。第一排按状态，第二排只在上架的剧里扣除。
    def row(y, colors):
        for i,col in enumerate(colors):
            x=66+i*80
            p.box((x,y,x+65,y+90),col,8)
            if col == LIGHT:
                p.circle(x+32.5,y+45,21,MUTED)
                p.circle(x+32.5,y+45,17,LIGHT)
                p.line((x+32,y+33,x+32,y+45,x+41,y+50),MUTED,4)
            elif col == GOLD:
                p.line((x+18,y+45,x+47,y+45),INK,6)
            else:
                p.poly((x+22,y+29,x+22,y+61,x+47,y+45),PAPER)

    def group(first, last, y, text, color, size=36):
        x1, x2 = 66+80*first, 131+80*last
        p.line((x1,y,x1,y+14,x2,y+14,x2,y),color,3)
        p.label((x1+x2)/2,y+61,text,size,color,'b','m',(x1-6,y,x2+6,y+98))

    p.label(65,448,'上月结束时',44)
    row(505,[BLUE]*10+[LIGHT]*2)
    group(0,9,614,'10部已上架',BLUE)
    group(10,11,614,'2部待审',MUTED,34)
    p.label(65,783,'在这10部里扣除严重同质化的剧',43)
    row(841,[BLUE]*6+[GOLD]*4)
    group(0,5,950,'剩下6部',BLUE)
    group(6,9,950,'扣除4部',WARM)
    p.box((62,1078,1018,1236),INK,21)
    p.label(540,1157,'当月上传上限　10 － 4 ＝ 6 部',52,PAPER,'b','m')
    p.label(66,1280,'据12月26日第一财经、新浪科技报道。示例数字不代表判定门槛。',28,MUTED,'r')
    return p.save(FIGS[0])


def scheduling():
    p = Sheet(1080,1400,PAPER)
    heading(p,'你的3部新剧能排几部？','假设受限账号本月总额度6部，原有排期不变。','排期举例')
    # 一张票一部剧。蓝色为已用，浅蓝和黄色均未扣量。
    for k in range(6):
        y=425+105*k
        bg,fg,txt,state = (BLUE,PAPER,'本月上传并计入额度','已用') if k<2 else (
            (LIGHT,INK,'已答应其他工作室','未上传') if k<5 else (GOLD,INK,'可安排给你','待定剧名'))
        p.box((66,y,1014,y+91),bg,12)
        p.circle(66,y+45,10,PAPER)
        p.circle(1014,y+45,10,PAPER)
        p.label(148,y+44,f'0{k+1}',43,fg,'n','m')
        for j in range(14,82,15):
            p.line((222,y+j,222,y+j+7),fg,2)
        p.label(263,y+45,txt,41,fg)
        p.label(962,y+45,state,36,fg,'r','r')
    p.label(69,1110,'账号可用',36,MUTED)
    p.label(66,1183,'6 － 2 ＝ 4 部',53,BLUE)
    p.line((531,1090,531,1216),RULE,3)
    p.label(591,1110,'还能排给你',36,MUTED)
    p.label(589,1183,'4 － 3 ＝ 1 部',53,WARM)
    p.label(66,1280,'本号假设。答应其他工作室的3部只记在发行方的排期表上。',30,MUTED,'r')
    return p.save(FIGS[1])


def draw_all():
    banner = cover()
    figures = [quota(), scheduling()]
    proof = Image.new('RGB', (1350,1320), '#E0E5EF')
    square = banner.crop((259,0,642,383))
    proof.paste(banner, (20,20))
    proof.paste(square, (946,20))
    for j, fig in enumerate(figures):
        proof.paste(fig.resize((648,840), Image.Resampling.LANCZOS), (20+662*j,440))
        # 末 100 像素整行空白，微信添加水印后也不影响数字和图注。
        assert fig.crop((0,1300,1080,1400)).getcolors(1) is not None
    PROOF.parent.mkdir(parents=True, exist_ok=True)
    proof.save(PROOF)
    with Image.open(PROOF) as check:
        assert check.tobytes() == proof.tobytes()
        assert check.crop((946,20,1329,403)).tobytes() == square.tobytes()


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def embedded(file):
    return 'data:image/png;base64,' + base64.b64encode(file.read_bytes()).decode('ascii')


def package():
    md = MD.read_text()
    card = (HERE/'230_增量卡.md').read_text()
    title = md.splitlines()[0][2:]
    desc = '假设上月上传12部、上架10部，从哪个数算起？12月28日首批站内信将发给严重同质化内容集中的账号。两张图算清上传额度和发行排期。'
    main, ref = md.split('## 来源\n')
    boundary = main.rstrip().split('\n')[-1]
    plain = re.sub(r'^# .*?$|^【图 .*?】$', '', main, flags=re.M)
    han = len(re.findall(r'[\u4e00-\u9fff]', plain))
    anchors = re.findall(r'^【图 \d：[^】]+】$', main, re.M)
    refs = re.findall(r'\]\((https://[^)]+)\)', ref)
    assert len(set(refs))==len(refs)==2 and all(x in card for x in refs)
    assert len(anchors)==2 and len(title)<=24 and len(desc)<=120 and len(boundary)<=120
    assert title in card and md.count('内容由AI生成')==1 and md.count('**')<=12
    bad = r'值得注意的是|值得一提的是|事实上|实际上|毫无疑问|众所周知|不难看出|由此可见|综上所述|总而言之|总的来说|换言之|换句话说|在这个.{0,8}时代|随着.{0,12}的发展|让我们|赋能|抓手|闭环|颗粒度|底层逻辑|组合拳|颠覆|引爆|风口|首先|其次|最后|一方面|另一方面'
    assert not re.findall(bad, md), re.findall(bad, md)
    assert not re.search(r'VOLC_SECRET|ARK_API_KEY|access_token|token=|ticket=|uuid=|__biz=', md + card)
    assert '12月26日' in md[:200] and '12月28日' in md[:200]
    assert [x[3] for x in anchors] == ['1','2']
    assert '部分账号' in title and '严重同质化内容集中的账号' in desc
    for term in ['严重同质化内容集中的账号', '关联主体的关联账号', '原则上', '未取得公告全文或具体账号的站内信',
                 '上月上架剧数', '首批站内信将于12月28日发出', '10减4', '账号还能传4部，发行只能给你排1部',
                 '另外两部剧', '改到下个月上传', '不能当作触发限额的门槛', 'https://www.yicai.com/news/103508027.html']:
        assert term in md, term
    # 用增量卡中的各步核对正文结论，避免编辑后两侧数字不一致。
    steps = [tuple(map(int, row)) for row in re.findall(r'(\d+) − (\d+) = (\d+)', card)]
    assert len(steps) == 3 and all(a-b == c for a,b,c in steps)
    assert [out for a,b,out in steps] == [6,4,1]
    assert steps[1][0] == steps[0][2] and steps[2][0] == steps[1][2]
    old = json.loads((HERE/'189_编辑信息.json').read_text())['url']
    assert old in card and main.count(old) == 1
    html = convert(md)
    captions = ['示例账号上月上传12部，上架10部，其中4部严重同质化，当月新剧上传额度为6部。依据第一财经与新浪科技12月26日报道的公式自制。',
                '假设6部总额中已用2部，剩4部可用。发行方另答应给其他项目3部，排期不变时，还能安排1部。由本号举例。']
    images = []
    for i, (file, anchor, caption) in enumerate(zip(FIGS, anchors, captions)):
        tag = '<p>'+anchor+'</p>'
        assert html.count(tag)==1
        html = html.replace(tag, f'<figure><img alt="{escape(caption)}" width="1080" height="1400" src="{embedded(file)}"></figure>')
        images.append(dict(order=i+1,anchor=anchor,file=file.name,size=[1080,1400],credit=caption,sha256=digest(file)))
    assert '**' not in html and '【图' not in html and html.count('<img ')==2 and html.count('<h2>')==5
    html = html.replace('<h2>来源</h2>','<footer><h2>来源</h2>')+'</footer>'
    style = """
    *{box-sizing:border-box}
    body{margin:0;background:#ebeff5;color:#162440;font:17px/1.9 -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB",sans-serif}
    main{width:100%;max-width:730px;margin:auto;padding:34px 34px 60px;background:white;overflow-wrap:anywhere}
    header{margin-bottom:26px} h1{line-height:1.38;font-size:clamp(22px,4vw,29px);margin:0 0 10px}
    h1,h2{line-break:strict} h1{text-wrap:balance}
    small,details{font-size:14px;color:#596780} small b,summary{color:#23509f} summary{cursor:pointer}
    img{max-width:100%;display:block;width:100%;height:auto} header img{margin:19px 0 10px}
    p{margin:0 0 19px;text-align:justify} strong{color:#164293}
    h2{color:#12274c;font-size:1.23em;line-height:1.48;margin:2em 0 1em;padding-left:12px;border-left:4px solid #ffb735}
    blockquote{margin:22px 0 28px;border-left:3px solid #2a50a0;background:#eef3fd;padding:16px 21px;color:#1b3763}
    figure{margin:28px 0} a{color:#23509f;text-underline-offset:.22em;text-decoration-thickness:1px}
    footer{border-top:1px solid #c1ccdf;color:#495972;margin-top:32px;font-size:14px}
    footer h2{margin-top:22px;border:0;padding:0} footer p{text-align:left}
    @media(max-width:500px){main{padding:24px 17px 44px}body{font-size:16.5px}figure{margin:21px -5px}small{font-size:13px}}
    """
    headline = escape(title)
    page = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{escape(title)}</title><style>{style}</style></head>
    <body><main><header><h1>{headline}</h1><small><b>一人短剧厂牌</b>　2026年12月26日　稿件预览</small>
    <img src="{embedded(COVER)}" width="900" height="383" alt="抖音集团AI短剧上传限额怎么算？">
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
    info = dict(number=230, title=title, description=desc, prepared_date='2026-12-26',
                status='本地备稿，未上传微信、未发表、未定时、未群发',
                article_path='公众号/文章/'+MD.name, article_sha256=digest(MD),
                preview_path='公众号/素材/'+PREVIEW.name, body_stats=stats,
                images=images, cover=dict(file=COVER.name,size=[900,383],square_crop=[259,0,642,383],
                                          sha256=digest(COVER),style='胶片上传与发行排期，主标题居中'),
                sources=refs, related_post=old, increment_card='公众号/素材/230_增量卡.md',
                source_notes='第一财经和新浪科技分别报道同一份公告。所附截图只有开头，未见完整公告原页或个案站内信。首批通知日期和额度公式据媒体转述。剧目、数量、排期为假设。',
                planned_settings=dict(creation_source='含AI生成内容',original=False,
                                     mid_article_ad_count=int(han>=1500 and main.count('## ')>=3)),
                local_validation=dict(image_sizes_checked=True,preview_image_bytes_checked=True,
                                      text_bounds_checked=True, blank_bottom_pixels=100,ai_phrase_scan_matches=0,
                                      proof='samples/'+PROOF.name,
                                      preflight='按228同集团留48小时，12月27日18:39后再评估。发前复核同题、站内信或规则更新、日期措辞、实际裁切及水印。'))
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
