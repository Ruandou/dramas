"""231 本号自制的两季规则对照图、封面与离线预览。python3 -B 公众号/素材/_gen_231.py"""
import base64
import json
import math
import re
from html import escape
from pathlib import Path

from PIL import Image
from _gen_230 import Sheet, points, digest, embedded  # 沿用本号画布、字形和边界校验
from _md2html import convert

HERE = Path(__file__).resolve().parent
MD = HERE.parent / '文章/231_发布版.md'
CARD = HERE / '231_增量卡.md'
FIGS = [HERE / '231_图1_现金与广告金_1080.png', HERE / '231_图2_人均时长与现金分成_1080.png']
COVER = HERE / '封面_231_微信短剧分成_900x383.png'
PREVIEW = HERE / '231_图文预览.html'
META = HERE / '231_编辑信息.json'
PROOF = HERE.parents[1] / 'samples/231_封面与配图验收.png'
INK, GREEN, PAPER, GOLD = '#093630', '#006750', '#FFFCF3', '#FFCC54'
SOFT, LINE, GRAY, RUST = '#D8EDE4', '#BBCEC3', '#415F58', '#9B3717'
WASH, SUN = '#FFF0C0', '#F2AD31'


def rates(season, minutes):
    """金额例子只用普通剧目，百分比按整数存储，先现金、后配赠。"""
    threshold, higher = {'2026Q4': (10, 75), '2027Q1': (15, 70)}[season]
    return (higher, 10) if minutes >= threshold else (50, 0)


