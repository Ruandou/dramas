"""232 · 本地生成封面、配图、验收页和离线预览。python3 -B 公众号/素材/_gen_232.py"""
import base64
import json
import re
from html import escape
from pathlib import Path

from PIL import Image
from _gen_230 import Sheet, digest, embedded
from _md2html import convert

HERE = Path(__file__).resolve().parent
MD = HERE.parent / '文章/232_发布版.md'
CARD = HERE / '232_增量卡.md'
FIGS = [HERE / '232_图1_短剧时长与配乐_1080.png', HERE / '232_图2_门口戏的声音_1080.png']
COVER = HERE / '封面_232_短剧出海_900x383.png'
PREVIEW = HERE / '232_图文预览.html'
META = HERE / '232_编辑信息.json'
PROOF = HERE.parents[1] / 'samples/232_封面与配图验收.png'
INK, BLUE, LIGHT = '#111F36', '#233B5C', '#DAE6EF'
CORAL, RUST, GOLD = '#FF674B', '#AD361E', '#FFD481'
PAPER, MUTED, TEAL, MINT = '#FFFAEE', '#425772', '#006B67', '#72E3CD'
START, STOP, FULL = 42, 50, 90
LENGTH = STOP - START
VERSIONS = [60, 61, FULL]
assert LENGTH == 8 and FULL - LENGTH == 82 and STOP < min(VERSIONS)


def cover():
    p = Sheet(900, 383, INK)
    # 侧光、门链、门缝和来电手机。横图两侧没有方裁必需的文字。
    p.poly((0, 0, 249, 0, 238, 330, 0, 383), BLUE)
    p.poly((0, 0, 249, 0, 0, 156), '#315377')
    p.poly((35, 327, 231, 327, 313, 383, 0, 383, 0, 351), '#994332')
    p.poly((35, 327, 231, 327, 283, 383, 0, 383), CORAL)
    p.box((30, 30, 235, 330), INK)
    p.box((39, 39, 226, 325), GOLD)
    p.box((39, 39, 214, 321), '#162944')
    p.box((48, 49, 204, 317), '#2C4963')
    for y, end in [(61, 192), (215, 305)]:
        p.box((59, y, 192, end), '#142337')
        p.box((62, y+4, 189, end-3), '#253E5A')
    p.circle(124, 129, 8, INK)
    p.circle(124, 129, 4, GOLD)
    p.box((177, 181, 194, 221), INK, 5)
    p.circle(185, 192, 11, GOLD)
    p.box((149, 189, 187, 195), GOLD, 3)
    p.box((180, 151, 205, 165), INK, 3)
    p.box((188, 155, 216, 160), CORAL, 2)
    for j in range(3):
        p.line((66, 127+17*j, 86, 137+10*j), GOLD, 4)
    for i in range(6):
        x = 659 + 44*i
        p.poly((x,0,x+20,0,x-66,383,x-86,383), '#182B46')
    for radius, color in [(139,'#213854'),(109,'#315474')]:
        p.circle(777,192,radius,color)
    p.box((707,49,852,341),INK,24)
    p.box((701,44,846,336),MINT,24)
    p.box((706,49,841,331),INK,21)
    p.box((714,57,833,323),BLUE,16)
    p.box((752,62,795,69),INK,4)
    p.circle(774,125,29,INK)
    p.circle(774,116,9,MINT)
    p.box((755,129,793,142),MINT,7)
    for j, h in enumerate([5,12,19,9,4,16,26,9,12,19,11,7,15,6,3]):
        x = 730+6*j
        p.box((x,204-h,x+3,204+h),GOLD if 4 < j < 11 else MINT,1)
    # 横听筒表示挂断，斜听筒表示接听。
    for x, color in [(746,CORAL),(802,MINT)]:
        p.circle(x,277,20,color)
    p.poly((733,282,733,276,736,273,741,271,751,271,756,273,759,276,759,282,
            752,282,751,277,746,276,741,277,740,282), INK)
    p.poly((790,269,794,265,797,265,801,272,798,276,803,281,807,278,814,282,
            814,285,810,289,805,288,799,284,794,279,791,274), INK)
    for dx in (0,13):
        p.line((688-dx,143,680-dx,158,680-dx,181,688-dx,196),MINT,3)
        p.line((860+dx,143,868+dx,158,868+dx,181,860+dx,196),MINT,3)
    bounds = (269, 10, 631, 373)
    p.label(450, 58, 'YouTube Shorts', 31, MINT, 'b', 'm', bounds)
    p.label(450, 133, '90秒短剧', 71, PAPER, 'b', 'm', bounds)
    p.label(450, 218, '为何会被', 65, PAPER, 'b', 'm', bounds)
    p.box((276,268,624,351),CORAL,5)
    p.label(450,308,'全球禁播？',62,INK,'b','m',bounds)
    return p.save(COVER)


