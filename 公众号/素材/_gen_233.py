"""第233篇的本地制图与校验。运行 python3 -B 公众号/素材/_gen_233.py。"""
import base64
import json
import re
from html import escape
from pathlib import Path
from PIL import Image
from _gen_230 import Sheet, embedded, digest
from _md2html import convert

HERE = Path(__file__).resolve().parent
MD = HERE.parent / '文章/233_发布版.md'
CARD = HERE / '233_增量卡.md'
FIGS = [HERE / '233_图1_早播和早传_1080.png', HERE / '233_图2_万象计划参赛自查_1080.png']
COVER = HERE / '封面_233_万象计划_900x383.png'
PREVIEW = HERE / '233_图文预览.html'
META = HERE / '233_编辑信息.json'
PROOF = HERE.parents[1] / 'samples/233_封面与配图验收.png'
INK, PLUM, PAPER, GOLD = '#33172C', '#602044', '#FFF9EE', '#FFD060'
RUBY, RED, PINK = '#A21E40', '#DB3650', '#FBE4E1'
SEA, MINT, MUTE = '#00665C', '#D9EFE5', '#674D58'
TIMES = [570, 600, 630]
RED_FRUIT = 600  # 2 月 25 日上午 10 点，按零点起算的分钟数


def clock(time):
    return f'{time//60:02d}:{time%60:02d}'


def cover():
    p = Sheet(900,383,INK)
    for cx, mins, face, accent in [(119,570,GOLD,RUBY),(781,600,PINK,SEA)]:
        for r,c in [(218,'#441D36'),(181,'#55213E'),(144,PLUM),(115,INK),(109,accent),(101,face)]:
            p.circle(cx,190,r,c)
        for x,y in ((0,-86),(0,86),(-86,0),(86,0)):
            p.circle(cx+x,190+y,4,INK)
        p.box((cx-89,143,cx+89,237),INK,10)
        p.label(cx,189,clock(mins),60,face,'n','m')
        for y in [32,351]:
            for x in range(cx-95,cx+96,30):
                p.box((x,y-5,x+11,y+5),'#9E6376',2)
    p.box((312,39,588,90),GOLD,25)
    p.label(450,65,'抖音 AI 剧万象计划',26,INK,'b','m')
    p.label(450,161,'红果先播',76,PAPER,'b','m')
    p.label(450,250,'算首发吗？',67,GOLD,'b','m')
    p.line((323,319,575,319),RED,4)
    p.circle(496,319,9,PAPER)
    p.save(COVER)


def page(n, title, sub):
    p=Sheet(1080,1400,PAPER)
    p.box((0,0,1080,262),INK)
    p.label(54,57,'AI 剧万象计划    /    排期示例' if n==1 else 'AI 剧万象计划    /    交片前核对',31,GOLD)
    p.label(1022,57,f'0{n}   /   02',30,GOLD,'n','r')
    p.label(51,137,title,60,PAPER)
    p.label(55,217,sub,33,PAPER,'r')
    return p


def finish(p,idx):
    p.line((54,1201,1026,1201),'#D2BEB3',2)
    p.label(55,1255,'依据抖音集团短剧版权中心 2026 年 12 月 28 日公告',27,MUTE,'r')
    p.label(1026,1255,'一人短剧厂牌',27,PLUM,'b','r')
    p.save(FIGS[idx])


def schedules():
    p=page(1,'红果早播一天，谁先上传？','假设红果 2 月 27 日开播，另一家 28 日开播。')
    p.label(54,336,'2 月 25 日上传记录',43,INK)
    p.label(1024,336,'只比较上传先后',32,MUTE,'r','r')
    for x,t in [(197,'红果'),(463,'另一家'),(797,'首发时间要求')]:
        p.label(x,430,t,38,PLUM,'b','m')
    for i,other in enumerate(TIMES):
        y=483+164*i
        diff=other-RED_FRUIT
        if diff<0:
            accent,light=RUBY,PINK
            label,reason='不符合',f'红果晚传 {abs(diff)} 分钟'
        elif diff>0:
            accent,light=SEA,MINT
            label,reason='符合',f'红果早传 {diff} 分钟'
        else:
            accent,light='#77480E','#FFEEC3'
            label,reason='待确认','只显示到分钟'
        p.box((48,y,1032,y+148),light,19)
        p.label(197,y+74,clock(RED_FRUIT),62,INK,'n','m')
        p.box((348,y+29,578,y+119),accent,13)
        p.label(463,y+74,clock(other),62,PAPER,'n','m')
        p.label(804,y+46,label,43,accent,'b','m')
        p.label(804,y+103,reason,34,INK,'r','m')
    p.label(54,1012,'都显示 10:00，可能还差几秒。',44,PLUM)
    p.label(54,1086,'按公告字面理解，实际同时上传符合“不晚于”。',36,INK,'r')
    p.label(54,1147,'公告未写明计时精度，同一分钟的记录请向平台核实。',35,INK,'r')
    finish(p,0)


