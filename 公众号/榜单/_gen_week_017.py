#!/usr/bin/env python3
"""厂牌榜 017，复算 2026-12-14 至 20 日的三榜并生成本地贴图。"""
import gzip
import hashlib
import json
import re
import sqlite3
from collections import Counter
from datetime import date, timedelta
from html import escape
from io import BytesIO

from PIL import Image, ImageDraw
from fontTools.ttLib import TTFont

import _gen_board as g
from fetch import BOARDS, parse, raw_path, strip_tags, url_for

ISSUE = '017'
MON = date(2026, 12, 14)
DATES = [(MON + timedelta(days=i)).isoformat() for i in range(7)]
START, END = DATES[0], DATES[-1]
PREFIX = f'榜{ISSUE}_'
NAMES = [PREFIX + f'贴图{i}_{label}_1080.png' for i, label in
         enumerate(['周榜热播', '周榜换血', '预约与题材'], 1)]
RECORD = g.OUT / (PREFIX + '编辑信息.json')
COPY = g.OUT / (PREFIX + '贴图文案.txt')
PREVIEW = g.OUT / (PREFIX + '图文预览.html')
PENDING = '已备稿，未上传、未发表、未定时'
W, H = 1080, 1440
INK, RUST, TEAL = '#262922', '#AB3A25', '#196455'
BG, SOFT, LINE, GOLD = '#F7F3E9', '#655F55', '#D8D1C2', '#FFD299'
WHITE = '#FFFCF5'
SLOT = list('一二三四五六日')


def load():
    db = sqlite3.connect(f'file:{g.DB}?mode=ro', uri=True)
    db.row_factory = sqlite3.Row
    data = {b: {} for b in BOARDS}
    audit, excluded = [], []
    try:
        for day in DATES:
            for b, (name, metric) in BOARDS.items():
                rows = list(db.execute('SELECT * FROM snapshot WHERE board=? AND edition_date=? ORDER BY rank',
                                       (b, day)))
                assert len(rows) == 100, (day, name, len(rows))
                page = gzip.decompress(raw_path(day, b).read_bytes())
                digest = hashlib.sha256(page).hexdigest()
                html = page.decode('utf-8')
                # 原站预约、好评两榜的网页标题后缀也写了热播指数，查榜名和实际表头。
                assert '红果短剧' + name in re.search(r'<title>(.*?)</title>', html, re.S)[1]
                assert metric in strip_tags(re.search(r'<thead.*?</thead>', html, re.S)[0])
                parsed = parse(html, day)
                assert len(parsed) == len(rows)
                named = {}
                for i, (r, source) in enumerate(zip(rows, parsed), 1):
                    assert all(r[k] == v for k, v in source.items()), (day, b, i)
                    assert r['raw_sha256'] == digest[:16] and r['rank'] == i
                    assert r['metric_name'] == metric and r['metric_value'] >= 0
                    title = r['title'].strip()
                    if not title or title.startswith('（无标题'):
                        assert (day, b, i) == (END, 3, 75), (day, b, i)
                        excluded.append(dict(date=day, board=name, rank=i, title=None,
                                             source=url_for(day, b), reason='原榜未给剧名，保留原排名，不参与匹配。'))
                        continue
                    assert title not in named, (day, b, i, title)
                    named[title] = r
                data[b][day] = named
                audit.append(dict(date=day, board=name, rows=len(rows), sha256=digest, url=url_for(day, b)))
        history = dict(db.execute('SELECT edition_date, COUNT(*) FROM snapshot WHERE board=1 '
                                  'AND edition_date<? GROUP BY edition_date ORDER BY edition_date', (START,)))
        assert Counter(history.values()) == {50: 41, 100: 97}
        # 早期是每周一份周榜，不能把周榜前 50 当作缺采的日榜。
        for i in range(41):
            day = (date(2025, 12, 1) + timedelta(weeks=i)).isoformat()
            assert history.get(day) == 50, day
        assert all(history.get((MON - timedelta(days=i)).isoformat()) == 100 for i in range(1, 98))
        prior = {r[0] for r in db.execute(
            "SELECT DISTINCT title FROM snapshot WHERE board=1 AND edition_date<? "
            "AND trim(title)<>'' AND title NOT LIKE '（无标题%'", (START,))}
    finally:
        db.close()
    return data, prior, len(history), audit, excluded