def page(n, title, sub):
    p = Sheet(1080, 1400, PAPER)
    p.box((0, 0, 1080, 15), CORAL)
    p.label(60, 77, '一人短剧厂牌   /   出海', 30, INK)
    p.label(1020, 77, f'YouTube Shorts    ·    0{n} / 02', 29, MUTED, 'b', 'r')
    p.line((60,121,1020,121),INK,3)
    p.label(60, 207, title, 62, INK)
    p.label(62, 301, sub, 35, MUTED, 'r')
    return p


def finish(p, i, ref):
    p.line((60,1215,1020,1215), '#B6C2C8')
    p.label(60, 1260, f'据 YouTube 帮助中心 · {ref}', 26, MUTED, 'r')
    p.label(1020,1260,'假设示例  /  2026.12.28',26,MUTED,'r','r')
    return p.save(FIGS[i])


def timeline():
    p = page(1, '看全片多长，还是看配乐多长？', '假设三个版本均为 Shorts，配乐的 Content ID 主张有效。')
    left, step = 103, 9.6
    x = lambda sec: left + sec*step
    p.box((58,366,1022,955),INK,23)
    p.box((102,410,138,440),MINT,5)
    p.label(155,425,'全片',32,PAPER)
    p.box((287,410,323,440),GOLD,5)
    p.label(339,425,'配乐从第 42 秒到第 50 秒',32,PAPER)
    for t in (0,30,60,90):
        p.label(x(t),520,f'{t}秒',29,GOLD if t==60 else LIGHT,'b','m')
        if t == 60:
            for y in range(556,920,16):
                p.line((x(t),y,x(t),y+8),CORAL,2)
    for i, seconds in enumerate(VERSIONS):
        y = 605+i*130
        p.label(left, y-24, f'{seconds} 秒版', 34, PAPER)
        p.label(966, y-24, '仍可能被限制' if seconds==60 else '全球禁播',
                34, MINT if seconds==60 else '#FF987B', 'b','r')
        p.box((left,y+12,x(seconds),y+44),MINT,3)
        p.box((x(START),y+12,x(STOP),y+44),GOLD)
        p.line((x(seconds),y+5,x(seconds),y+51),PAPER,4)
        if seconds == 61:
            # 保留时间轴比例，仅用引线放大提示，避免手机上看不出一秒的差距。
            p.line((x(seconds),y+28,741,y+28),GOLD,4)
            p.circle(x(seconds),y+28,7,GOLD)
            p.box((741,y+1,966,y+55),GOLD,10)
            p.label(854,y+28,'超过 1 秒',34,INK,'b','m',(741,y+1,966,y+55))
    p.label(62,1026,'剪到 60 秒，片尾少了 30 秒。',43,INK)
    p.label(62,1093,'那 8 秒音乐还在，主张也可能还在。',40,RUST)
    p.label(62,1165,'正好 60 秒，不适用超一分钟这条禁播规则。',34,MUTED,'r')
    return finish(p,0,'Shorts 时长及版权主张规则')