def checklist():
    p=page(2,'万象计划参赛自查单','须在 2026 年 12 月 25 日至 2027 年 2 月 28 日 24 时内上架')
    checks=[
        ('题材','历史文化、志怪神话、科幻想象、悬疑推理、','现实成长、职业众生相，符合其中一类'),
        ('成片','仿真人对话剧或 2D、3D 动画漫剧','总物理时长至少 30 分钟，分辨率至少 1080P'),
        ('新剧','系列剧只报第一季，活动前未在红果上架','旧剧补更、重传或重新上架均无效'),
        ('授权','作品为原创或已取得完整授权，核清素材权利'),
        ('首发','上传时间不晚于全网其他平台'),
        ('上架','通过平台审核验收，期内在红果短剧 App 上架'),
        ('报名','用飞书扫描官方公告中的二维码，提交报名信息'),
    ]
    y=291
    for i,(label,*lines) in enumerate(checks):
        h=135 if len(lines)==2 else 84
        p.box((47,y,1033,y+h),MINT if i%2==0 else '#F4ECDD',14)
        p.box((71,y+28,105,y+62),SEA,6)
        p.box((75,y+32,101,y+58),PAPER,3)
        p.label(127,y+45,label,36,SEA)
        for j,line in enumerate(lines):
            p.label(231,y+45+53*j,line,34,INK,'r',region=(220,y,1016,y+h))
        y+=h+10
    assert y<=1110
    p.label(540,1150,'个人发剧权限、连载首批上架量，另向平台核实。',36,PLUM,'b','m',region=(32,y+10,1048,1192))
    finish(p,1)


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