data, prior, history, audit, excluded = load()
hot, rating, booking = (data[b] for b in (1, 2, 3))
titles = set().union(*hot.values())
full = set.intersection(*(set(rows) for rows in hot.values()))
faces = titles - prior
top = [list(hot[d])[:10] for d in DATES]
mon, sun = top[0], top[-1]
held = set.intersection(*map(set, top))
both = set(mon) & set(sun)
ever_top = set.union(*map(set, top))
endpoints = set(mon) | set(sun)
mid_only = sorted(ever_top - endpoints)
mid_example = '觉醒伪神：神明弃我我自为神10'
swaps = [t for t in sun if t not in mon]
left = [t for t in mon if t not in sun]
down = [t for t in left if t in hot[END]]
gone = [t for t in left if t not in hot[END]]
dropped = [t for t in hot[START] if t not in hot[END]]
leaders = [ls[0] for ls in top]
bookleaders = [next(iter(booking[d])) for d in DATES]
book5 = list(booking[START])[:5]
book8 = list(booking[END])[:8]
matched_hot = [t for t in booking[START] if t in titles]
matched_top = [t for t in matched_hot if t in ever_top]
matched_ranks = [booking[START][t]['rank'] for t in matched_top]
scores = Counter(r['metric_value'] for r in rating[END].values())


def series(t, board=hot, key='rank'):
    return [board[d][t][key] if t in board[d] else None for d in DATES]


def avg(t, key='rank'):
    return sum(series(t, hot, key)) / 7


weekly = sorted(full, key=lambda t: (avg(t), t))[:10]
assert len({avg(t) for t in weekly}) == 10 and sum(avg(t) <= avg(weekly[-1]) for t in full) == 10
assert len(left) == len(swaps) == len(down) + len(gone)
assert all(len({r[t]['genre'] for r in hot.values() if t in r}) == 1 for t in titles)
genres = Counter(next(r[t]['genre'] for r in hot.values() if t in r) for t in titles)
six = sorted(genres.items(), key=lambda rec: (-rec[1], rec[0]))[:6]
six_total = sum(n for _, n in six)
# 先匹配同一季的完整标题，再另列各自的下一季。不能用系列简称替代原始剧名。
next_season = {
    '万妖图录传第十六季': '万妖图录传第十七季',
    '持械入宋：第十二季': '持械入宋：第十三季',
    '谁让这个文盲修仙的第八季': '谁让这个文盲修仙的第九季',
    '公路求生榜一第四季': '公路求生榜一第五季',
}
assert sun[:3] == [book5[i-1] for i in (3, 1, 5)]
assert [booking[END][next_season[t]]['rank'] for t in sun[:3]] == [5, 1, 6]
assert all(t in sun and s in book8 for t, s in next_season.items())
assert len(both) == 3 and len(swaps) == 7
assert len(book8) == 8 and [booking[END][t]['rank'] for t in book8] == list(range(1, 9))
assert scores == {9: 43, 10: 57}
alias = {
    '一梦青玄，团宠小师妹持剑闯九州第十一季': '一梦青玄 第十一季',
    '贴地武夫，谁教他练剑起飞的！第一季': '贴地武夫 第一季',
    '天物觉醒：我能刻印一切魔法': '天物觉醒',
}
assert set(alias) <= set(sun)
assert len({alias.get(t, t) for t in sun}) == 10
assert set(swaps) == set(sun) & faces
assert book5 == ['持械入宋：第十二季', '废土黑作坊：从造一级弹开始第四季', '万妖图录传第十六季',
                 '大唐憨婿之我姐姐是太子妃第七季', '谁让这个文盲修仙的第八季']