def scene():
    p=page(2,'这 8 秒里，有两声“妈”','假设只有配乐收到主张。下图是剪辑示意，非后台截图。')
    p.box((58,366,1022,811),INK,23)
    x = lambda sec: 252 + 90*(sec-START)
    for t in range(START,STOP+1,2):
        p.label(x(t),425,f'{t}秒',29,LIGHT,'b','m')
        p.line((x(t),462,x(t),769),'#395371',2)
    for j,(tag,words,a,b,colour) in enumerate([
            ('门外','妈，是我，开门。',42,45,MINT),
            ('电话','妈，我还在地铁上，你先吃吧。',45,50,LIGHT),
            ('配乐','收到主张的 8 秒音乐',42,50,GOLD)]):
        y=513+j*106
        p.label(102,y,tag,36,PAPER)
        p.box((x(a),y-34,x(b),y+34),colour,7)
        p.label((x(a)+x(b))/2,y,words,30,INK,'b','m',(x(a),y-34,x(b),y+34))
    for i,(action,result,small) in enumerate([
            ('只清除歌曲','尽量保住两句对白','先听预览，歌曲不一定能清干净。'),
            ('整段静音','两声“妈”都没了','画面保留，敲门声也一起消失。'),
            ('剪掉片段','90 秒变成 82 秒','连同这场戏的画面一起剪走。')]):
        y=890+i*121
        p.label(62,y+20,action,37,TEAL if i==0 else RUST)
        p.label(348,y,result,40,INK)
        p.label(348,y+50,small,32,MUTED,'r')
        if i<2:
            p.line((62,y+86,1020,y+86),'#C7CFCF',2)
    return finish(p,1,'移除收到版权主张的内容')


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
    desc = '门外有人喊“妈”，电话里女儿却说自己还在地铁上。假如这场戏的8秒配乐收到了版权主张，明早就要更新，怎么保住两句对白和已经发出去的链接？'
    main, ref = md.split('## 来源\n')
    boundary = main.strip().splitlines()[-1]
    plain = re.sub(r'^# .*?$|^【图 .*?】$', '', main, flags=re.M)
    han = len(re.findall(r'[\u4e00-\u9fff]',plain))
    anchors = re.findall(r'^【图 \d：[^】]+】$',main,re.M)
    refs = re.findall(r'\]\((https://[^)]+)\)', ref)
    assert len(set(refs)) == len(refs) == 6 and all(link in card for link in refs)
    assert {link.split('/')[-1].split('?')[0] for link in refs} == {
        '15424877', '6013276', '2902117', '13053317', '2797454', '55770'}
    assert len(anchors)==2 and [a[3] for a in anchors]==['1','2']
    assert title in card and len(title)<=24 and len(desc)<=120 and len(boundary)<=120
    assert md.count('内容由AI生成')==1 and md.count('**')<=12
    assert all(term in md[:200] for term in ('12月28日','YouTube帮助中心','假设'))
    assert all(term in main for term in ('超过1分钟','有效的Content ID版权主张','全球禁播',
               '版权警示','30天','先备份','82秒','未做上传测试','推荐','创收','第42秒','第50秒'))
    assert '50 − 42 = 8' in card and '90 − 8 = 82' in card
    assert (24-22)+8 == 10 and '2 + 8 = 10' in card
    assert all(t in main for t in ('首次异议一旦提交，就无法取消', '处理期间这集仍然禁播',
                                    '新网址', '10个小时', '明早要更新，今晚还等得起吗？'))
    plan = (HERE.parent / '整改计划_2026-10-20.md').read_text()
    bad = next(line for line in plan.splitlines() if line.startswith('值得注意的是|'))
    assert not re.findall(bad+'|首先|其次|最后|一方面|另一方面', md)
    captions = [
        '假设配乐的 Content ID 主张有效。60 秒版仍可能被限制，61 秒版超过一分钟仅 1 秒，与 90 秒版一样会被全球禁播。',
        '假设第 42 至 50 秒配乐与对白重合。只清除歌曲可尝试保住对白，整段静音会丢对白，剪掉整段只剩 82 秒。']
    images = []
    html = convert(md)
    for i, (file,anchor,caption) in enumerate(zip(FIGS,anchors,captions)):
        marker = '<p>'+anchor+'</p>'
        assert html.count(marker)==1
        html=html.replace(marker,f'<figure><img alt="{escape(caption)}" width="1080" height="1400" src="{embedded(file)}"></figure>')
        images.append(dict(order=i+1,anchor=anchor,file=file.name,size=[1080,1400],credit=caption,sha256=digest(file)))
    assert '**' not in html and '【图' not in html and html.count('<img ')==2
    assert html.count('<h2>')==5 and html.count('<strong>')==6
    html=html.replace('<h2>来源</h2>','<footer><h2>来源</h2>')+'</footer>'
    style="""
    *{box-sizing:border-box}
    body{margin:0;background:#eef1f6;color:#1e2e44;font:17px/1.88 -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB",sans-serif}
    main{max-width:720px;margin:auto;padding:36px 36px 56px;background:white;overflow-wrap:anywhere;line-break:strict}
    header{margin-bottom:1.7em} h1{font-size:clamp(22px,4vw,29px);line-height:1.4;margin:0 0 10px;letter-spacing:.01em}
    h1,h2{text-wrap:balance;color:#111F36} h1 span{display:inline-block}
    small,details{font-size:14px;color:#5c6e68} small b,summary,a,strong{color:#006B67}
    summary{cursor:pointer} img{width:100%;display:block;height:auto} header img{margin:20px 0 8px}
    h2{font-size:1.2em;line-height:1.5;padding-left:12px;border-left:4px solid #FF674B;margin:2em 0 .9em}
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
    <body><main><header><h1>{headline}</h1><small><b>一人短剧厂牌</b>　2026年12月28日　稿件预览</small>
    <img src="{embedded(COVER)}" width="900" height="383" alt="90秒短剧为何会被全球禁播？">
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
    info=dict(number=232,title=title,description=desc,prepared_date='2026-12-28',
              status='本地备稿，未上传微信、未发表、未定时、未群发',
              draft_id=None,scheduled_at=None,published_at=None,url=None,
              article_path='公众号/文章/'+MD.name,article_sha256=digest(MD),
              preview_path='公众号/素材/'+PREVIEW.name,body_stats=stats,
              images=images,cover=dict(file=COVER.name,size=[900,383],square_crop=[259,0,642,383],
                                       sha256=digest(COVER),style='门口与来电，藏蓝底，标题居中'),
              sources=refs,series_plan="出海 A，拟供 12 月 29 日审用，未排期",increment_card='公众号/素材/'+CARD.name,
              source_notes='2026-12-28 核对 YouTube 帮助中心同源 6 页，含重新上传、编辑处理期和异议不可撤回。门口戏、时长对照和次日更新均为假设，未做上传测试。',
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
    timeline()
    scene()
    proof()
    package()