def package():
    md, card = MD.read_text(), CARD.read_text()
    title = md.splitlines()[0][2:]
    desc = '假设红果早播一天，另一家却早传半小时。这部剧能报万象计划吗？附上传时间对照图和参赛自查单。'
    main, ref = md.split('## 来源\n')
    boundary = main.strip().splitlines()[-1]
    plain = re.sub(r'^# .*?$|^【图 .*?】$', '', main, flags=re.M)
    han = len(re.findall(r'[\u4e00-\u9fff]',plain))
    anchors = re.findall(r'^【图 \d：[^】]+】$',main,re.M)
    refs = re.findall(r'\]\((https://[^)]+)\)', ref)
    assert len(set(refs))==len(refs)==2 and all(link in card for link in refs)
    assert len(anchors)==2 and [a[3] for a in anchors]==['1','2']
    assert title in card and len(title)<=24 and len(desc)<=120 and len(boundary)<=120
    assert md.count('内容由AI生成')==1 and md.count('**')<=12
    assert all(term in md[:200] for term in ('12月28日','抖音集团短剧版权中心','假设'))
    assert all(term in main for term in ('20集','90秒','6集','14集','9分钟','30分钟','半小时',
        '10点半','3月1日','2027年2月28日24时','飞书','红果短剧App','第一季','入围','取高发放'))
    assert 20*90==30*60 and 6*90==9*60 and 20-6==14
    assert [t-RED_FRUIT for t in TIMES] == [-30,0,30]
    assert all(t in main for t in ('按分钟还是按秒', '个人参赛条件',
                                    '给审核和返工留时间','次月发','52万元','50万元','3月15日'))
    assert 950<=han<=1100 and 220<=len(re.findall('[一-龥]',plain.split('## ')[-1]))<=250
    plan = (HERE.parent / '整改计划_2026-10-20.md').read_text()
    bad = next(line for line in plan.splitlines() if line.startswith('值得注意的是|'))
    assert not re.findall(bad+'|首先|其次|最后|一方面|另一方面', md)
    captions = [
        '红果 10 点上传、早播一天。另一家 9 点半上传则红果晚传，10 点半则红果早传。都显示 10 点仍需确认实际时刻。',
        '万象计划参赛自查。核对征集题材、剧种、30 分钟总时长、1080P 及画质、第一季与旧剧限制、作品授权、首发上传顺序、征稿期内在红果完成上架及飞书扫码报名。']
    images = []
    html = convert(md)
    for i, (file,anchor,caption) in enumerate(zip(FIGS,anchors,captions)):
        marker = '<p>'+anchor+'</p>'
        assert html.count(marker)==1
        html=html.replace(marker,f'<figure><img alt="{escape(caption)}" width="1080" height="1400" src="{embedded(file)}"></figure>')
        images.append(dict(order=i+1,anchor=anchor,file=file.name,size=[1080,1400],credit=caption,sha256=digest(file)))
    assert '**' not in html and '【图' not in html and html.count('<img ')==2
    assert html.count('<h2>')==5 and html.count('<strong>')==md.count('**')//2
    html=html.replace('<h2>来源</h2>','<footer><h2>来源</h2>')+'</footer>'
    style="""
    *{box-sizing:border-box}
    body{margin:0;background:#eef1f6;color:#1e2e44;font:17px/1.88 -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB",sans-serif}
    main{max-width:720px;margin:auto;padding:36px 36px 56px;background:white;overflow-wrap:anywhere;line-break:strict}
    header{margin-bottom:1.7em} h1{font-size:clamp(22px,4vw,29px);line-height:1.4;margin:0 0 10px;letter-spacing:.01em}
    h1,h2{text-wrap:balance;color:#33172C} h1 span{display:inline-block}
    small,details{font-size:14px;color:#5c6e68} small b,summary,a,strong{color:#942340}
    summary{cursor:pointer} img{width:100%;display:block;height:auto} header img{margin:20px 0 8px}
    h2{font-size:1.2em;line-height:1.5;padding-left:12px;border-left:4px solid #DB3650;margin:2em 0 .9em}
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
    <body><main><header><h1>{headline}</h1><small><b>一人短剧厂牌</b>　2026年12月30日　稿件预览</small>
    <img src="{embedded(COVER)}" width="900" height="383" alt="抖音 AI 剧万象计划，红果先播算首发吗？">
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
    info=dict(number=233,title=title,description=desc,prepared_date='2026-12-30',
              status='本地备稿，未上传微信、未发表、未定时、未群发',
              draft_id=None,scheduled_at=None,published_at=None,url=None,
              article_path='公众号/文章/'+MD.name,article_sha256=digest(MD),
              preview_path='公众号/素材/'+PREVIEW.name,body_stats=stats,
              images=images,cover=dict(file=COVER.name,size=[900,383],square_crop=[259,0,642,383],
                                       sha256=digest(COVER),style='两边上传时钟，居中方裁保留提问'),
              sources=refs,series_plan='平台规则解读，未排期',increment_card='公众号/素材/'+CARD.name,
              source_notes='已核主办方微信原文和报名图。排期和配音尾款为假设。计时精度、连载首批上架量及个人资格需向平台核实。未做报名测试。',
              planned_settings=dict(creation_source='含AI生成内容',original=False,
                                    mid_article_ad_count=int(han>=1500 and main.count('## ')>=3)),
              local_validation=dict(image_sizes_checked=True,preview_image_bytes_checked=True,
                                    text_bounds_checked=True,blank_bottom_pixels=100,ai_phrase_scan_matches=0,
                                    proof='samples/'+PROOF.name,
                                    preflight='发前另核最新平台说明、时效、48小时同主体、封面居中方裁、两图和AI标识。'))
    META.write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
    assert json.loads(META.read_text())==info
    print(stats)


if __name__ == '__main__':
    if META.exists():
        existing = json.loads(META.read_text())
        if any(existing.get(x) for x in ('draft_id','scheduled_at','published_at','url','published_url')):
            raise RuntimeError('已有微信编辑记录，停止覆盖')
    cover()
    schedules()
    checklist()
    proof()
    package()