assert [hot[END][t]['rank'] if t in hot[END] else None for t in book5] == [2, None, 1, None, 3]
assert booking[END][book5[1]]['rank'] == 8
assert bookleaders == [book5[0]] * 5 + ['公路求生榜一第五季', next_season[book5[0]]]
leader_values = [booking[d][t]['metric_value'] for d, t in zip(DATES, bookleaders)]
first_value, friday_value, last_value = leader_values[0], leader_values[4], leader_values[-1]
assert (first_value, friday_value, last_value) == (2794, 2608, 1961)
assert len(titles) == sum(genres.values())
assert len(audit) == 21
assert (len(ever_top), len(endpoints), len(mid_only)) == (22, 17, 5)
assert len(booking[START]) == 100 and len(matched_hot) == 16
assert matched_ranks == [1, 3, 5, 17, 24, 28] and set(matched_top[:3]) == set(sun[:3])
assert mid_example in mid_only and booking[START][mid_example]['rank'] == 24
assert series(mid_example) == [None, None, 2, 2, 2, 5, 11]
assert both == held and all(series(t)[:6] == [None] * 6 for t in sun[:2])
assert series(sun[4]) == [None, None, 1, 1, 1, 2, 5] and sun[4] == '公路求生榜一第四季'
assert series(book5[3], booking)[5] == 10 and not any(series(book5[3]))
assert weekly[0] == '贴地武夫，谁教他练剑起飞的！第一季' and avg(weekly[0]) == 4 and min(series(weekly[0])) == 2


def put(x, y, text, size=28, color=INK, kind='body', align='left', limit=None):
    width = d.textlength(text, font=g.font(size, kind))
    if limit is not None:
        assert width <= limit, (text, width, limit)
    x -= {'left': 0, 'right': width, 'center': width / 2}[align]
    return g.put(d, x, y, text, size, color, kind, W - 54)


def num(x, y, val, size=28, color=INK, align='right'):
    put(x, y, str(val), size, color, 'number', align)


def line(y, fill=LINE, width=2):
    d.line((60, y, 1020, y), fill, width)


def header(n, cat, headline, sub):
    global im, d
    g.BOXES.clear()
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((60, 46, 72, 74), RUST)
    put(88, 47, '一人短剧厂牌', 26, INK, 'bold')
    put(272, 47, f'厂牌榜 {ISSUE}   /   {cat}', 26, RUST, 'bold')
    num(1020, 49, f'{START.replace("-", ".")}–{END[5:].replace("-", ".")}   0{n}/03', 23, SOFT)
    line(98, INK, 3)
    if n == 1:
        # 竖版首图按中心裁成方形时，保留标题和核心结论。
        put(60, 126, sub, 30, SOFT, limit=960)
        put(58, 203, headline, 58, INK, 'title', limit=965)
    else:
        put(58, 129, headline, 55 if n == 3 else 58, INK, 'title', limit=965)
        put(60, 217, sub, 29, SOFT, limit=960)


def footer(n, note):
    line(1318, INK)
    put(60, 1340, note, 26, SOFT, limit=960)
    put(60, 1384, '短剧工程 · 第三方榜单', 23, SOFT)
    url = url_for(END, 3 if n == 3 else 1).removeprefix('https://')
    put(1020, 1386, url, 21, SOFT, 'number', 'right')
    for (path, idx), chars in g.GLYPHS.items():
        with TTFont(path, fontNumber=idx) as f:
            assert all(ord(c) in f.getBestCmap() for c in chars)
    buffer = BytesIO()
    im.quantize(colors=192, method=Image.Quantize.MEDIANCUT,
                dither=Image.Dither.NONE).save(buffer, format='PNG', optimize=True)
    with Image.open(buffer) as check:
        assert check.size == (W, H) and check.format == 'PNG'
        check.verify()
    payload = buffer.getvalue()
    print(NAMES[n - 1], len(payload), 'bytes, checked', len(g.BOXES), 'text boxes')
    return payload


def page1():
    header(1, '周榜热播', '周日热播前三，六天前都在预约前五',
           f'红果短剧  /  {len(titles)} 部进过热播百强，{len(full)} 部七天全勤')
    d.rounded_rectangle((60, 300, 1020, 586), 16, fill=INK)
    put(90, 330, '同剧同季', 29, GOLD, 'bold')
    for x, label in [(637, '12.14 预约名次'), (885, '12.20 热播名次')]:
        put(x, 330, label, 29, GOLD, 'bold', 'center')
    d.line((90, 378, 990, 378), '#636456', 2)
    d.line((760, 397, 760, 565), '#636456', 2)
    for i, t in enumerate(sun[:3]):
        y = 402 + i * 63
        put(90, y, t, 32, WHITE, 'bold', limit=462)
        num(637, y-2, f'{booking[START][t]["rank"]:02}', 37, WHITE, 'center')
        num(885, y-2, f'{i+1:02}', 37, GOLD, 'center')
    put(60, 623, '全勤剧前十', 36, INK, 'title')
    put(282, 633, f'{len(full)} 部全勤剧按平均名次排序', 25, SOFT)
    put(838, 632, '平均名次', 25, SOFT, 'bold', 'right')
    put(1020, 632, '平均指数', 25, SOFT, 'bold', 'right')
    line(682, RUST, 3)
    for i, t in enumerate(weekly):
        y = 706 + 56*i
        c = RUST if i < 3 else SOFT
        num(100, y, f'{i+1:02}', 28, c)
        put(127, y, t, min(31, int(576 / len(t))), INK, 'bold', limit=577)
        num(838, y, f'{avg(t):.1f}', 30, c)
        num(1020, y, f'{avg(t, "metric_value"):,.0f}', 30)
        if i < 9:
            line(y+43, LINE, 1)
    return footer(1, '全勤指每天都进热播百强。热播指数不等于播放量，预约榜另计。')