def amount(season, minutes, base=10000):
    return tuple(base * x // 100 for x in rates(season, minutes))


def cover():
    p = Sheet(900, 383, GOLD)
    # 只让图形延伸到方裁外，中央保留完整标题。
    for x in range(4, 900, 13):
        if 259 < x < 642:
            continue
        for y in range(5, 383, 13):
            p.circle(x, y, 1.7, '#EBAD28')
    # 左侧秒表。12 分钟在一小时刻度上的位置为 72 度。
    x, y = 102, 214
    for dx, dy, col in [(7, 10, '#CF8322'), (0, 0, INK)]:
        p.box((x-13+dx, 54+dy, x+13+dx, 103+dy), col, 4)
        p.box((x-33+dx, 38+dy, x+33+dx, 66+dy), col, 7)
        p.circle(x+dx, y+dy, 130, col)
    p.poly((172,114,196,86,223,110,197,139), INK)
    p.line((198,96,214,110), '#74C6A6', 7)
    for z in range(81, 129, 9):
        p.box((z, 44, z+3, 59), '#75BE9E')
    p.circle(x, y, 118, '#54B699')
    p.circle(x, y, 110, INK)
    p.circle(x, y, 106, PAPER)
    p.d.pieslice(points((x-106,y-106,x+106,y+106)), -90, -18, fill='#F47C4B')
    def tip(n, r):
        theta = n * math.pi / 30
        return x+r*math.sin(theta), y-r*math.cos(theta)
    for n in range(60):
        p.line((*tip(n, 97), *tip(n, 81 if n%5==0 else 90)), INK, 4 if n%5==0 else 2)
    p.line((*tip(42, 20), *tip(12, 84)), INK, 8)
    p.circle(x, y, 16, INK)
    p.circle(x, y, 7, GOLD)
    p.poly((89,245,89,282,119,263), GREEN)
    # 右侧计算器。不使用平台标志或模拟后台。
    p.box((681, 61, 895, 347), '#CC8320', 28)
    p.box((673, 51, 887, 337), INK, 28)
    p.box((679, 57, 881, 324), GREEN, 23)
    p.box((692, 73, 868, 153), INK, 12)
    p.box((697, 78, 863, 147), SOFT, 9)
    p.label(845, 113, '￥', 54, INK, 'b', 'r')
    for x in range(712, 785, 17):
        p.box((x, 128, x+10, 132), INK, 1)
    for j in range(3):
        for i in range(3):
            x, y = 719+i*61, 185+j*51
            col = GOLD if i==2 else PAPER
            p.box((x-24, y-18, x+24, y+22), INK, 10)
            p.box((x-24, y-19, x+24, y+16), col, 8)
            if i==2:
                if j==2:
                    for dy in (-6,3):
                        p.line((x-11,y+dy,x+11,y+dy),INK,4)
                else:
                    p.line((x-10,y-1,x+10,y-1),INK,4)
                    if j==0:
                        p.line((x,y-11,x,y+9),INK,4)
            else:
                p.circle(x,y-1,4,GREEN)
    safe = (278, 18, 622, 361)
    p.label(450, 73, '微信·绿泡泡短剧', 41, INK, 'b', 'm', safe)
    p.box((277, 123, 623, 242), INK, 18)
    p.label(450, 182, '人均12分钟', 60, PAPER, 'b', 'm', safe)
    p.label(458, 303, '分成差多少？', 53, INK, 'b', 'm', safe)
    return p.save(COVER)


def heading(title, subtitle, tag):
    p = Sheet(1080, 1400, PAPER)
    p.box((0,0,1080,17),GREEN)
    p.label(64,87,'一人短剧厂牌',34,GREEN)
    p.line((300,67,300,108),LINE,3)
    p.label(330,87,'绿泡泡短剧联合发行',34,GRAY,'r')
    p.box((785,51,1016,123),INK,36)
    p.label(901,87,tag,34,PAPER,'b','m')
    p.label(60,211,title,65,INK,'b','l',(52,138,1027,276))
    p.label(64,303,subtitle,37,GRAY,'r','l',(54,257,1025,360))
    p.line((64,364,1016,364),LINE,3)
    return p


def source(p):
    p.label(64,1274,'据流媒体网10月12日、新浪科技12月25日所附规则图绘制。',30,GRAY,'r')


def split_income():
    p = heading('人均看12分钟，现金差多少？','两部普通剧都按1万元基数估算，不含专项激励。','预算举例')
    p.box((66,410,98,442), GREEN,5)
    p.label(118,426,'现金分成',36)
    p.box((331,410,363,442), GOLD,5)
    p.label(383,426,'广告金配赠',36)
    p.label(1014,426,'整条代表1万元',33,GRAY,'r','r')
    # 两季使用相同刻度，浅色部分只表示刻度余量。
    for i, (name, period) in enumerate([('2026Q4','2026年12月'),('2027Q1','2027年1月')]):
        y = 536+266*i
        cash, credit = amount(name,12)
        a, b = rates(name,12)
        p.label(64,y,period,42)
        p.label(1015,y,f'现金{a}% ＋ 广告金{b}%',37,GRAY,'r','r')
        p.box((65,y+52,1015,y+145),'#E1E7E0')
        right = 65+cash*.095
        p.box((65,y+52,right,y+145),GREEN)
        if credit:
            p.box((right,y+52,right+credit*.095,y+145),GOLD)
        p.label(89,y+98,'现金 '+str(cash)+' 元',45,PAPER)
        p.label(1015,y+192,f'广告金 {credit} 元',36,INK,'b','r')
        if credit:
            p.line((right+47.5,y+145,right+47.5,y+159),INK,3)
    p.box((63,1054,1017,1217),INK,22)
    p.label(103,1135,'现金少',40,PAPER)
    p.label(244,1130,'2500',76,GOLD,'n')
    p.label(411,1135,'元',39,PAPER)
    p.line((528,1093,528,1178),'#69968B',3)
    p.label(576,1135,'广告金少',40,PAPER)
    p.label(757,1130,'1000',76,GOLD,'n')
    p.label(924,1135,'元',39,PAPER)
    source(p)
    return p.save(FIGS[0])


def rate_table():
    p = heading('满10分钟，未满15分钟','这个区间的普通剧目，现金分成比例相差最大。','现金分成')
    xs = [229,512,706,916]
    for x, txt in zip(xs, ['剧目人均','2026年','2027年','现金比例']):
        p.label(x,431,txt,35,GRAY,'b','m')
    for x, txt in zip(xs, ['播放时长','10/16–12/31','1/1–3/31','相差']):
        p.label(x,480,txt,35,GRAY,'n' if '/' in txt else 'b','m',(x-96,445,x+96,520))
    for i, (sample, labels) in enumerate([(8,['不足10分钟']), (12,['满10分钟','未满15分钟']), (16,['15分钟及以上'])]):
        y=610+164*i
        old, new = [rates(code, sample)[0] for code in ('2026Q4','2027Q1')]
        fg = RUST if i==1 else INK
        p.box((54,y-74,1026,y+74),WASH if i==1 else '#E8F2EB',12)
        if i==1:
            p.box((54,y-74,65,y+74),SUN,6)
        for j,txt in enumerate(labels):
            p.label(xs[0],y+(j-(len(labels)-1)/2)*56,txt,40,fg,'b','m',(68,y-70,388,y+70))
        for x, val in zip(xs[1:3], (old,new)):
            p.label(x,y,f'{val}%',56,fg,'b','m')
        p.line((811,y-47,811,y+47),'#D2A849' if i==1 else LINE,3)
        p.label(xs[3],y-21,str(old-new),62,fg,'n','m')
        p.label(xs[3],y+35,'个百分点',30,fg,'r','m')
    p.label(64,1084,'只比较现金分成，广告金另算。',38,GREEN)
    p.label(64,1147,'假设均满足联合发行条件，未入选优质新剧，',35,GRAY,'r')
    p.label(64,1200,'也未叠加公众号小说改编专项。',35,GRAY,'r')
    source(p)
    return p.save(FIGS[1])


def proof():
    with Image.open(COVER) as banner:
        sheet = Image.new('RGB',(1350,1320),'#DFE7E4')
        square = banner.crop((259,0,642,383))
        sheet.paste(banner,(20,20))
        sheet.paste(square,(946,20))
    for i, file in enumerate(FIGS):
        with Image.open(file) as fig:
            assert fig.size == (1080,1400)
            assert fig.crop((0,1300,1080,1400)).getcolors(1) is not None
            sheet.paste(fig.resize((648,840),Image.Resampling.LANCZOS),(20+662*i,440))
    PROOF.parent.mkdir(exist_ok=True)
    sheet.save(PROOF)
    with Image.open(PROOF) as test:
        assert test.tobytes()==sheet.tobytes()
        assert test.crop((946,20,1329,403)).tobytes()==square.tobytes()


def verify_numbers(md, card):
    # 图表使用同一个分档函数。等号、上下界和两季差值独立验算。
    for t, before, after in [(8,(50,0),(50,0)), (9.99,(50,0),(50,0)),
                             (10,(75,10),(50,0)), (12,(75,10),(50,0)),
                             (14.99,(75,10),(50,0)), (15,(75,10),(70,10)),
                             (16,(75,10),(70,10))]:
        assert (rates('2026Q4',t),rates('2027Q1',t)) == (before,after)
    p, q = amount('2026Q4',12), amount('2027Q1',12)
    assert p==(7500,1000) and q==(5000,0)
    assert (p[0]-q[0],p[1]-q[1]) == (2500,1000)
    assert amount('2027Q1',15)==(7000,1000) and p[0]-amount('2027Q1',15)[0]==500
    assert sum(rates('2026Q4',12))-sum(rates('2027Q1',12))==35
    assert amount('2027Q1',12,15000)[0] == p[0] and 15000/10000==1.5
    first,second=(amount(code,16,60000)[0] for code in ('2026Q4','2027Q1'))
    assert (first,second)==(45000,42000) and first-second==3000
    assert first-second-(p[0]-q[0])==500
    assert 90+10+5==105
    for text in ['普通剧目', '现金分成就多算了2500元', '满10分钟、还没到15分钟',
                 '25个百分点', '综合激励从85%降到50%', '7500元 ÷ 50% ＝ 15000元',
                 '7000元现金和1000元广告金', '跨年在播剧目的结算办法', '已经包含激励的广告变现收入',
                 '腾讯营销平台', '短剧内容合作计划', '2027年1月1日至3月31日',
                 '分成基数是6万元','45000元','42000元','旧表却高估了3000元','高估额＝分成基数×（旧比例－新比例）',
                 '95%现金和10%广告金','从当天起享受7天激励','上限为50万元']:
        assert text in md, text
    assert all(s in card for s in ('7500 ÷ 50% = 15000','7500 − 5000 = 2500','45000 − 42000 = 3000'))


def package():
    md = MD.read_text()
    card = CARD.read_text()
    verify_numbers(md,card)
    title = md.splitlines()[0][2:]
    desc = '2027年一季度，绿泡泡短剧联合发行的普通剧目要拿较高一档分成，人均播放须满15分钟。假设基数都是1万元，人均看12分钟，现金分成比上季少2500元。'
    main, ref = md.split('## 来源\n')
    boundary = main.strip().splitlines()[-1]
    plain = re.sub(r'^# .*?$|^【图 .*?】$', '', main, flags=re.M)
    han = len(re.findall(r'[\u4e00-\u9fff]',plain))
    anchors = re.findall(r'^【图 \d：[^】]+】$',main,re.M)
    refs = re.findall(r'\]\((https://[^)]+)\)', ref)
    old = json.loads((HERE/'179_编辑信息.json').read_text())['url']
    assert main.count(old)==1 and old in card
    assert len(set(refs))==len(refs)==4 and all(link in card for link in refs)
    assert len(anchors)==2 and [a[3] for a in anchors]==['1','2']
    assert title in card and len(title)<=24 and len(desc)<=120 and len(boundary)<=120
    assert md.count('内容由AI生成')==1 and md.count('**')<=12
    assert all(term in md[:200] for term in ('12月25日','新浪科技','普通剧目','2500元'))
    bad = r'值得注意的是|值得一提的是|事实上|实际上|毫无疑问|众所周知|不难看出|由此可见|综上所述|总而言之|总的来说|换言之|换句话说|在这个.{0,8}时代|随着.{0,12}的发展|让我们|赋能|抓手|闭环|颗粒度|底层逻辑|组合拳|颠覆|引爆|风口|首先|其次|最后|一方面|另一方面'
    assert not re.findall(bad, md),re.findall(bad,md)
    assert not re.search(r'VOLC_SECRET|ARK_API_KEY|access_token|token=|ticket=|uuid=|__biz=',md+card)
    captions = [
        '绿泡泡联合发行普通剧目，人均播放12分钟，分成基数均按1万元假设。2026年12月现金7500元、广告金1000元，2027年1月现金5000元、广告金0元。',
        '普通剧目人均不足10分钟，两季现金分成均为50%。满10分钟未满15分钟，从75%到50%。达到15分钟，从75%到70%。']
    images = []
    html = convert(md)
    for i, (file,anchor,caption) in enumerate(zip(FIGS,anchors,captions)):
        marker = '<p>'+anchor+'</p>'
        assert html.count(marker)==1
        html=html.replace(marker,f'<figure><img alt="{escape(caption)}" width="1080" height="1400" src="{embedded(file)}"></figure>')
        images.append(dict(order=i+1,anchor=anchor,file=file.name,size=[1080,1400],credit=caption,sha256=digest(file)))
    assert '**' not in html and '【图' not in html and html.count('<img ')==2
    assert html.count('<h2>')==4 and html.count('<strong>')==6
    html=html.replace('<h2>来源</h2>','<footer><h2>来源</h2>')+'</footer>'
    style="""
    *{box-sizing:border-box}
    body{margin:0;background:#edf2ee;color:#1e322e;font:17px/1.88 -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB",sans-serif}
    main{max-width:720px;margin:auto;padding:36px 36px 56px;background:white;overflow-wrap:anywhere;line-break:strict}
    header{margin-bottom:1.7em} h1{font-size:clamp(22px,4vw,29px);line-height:1.4;margin:0 0 10px;letter-spacing:.01em}
    h1,h2{text-wrap:balance;color:#093630} h1 span{display:inline-block}
    small,details{font-size:14px;color:#5c6e68} small b,summary,a,strong{color:#006750}
    summary{cursor:pointer} img{width:100%;display:block;height:auto} header img{margin:20px 0 8px}
    h2{font-size:1.2em;line-height:1.5;padding-left:12px;border-left:4px solid #ffbe34;margin:2em 0 .9em}
    p{margin:0 0 1.08em;text-align:justify} a{text-underline-offset:.23em;text-decoration-thickness:1px}
    figure{margin:26px 0} footer{margin-top:32px;border-top:1px solid #bdcec6;font-size:14px;color:#495f59}
    footer h2{border:0;margin:19px 0 10px;padding:0} footer p{text-align:left}
    @media(max-width:500px){main{padding:24px 17px 44px}body{font-size:16.5px}figure{margin:22px -5px}small{font-size:13px}}
    """
    first,second = title.split('，',1)
    headline = f'<span>{escape(first)}，</span><span>{escape(second)}</span>'
    page = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{escape(title)}</title><style>{style}</style></head>
    <body><main><header><h1>{headline}</h1><small><b>一人短剧厂牌</b>　2026年12月27日　稿件预览</small>
    <img src="{embedded(COVER)}" width="900" height="383" alt="微信“绿泡泡短剧”，人均12分钟，分成差多少？">
    <details><summary>查看分享摘要</summary>{escape(desc)}</details></header>
    <article>{html}</article></main></body></html>"""
    PREVIEW.write_text(page)
    raw=PREVIEW.read_text()
    assert raw==page
    found=re.findall(r'src="data:image/png;base64,([^"]+)"',raw)
    assert [base64.b64decode(x) for x in found]==[f.read_bytes() for f in [COVER]+FIGS]
    stats=dict(han_characters=han,count_method='含小标题，不含主标题、图锚点及来源节',
               h2_including_sources=html.count('<h2>'),bold=html.count('<strong>'),
               title_characters=len(title),description_characters=len(desc),boundary_chars=len(boundary),image_count=len(FIGS))
    info=dict(number=231,title=title,description=desc,prepared_date='2026-12-27',
              status='本地备稿，未上传微信、未发表、未定时、未群发',
              draft_id=None,scheduled_at=None,published_at=None,url=None,
              article_path='公众号/文章/'+MD.name,article_sha256=digest(MD),
              preview_path='公众号/素材/'+PREVIEW.name,body_stats=stats,
              images=images,cover=dict(file=COVER.name,size=[900,383],square_crop=[259,0,642,383],
                                       sha256=digest(COVER),style='秒表与计算器，标题居中，金黄底深绿色字'),
              sources=refs,related_post=old,increment_card='公众号/素材/'+CARD.name,
              source_notes='已核对两季媒体刊载的激励规则图，未直接取得微信原帖。跨期结算细则未见。仅比较假设普通剧目，不叠加专项。金额为示例。',
              planned_settings=dict(creation_source='含AI生成内容',original=False,
                                    mid_article_ad_count=int(han>=1500 and main.count('## ')>=3)),
              local_validation=dict(image_sizes_checked=True,preview_image_bytes_checked=True,
                                    text_bounds_checked=True,blank_bottom_pixels=100,ai_phrase_scan_matches=0,
                                    proof='samples/'+PROOF.name,
                                    preflight='发前另核最新平台说明、时效、48小时同主体、封面居中方裁、两图和AI标识。'))
    if META.exists():
        existing=json.loads(META.read_text())
        if any(existing.get(x) for x in ('draft_id','scheduled_at','published_at','url')):
            print(stats,'保留已有微信编辑记录')
            return
    META.write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
    assert json.loads(META.read_text())==info
    print(stats)


if __name__=='__main__':
    cover()
    split_income()
    rate_table()
    proof()
    package()
