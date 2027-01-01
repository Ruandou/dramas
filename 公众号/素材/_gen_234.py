"""234 的本地校验和离线预览。原图及最终提示词见 234_原图/README.md。"""
import base64
import json
import re
from hashlib import sha256
from html import escape
from pathlib import Path

from PIL import Image
from _md2html import convert

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MD = HERE.parent / '文章/234_发布版.md'
CARD = HERE / '234_增量卡.md'
META = HERE / '234_编辑信息.json'
PREVIEW = HERE / '234_图文预览.html'
ART = HERE / '234_原图'
SQUARE = ROOT / 'samples/234_封面方裁验收.png'
CROP = (259, 0, 642, 383)
COVER = HERE / '封面_234_穿越剧与示范作品_900x383.png'
FIGS = [HERE / '234_图1_两次会议对照_1080.png', HERE / '234_图2_守将的追问_1080.png']
ORIGINALS = ['234_COV_城门.png', '234_F01_通稿对照.png', '234_F02_边城戏.png']
DESC = '写穿越短剧的人，能拿《持械入宋》入选的消息去谈项目吗？读懂广电总局通稿里的两次“推荐”，再看一场戏的两种写法。'
ALTS = [
    '现代旅人穿过手机里的古城门。封面插画。',
    '12月1日要求大幅降低穿越等内容占比，不得扎堆推荐套路雷同作品。12月29日会议列举《持械入宋》《家里家外》等示范作品，同时要求巩固治理成效。',
    '本号虚构的边城戏。守将看着测绘员画的地图，停下了请功的笔。'
]


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def embed(file):
    return 'data:image/png;base64,' + base64.b64encode(file.read_bytes()).decode('ascii')


def verify_assets():
    records = []
    for n, (source, file) in enumerate(zip(ORIGINALS, [COVER] + FIGS)):
        src = ART / source
        with Image.open(src) as original:
            assert original.size == ((1086, 1448) if n else (1921, 819))
            original.verify()
        with Image.open(file) as img:
            assert img.format == 'PNG' and img.size == ((1080, 1440) if n else (900, 383))
            if n:
                # 底部保留纸纹，检查水印区没有深色正文和线条。
                assert img.crop((0, 1340, 1080, 1440)).convert('L').getextrema()[0] > 175
            else:
                with Image.open(SQUARE) as proof:
                    assert proof.size == (383, 383)
                    assert img.crop(CROP).tobytes() == proof.tobytes()
            records.append(dict(file=file.name, size=list(img.size), sha256=digest(file),
                                credit=ALTS[n], original_file=str(src.relative_to(HERE)),
                                original_sha256=digest(src)))
    return records