def page2():
    def rank_cells(t, y):
        for i, rank in enumerate(series(t)):
            x = 517 + 78*i
            if rank is None:
                d.line((x-8, y+15, x+8, y+15), '#7E766A', 3)
                continue
            if rank <= 10:
                bg = TEAL if rank <= 3 else '#DCE9DF'
                d.rounded_rectangle((x-33, y-11, x+33, y+41), 8, fill=bg)
            num(x, y+1, rank, 29, WHITE if rank <= 3 else TEAL if rank <= 10 else SOFT, 'center')

    header(2, '前十换血', f'七天有 {len(ever_top)} 部剧进过热播前十',
           f'周日比周一换了 {len(swaps)} 席，另外 {len(held)} 部连续七天都在前十。')
    put(60, 302, '周日前十', 35, INK, 'title')
    put(250, 309, '部分剧名简写', 26, SOFT)
    for i, day in enumerate(SLOT):
        put(517 + 78*i, 306, '周'+day, 28, SOFT, 'bold', 'center')
    line(357, TEAL, 3)
    for j, t in enumerate(sun):
        y = 384 + j*65
        if t in faces:
            d.ellipse((62, y+9, 77, y+24), fill=RUST)
        put(94, y+1, alias.get(t, t), 28, INK, 'bold', limit=377)
        rank_cells(t, y)
    line(1030)
    d.ellipse((62, 1063, 77, 1078), fill=RUST)
    put(92, 1058, '本期首次收录', 26, SOFT)
    for x, bg, label in [(331, TEAL, '前三'), (492, '#DCE9DF', '第 4 至 10 名')]:
        d.rounded_rectangle((x, 1059, x+27, 1083), 4, fill=bg)
        put(x+42, 1058, label, 25, SOFT)
    put(1019, 1058, '短横线表示未进百强', 25, SOFT, 'body', 'right')
    d.rounded_rectangle((42, 1120, 1038, 1286), 16, '#F0E7D5')
    put(64, 1146, f'只看周一和周日的前十，会漏掉 {len(mid_only)} 部剧', 32, INK, 'bold')
    if mid_example in faces:
        d.ellipse((62, 1223, 77, 1238), fill=RUST)
    put(94, 1215, '觉醒伪神 10', 30, INK, 'bold', limit=376)
    rank_cells(mid_example, 1214)
    return footer(2, f'{len(titles)} 部中，{len(faces)} 部未见于此前 {history} 期热播榜。红点不代表新上线。')


def page3():
    header(3, '预约与题材', '热播前三的下一季，都进了预约前六',
           '12 月 20 日，选取四个系列，对照同一天的热播榜和预约榜。')
    d.rounded_rectangle((60, 277, 1020, 516), 16, fill=INK)
    for x, label in [(87, '系列'), (534, '热播榜'), (803, '预约榜')]:
        put(x, 302, label, 27, GOLD, 'bold')
    d.line((87, 344, 990, 344), '#636456', 2)
    for j, (t, s) in enumerate(next_season.items()):
        y = 362 + j*39
        name, n = re.fullmatch(r'(.+?)：?第(.+?)季', t).groups()
        m = re.fullmatch(r'(.+?)：?第(.+?)季', s)
        assert m[1] == name
        put(87, y, name, 27, WHITE, 'bold', limit=408)
        put(534, y, f'第{n}季  第{hot[END][t]["rank"]}名', 26, WHITE, 'bold')
        put(803, y, f'第{m[2]}季  第{booking[END][s]["rank"]}名', 26, GOLD, 'bold')
    put(60, 535, f'{int(END[5:7])} 月 {int(END[8:])} 日预约榜', 36, INK, 'title')
    put(740, 541, '题材', 26, SOFT, 'bold')
    put(1020, 541, '预约值', 26, SOFT, 'bold', 'right')
    line(589, TEAL, 3)
    for i, t in enumerate(book8):
        r = booking[END][t]
        y = 608 + i*52
        num(100, y, f'{r["rank"]:02}', 27, TEAL if i < 3 else SOFT)
        put(127, y, r['title'], 30, INK, 'bold', limit=588)
        put(740, y+2, r['genre'], 25, SOFT)
        num(1020, y, f'{r["metric_value"]:,}', 29, TEAL)
        if i < 7:
            line(y+40, LINE, 1)
    put(60, 1046, '热播题材前六（按剧数）', 33, INK, 'title')
    put(1020, 1056, f'共 {six_total} 部，占全周 {len(titles)} 部的 {six_total/len(titles):.1%}', 26, SOFT, 'body', 'right')
    line(1103, RUST, 3)
    for i, (genre, n) in enumerate(six):
        x, y = 60 + (i//3)*506, 1134+(i%3)*59
        put(x, y, genre, 27, INK, 'bold')
        d.rounded_rectangle((x+139, y+5, x+364, y+23), 8, fill='#E6DFD2')
        d.rounded_rectangle((x+139, y+5, x+139+round(225*n/six[0][1]), y+23), 8, fill=RUST)
        num(x+450, y, n, 28, RUST)
    return footer(3, '按完整剧名去重，各季分开算。预约值单位未披露。')


def caption():
    blocks = [
        f'厂牌榜 {ISSUE} · {START}—{END[5:]}',
        '回看12月14日至20日的红果短剧榜，周日热播前三，周一都在预约前五。做选题表，只记预约前五够吗？',
        f'把短剧工程14日预约榜上的100部剧，按完整剧名和季次逐一对照这七天的热播榜。{len(matched_hot)}部进过热播百强，其中{len(matched_top)}部进过前十。只记预约前五，这6部就会漏掉一半。',
        '图一里，《万妖图录传》第十六季、《持械入宋》第十二季和《谁让这个文盲修仙的》第八季，周一预约排第3、第1、第5，周日包揽热播前三。另外三部，周一预约排第17、第24和第28。',
        f'排第24的《{mid_example}》，周三到周五连续三天热播第二，周日排第11。七天里共有{len(ever_top)}部剧进过热播前十。只看周一和周日两张前十名单，会漏掉{len(mid_only)}部，它又是其中一部。',
        f'选题表里，季数值得单留一列。14日和20日，预约第一都叫《持械入宋》，预约值分别是{first_value:,}和{last_value:,}。能说它跌了{first_value-last_value}吗？',
        f'14日至18日排第一的是第十二季，18日预约值{friday_value:,}，比14日少{first_value-friday_value}。19日榜首换成《公路求生榜一》第五季。20日《持械入宋》重回榜首，已经是第十三季了。',
        '本号按短剧工程日榜复算，非平台官方排名。名次不能用来推算预约转化率。图二红点指此前41期周榜前50和97期日榜前100都没收录过，不代表刚上线。图文含AI生成内容。',
    ]
    text = '\n　\n'.join(blocks)
    assert len(text) <= 600 and all(t.strip() for t in blocks)
    return text


def preview(text):
    headline, *paragraphs = text.split('\n　\n')
    labels = ['热播与全勤', '前十逐日名次', '预约与题材']
    cards = ''.join(f'<a href="{path}"><img src="{path}" alt="{label}" width="1080" height="1440"></a>'
                    for path, label in zip(NAMES, labels))
    body = ''.join(f'<p>{escape(p)}</p>' for p in paragraphs)
    links = ''.join(f'<a href="{url_for(day, b)}">{day[5:]} {BOARDS[b][0]}</a>'
                    for day, b in [(START, 3), (DATES[4], 3), (DATES[5], 3), (END, 1), (END, 3)])
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{headline}</title>
<style>
*{{box-sizing:border-box}} body{{margin:auto;padding:28px 3.5vw 60px;max-width:1650px;color:{INK};background:#ecece5;font:17px/1.85 -apple-system,"PingFang SC",sans-serif}}
header{{display:flex;align-items:baseline;justify-content:space-between;gap:8px;flex-wrap:wrap;border-bottom:2px solid {INK};padding-bottom:14px}}
strong{{color:{RUST};font-size:16px}}small{{color:{SOFT};font-size:14px}}
section{{display:grid;gap:16px;grid-template-columns:repeat(3,minmax(0,1fr));margin:24px auto}} section a{{min-width:0}}
img{{width:100%;height:auto;display:block;box-shadow:0 3px 12px #1d302114}}
article{{background:{WHITE};padding:5%;max-width:795px;margin:32px auto 0}}
h1{{margin:0;font:700 clamp(20px,3vw,29px)/1.6 "Songti SC",serif}}
p{{margin:1em 0}} footer{{border-top:1px solid {LINE};padding-top:16px;font-size:14px}}
a{{color:{TEAL}}} footer a{{margin-right:16px;display:inline-block}}
@media(max-width:850px){{section{{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;gap:10px}}section a{{flex:0 0 96%;scroll-snap-align:start}}body{{padding-top:16px}}}}
</style></head><body>
<header><strong>一人短剧厂牌　/　厂牌榜 {ISSUE}</strong><small>贴图预览　·　点图查看原尺寸</small></header>
<main><section>{cards}</section><article><h1>{headline}</h1>{body}
<footer>短剧工程原榜　{links}</footer></article></main></body></html>"""


def prepare():
    if RECORD.exists():
        old = json.loads(RECORD.read_text(encoding='utf-8'))
        if old.get('status') != PENDING or any(old.get(k) for k in ('draft_id', 'scheduled_at', 'published_at', 'published_url')):
            raise RuntimeError('该期已进入后台流程，停止覆盖。')
    text = caption()
    # 三页全部绘制并校验通过后才替换本地稿，避免末页排版失败造成新旧图混用。
    pictures = [page1(), page2(), page3()]
    for name, payload in zip(NAMES, pictures):
        dest = g.OUT / name
        dest.write_bytes(payload)
        assert dest.read_bytes() == payload
    COPY.write_text(text, encoding='utf-8')
    assert COPY.read_text(encoding='utf-8') == text
    page = preview(text)
    PREVIEW.write_text(page, encoding='utf-8')
    assert PREVIEW.read_text(encoding='utf-8') == page and page.count('<img ') == 3
    info = {
        'form': '贴图（图片消息）',
        'issue': ISSUE, 'edition_window': f'{START}~{END}',
        'prepared_date': '2026-12-27', 'status': PENDING,
        'cadence': '周报第九期。按惯例应于 12 月 21 日发布，12 月 27 日补齐本地稿件。',
        'title_optional': None, 'title_note': '标题栏留空，描述首行作标题。段间保留全角空格行。',
        'description_chars': len(text), 'description_chars_note': '含首行、标点、换行与段间全角空格，按本号短项控制在600字符以内。',
        'description': text, 'copy_file': COPY.name, 'preview_file': PREVIEW.name,
        'images': NAMES, 'image_spec': '1080×1440，3:4，按文件编号 1、2、3 顺序上传',
        'image_bytes': [(g.OUT / name).stat().st_size for name in NAMES],
        'planned_settings': {'creation_source': '含AI生成内容', 'group_notification': False, 'scheduled': False, 'original': False},
        'draft_id': None, 'scheduled_at': None, 'published_at': None, 'published_url': None,
        'image_sha256': [hashlib.sha256(p).hexdigest() for p in pictures],
        'key_data': {
            '热播': {'去重剧名': len(titles), '七天全勤': len(full), '首尾前十重合': [t for t in sun if t in both],
                   '七天均在前十': [t for t in sun if t in held], '周一在百强且周日不在': len(dropped)},
            '周一前十去向': {t: series(t) for t in mon},
            '周一前十分组': {'仍在前十': len(both), '第11至100名': len(down), '未进百强': len(gone)},
            '榜首': [{'日期': day, '剧名': t, '热播指数': hot[day][t]['metric_value']} for day, t in zip(DATES, leaders)],
            '全勤前十': [{'剧名': t, '七天名次': series(t), '平均名次': round(avg(t), 1),
                       '平均指数': round(avg(t, 'metric_value'))} for t in weekly],
            '周日前十逐日名次': {t: series(t) for t in sun},
            '热播前十覆盖': {'七天去重': len(ever_top), '首尾两天去重': len(endpoints),
                         '仅中间五天进过前十': {t: series(t) for t in mid_only}},
            '周一预约百强对照七天热播': {
                '样本数': len(booking[START]), '进入热播百强': len(matched_hot),
                '进入热播前十': len(matched_top), '其中周一预约名次': matched_ranks,
                '逐剧核验': [{'剧名': t, '周一预约': booking[START][t]['rank'], '热播名次': series(t)}
                           for t in matched_hot]},
            '首尾对比': {'换入': swaps, '其中首次收录': [t for t in swaps if t in faces], '换出': left},
            '新面孔': {'历史采样期数': history, '周榜前50期数': 41, '日榜前100期数': 97,
                       '本期': len(faces), '七天全勤': len(faces & full)},
            '周一预约前五跟踪': {t: {'预约名次': series(t, booking), '热播名次': series(t)} for t in book5},
            '周日分季对照举例': [{'本季': t, '热播排名': hot[END][t]['rank'],
                              '下一季': s, '预约排名': booking[END][s]['rank']} for t, s in next_season.items()],
            '预约': {'逐日榜首': [[day, t, booking[day][t]['metric_value']] for day, t in zip(DATES, bookleaders)],
                   '周日前八': [[i, t, booking[END][t]['genre'], booking[END][t]['metric_value']]
                            for i, t in enumerate(book8, 1)]},
            '热播题材': dict(genres.most_common()), '前六占比': f'{six_total}/{len(titles)} = {six_total / len(titles):.1%}',
            '好评': f'12 月 20 日原榜只展示两个分值，9 分 {scores[9]} 部、10 分 {scores[10]} 部，未另排名。',
        },
        'data_quality': {
            'source_rows': sum(a['rows'] for a in audit),
            'named_rows': sum(len(r) for bd in data.values() for r in bd.values()),
            'excluded_from_title_comparisons': excluded,
            'by_board': {BOARDS[b][0]: sum(len(rows) for rows in data[b].values()) for b in data},
            'archive': audit,
        },
        'data_notes': [
            '来源为短剧工程红果短剧日榜。全勤榜要求七天均在热播前百，按七天平均名次升序，平均热播指数取整。',
            '首图按完整剧名和季次匹配周一预约与周日热播，图三按同系列相邻季次列举。不同榜的名次不能相减解释为升降。',
            '热播前十换席只比首尾两天。热播名次空值表示当天未进热播百强。预约名次空值表示具名记录中未查到该季，12 月 20 日第 75 名缺名。均不据此判断上线或下架。',
            '用完整剧名匹配此前热播档案，不同季单列。2025-12-01 至 2026-09-07 为 41 期周榜前 50，2026-09-08 至 12-13 为 97 期日榜前 100。首次收录不等于新上线。',
            '按 12 月 14 日预约榜原有的 100 部剧逐一匹配 14—20 日热播百强，按剧名去重。各剧上线时间可能不同，未在当周上榜不能解释为表现差。',
            '12 月 14—18 日预约第一为《持械入宋》第十二季，19 日为《公路求生榜一》第五季，20 日为《持械入宋》第十三季。第十二季首尾复算 2794 − 2608 = 186。14 日与 20 日的 833 为两季榜首值之差。',
            '预约值单位未披露。同名同季两榜对照不代表预约转化率，不能据此推算播放量或预测下一季成绩。',
        ],
        'sources': [r['url'] for r in audit],
        'assets_source': '公众号/榜单/_gen_week_017.py',
        'verification': {'local': '7 天 × 3 榜，原始名次均为 1 至 100，逐行核对存档。三张贴图已验证尺寸、字形与文本边界。',
                         'backend': None, 'published': None},
    }
    quality = info['data_quality']
    assert quality['named_rows'] + len(excluded) == quality['source_rows'] == 2100
    RECORD.write_text(json.dumps(info, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    assert json.loads(RECORD.read_text(encoding='utf-8')) == info
    print(RECORD.name, len(text), 'characters')
    print(text)


if __name__ == '__main__':
    prepare()