def render(title, html):
    first, second = title.split('，', 1)
    css = """
    *{box-sizing:border-box}
    body{margin:0;background:#ece7dc;color:#1c3036;font:17px/1.93 -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB",sans-serif}
    main{max-width:720px;margin:0 auto;padding:36px 38px 64px;background:#fffefa;overflow-wrap:anywhere;line-break:strict}
    header{margin-bottom:1.9em}h1,h2{color:#102d37;line-height:1.45;text-wrap:balance}
    h1{font-size:clamp(22px,4vw,30px);margin:0 0 12px} h1 span{display:inline-block}
    h2{font-size:1.23em;margin:2em 0 1em;border-left:4px solid #bf4127;padding-left:12px}
    small,details{font-size:14px;color:#586d72} summary{cursor:pointer}
    small b,summary,strong,a{color:#a2321b} a{text-underline-offset:.23em;text-decoration-thickness:1px}
    img{display:block;width:100%;height:auto} header img{margin:18px 0 8px}
    p{margin:0 0 1.05em;text-align:justify}figure{margin:1.55em auto}
    footer{font-size:14px;color:#516267;border-top:1px solid #d6cec1;margin-top:2em}
    footer h2{margin:1em 0 .8em;border:0;padding:0}footer p{text-align:left;margin:.65em 0}
    @media(max-width:520px){body{font-size:16.5px}main{padding:24px 17px 46px}figure{margin:22px -4px}small{font-size:13px}}
    @media(max-width:360px){h1{font-size:clamp(18px,6.1vw,22px)}footer{font-size:13px}}
    """
    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{escape(title)}</title><style>{css}</style></head>
    <body><main><header><h1><span>{escape(first)}，</span><span>{escape(second)}</span></h1>
    <small><b>一人短剧厂牌</b>　2027年1月1日　稿件预览</small>
    <img src="{embed(COVER)}" width="900" height="383" alt="{escape(ALTS[0])}">
    <details><summary>查看分享摘要</summary>{escape(DESC)}</details></header>
    <article>{html}</article></main></body></html>"""


def package():
    if META.exists():
        prev = json.loads(META.read_text())
        if any(prev.get(k) for k in ('draft_id', 'scheduled_at', 'published_at', 'url', 'published_url')):
            raise RuntimeError('已有微信记录，停止覆盖')
    md, card = MD.read_text(), CARD.read_text()
    title = md.splitlines()[0][2:]
    main, sources = md.split('## 来源\n')
    anchors = re.findall(r'^【图 \d：[^】]+】$', main, re.M)
    links = re.findall(r'\]\((https://[^)]+)\)', sources)
    plain = re.sub(r'^# .*?$|^【图 .*?】$', '', main, flags=re.M)
    han = len(re.findall(r'[\u4e00-\u9fff]', plain))
    boundary = main.strip().splitlines()[-1]
    assert len(links) == len(set(links)) == 6 and all(link in card for link in links)
    assert title in card and len(title) <= 24 and len(DESC) <= 120
    assert all(x in main[:200] for x in ('国家广播电视总局', '12月1日', '12月30日', '持械入宋'))
    assert all(x in main for x in ('12月29日', '12月23日', '不得扎堆推荐套路雷同作品',
                                     '何秀山', '吴铮强', '平台推荐', '宣传推荐', '另编一场戏'))
    assert '具体入选理由' in boundary and '虚构' in boundary and len(boundary) <= 120
    assert sources.count('内容由AI生成') == 1 and '\n来源：国家广播电视总局\n' in sources
    assert [a[3] for a in anchors] == ['1', '2'] and md.count('**') <= 12
    rules = (HERE.parent / '整改计划_2026-10-20.md').read_text()
    stop = next(x for x in rules.splitlines() if x.startswith('值得注意的是|'))
    assert not re.search(stop + '|首先|其次|最后|一方面|另一方面', md + '\n' + DESC)
    cover, *images = verify_assets()
    cover.update(square_crop=list(CROP), style='中央手机门洞、背包客与古城同框，保留方裁')
    html = convert(md)
    for i, (anchor, file, rec) in enumerate(zip(anchors, FIGS, images), 1):
        rec.update(order=i, anchor=anchor)
        marker = f'<p>{anchor}</p>'
        assert html.count(marker) == 1
        html = html.replace(marker, f'<figure><img src="{embed(file)}" alt="{escape(ALTS[i])}" width="1080" height="1440"></figure>')
    assert '**' not in html and '【图' not in html and html.count('<img ') == 2
    assert html.count('<h2>') == 4 and html.count('<strong>') == md.count('**') // 2
    assert re.findall(r'<a href="([^"]+)">', html) == links
    html = html.replace('<h2>来源</h2>', '<footer><h2>来源</h2>') + '</footer>'
    page = render(title, html)
    PREVIEW.write_text(page)
    raw = PREVIEW.read_text()
    assert raw == page
    pictures = re.findall(r'src="data:image/png;base64,([^"]+)"', raw)
    assert [base64.b64decode(p, validate=True) for p in pictures] == [p.read_bytes() for p in [COVER] + FIGS]
    stats = dict(han_characters=han, count_method='含小标题，不含主标题、图锚点及来源节',
                 h2_including_sources=html.count('<h2>'), bold=html.count('<strong>'),
                 title_characters=len(title), description_characters=len(DESC),
                 boundary_chars=len(boundary), image_count=len(images))
    info = dict(number=234, title=title, description=DESC, prepared_date='2027-01-01',
                status='本地备稿，未上传微信、未发表、未定时、未群发',
                draft_id=None, scheduled_at=None, published_at=None, url=None,
                article_path=str(MD.relative_to(ROOT)), article_sha256=digest(MD),
                preview_path=str(PREVIEW.relative_to(ROOT)), body_stats=stats,
                images=images, cover=cover, art_notes=str((ART / 'README.md').relative_to(ROOT)),
                sources=links, series_plan='政策与编剧案例，未排期',
                increment_card=str(CARD.relative_to(ROOT)),
                source_notes='两场总局会议与12月23日评析会分开。总局未说明单剧入选理由。开场情节依据导演访谈。军报为假设，边城戏为本号虚构。',
                planned_settings=dict(creation_source='含AI生成内容', original=False,
                                      mid_article_ad_count=int(han >= 1500 and main.count('## ') >= 3)),
                local_validation=dict(image_sizes_checked=True, preview_image_bytes_checked=True,
                                      ai_phrase_scan_matches=0, watermark_safe_bottom_pixels=100,
                                      proof=str(SQUARE.relative_to(ROOT)),
                                      preflight='发表前复核时效、同主体间隔、方裁、两处插图与平台 AI 标识。'))
    META.write_text(json.dumps(info, ensure_ascii=False, indent=2) + '\n')
    assert json.loads(META.read_text()) == info
    print(stats)


if __name__ == '__main__':
    package()
