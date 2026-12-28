#!/usr/bin/env python3
"""厂牌榜 018，复算 2026-12-21 至 27 日的三榜并生成本地贴图。"""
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

ISSUE = '018'
MON = date(2026, 12, 21)
DATES = [(MON + timedelta(days=i)).isoformat() for i in range(7)]
START, END = DATES[0], DATES[-1]
LOOKBACK = 14
PAST_DAYS = [(MON - timedelta(days=i)).isoformat() for i in range(LOOKBACK * 7, 0, -1)]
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
        past, past_audit = {}, []
        for day in PAST_DAYS + DATES:
            historical = day < START
            for b in ([1] if historical else BOARDS):
                name, metric = BOARDS[b]
                rows = list(db.execute('SELECT * FROM snapshot WHERE board=? AND edition_date=? ORDER BY rank',
                                       (b, day)))
                assert len(rows) == 100, (day, name, len(rows))
                page = gzip.decompress(raw_path(day, b).read_bytes())
                digest = hashlib.sha256(page).hexdigest()
                html = page.decode('utf-8')
                # 原站预约、好评两榜的网页标题后缀也写了热播指数，查榜名和实际表头。
                assert '红果短剧' + name in re.search(r'<title>(.*?)</title>', html, re.S)[1]
                assert metric in strip_tags(re.search(r'<thead.*?</thead>', html, re.S)[0])
                if b == 1 and not historical:
                    assert '根据抖音榜单数据' in strip_tags(html)
                parsed = parse(html, day)
                assert len(parsed) == len(rows)
                named = {}
                for i, (r, source) in enumerate(zip(rows, parsed), 1):
                    assert all(r[k] == v for k, v in source.items()), (day, b, i)
                    assert r['raw_sha256'] == digest[:16] and r['rank'] == i
                    assert r['metric_name'] == metric and r['metric_value'] >= 0
                    title = r['title'].strip()
                    if not title or title.startswith('（无标题'):
                        assert b == 3, (day, b, i)
                        excluded.append(dict(date=day, board=name, rank=i, title=None,
                                             source=url_for(day, b), reason='原榜未给剧名，保留原排名，不参与匹配。'))
                        continue
                    assert title not in named, (day, b, i, title)
                    named[title] = r
                target = past if historical else data[b]
                target[day] = named
                log = past_audit if historical else audit
                log.append(dict(date=day, board=name, rows=len(rows), sha256=digest, url=url_for(day, b)))
        history = dict(db.execute('SELECT edition_date, COUNT(*) FROM snapshot WHERE board=1 '
                                  'AND edition_date<? GROUP BY edition_date ORDER BY edition_date', (START,)))
        assert Counter(history.values()) == {50: 41, 100: 104}
        # 早期是每周一份周榜，不能把周榜前 50 当作缺采的日榜。
        for i in range(41):
            day = (date(2025, 12, 1) + timedelta(weeks=i)).isoformat()
            assert history.get(day) == 50, day
        assert all(history.get((MON - timedelta(days=i)).isoformat()) == 100 for i in range(1, 105))
        prior = {r[0] for r in db.execute(
            "SELECT DISTINCT title FROM snapshot WHERE board=1 AND edition_date<? "
            "AND trim(title)<>'' AND title NOT LIKE '（无标题%'", (START,))}
    finally:
        db.close()
    return data, prior, len(history), audit, excluded, past, past_audit


data, prior, history, audit, excluded, past, past_audit = load()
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
swaps = [t for t in sun if t not in mon]
left = [t for t in mon if t not in sun]
down = [t for t in left if t in hot[END]]
gone = [t for t in left if t not in hot[END]]
dropped = [t for t in hot[START] if t not in hot[END]]
leaders = [ls[0] for ls in top]
bookleaders = [next(iter(booking[d])) for d in DATES]
book8 = list(booking[END])[:8]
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
# 所有并列第 5 的题材都列出来，避免截断同样有 12 部的类别。
leading = sorted(((k, n) for k, n in genres.items() if n >= 12), key=lambda item: (-item[1], item[0]))
leading_total = sum(n for _, n in leading)
assert [n for _, n in leading] == [26, 20, 20, 13, 12, 12, 12]
assert len(audit) == 21 and len(excluded) == 5
assert {(i['date'], i['rank']) for i in excluded} == {
    (DATES[2], 47), (DATES[4], 46), (DATES[4], 60), (DATES[4], 95), (DATES[5], 9)}
assert len(titles) == sum(genres.values()) == 189 and len(full) == 40
assert len(ever_top) == 24 and len(swaps) == 7 and len(held) == 3 and held == both
assert len(faces) == 106 and set(swaps) == set(sun) & faces
assert scores == {9: 37, 10: 63}
assert [booking[END][t]['rank'] for t in book8] == list(range(1, 9))
assert bookleaders == ['持械入宋：第十三季'] * 7
leader_values = series(bookleaders[0], booking, 'metric_value')
assert leader_values == [2502, 3163, 3455, 3732, 3844, 3965, 3400]

def movers_on_tuesday(monday, tuesday):
    # 只在连续两天都有名次的剧中取升幅前二。先入选，再排除已在前十的剧，不顺延。
    gains = {t: monday[t]['rank'] - tuesday[t]['rank'] for t in monday.keys() & tuesday.keys()}
    order = sorted(gains, key=lambda t: (-gains[t], t))
    assert gains[order[1]] > max(0, gains[order[2]]), '升幅第二名并列或未上升，需重新核定样本'
    return gains, order


def look_back():
    assert MON.weekday() == 0 and len(past) == len(past_audit) == LOOKBACK * 7
    observations = []
    for offset in range(0, len(PAST_DAYS), 7):
        days = PAST_DAYS[offset:offset+7]
        assert days[-1] < START
        changes, order = movers_on_tuesday(past[days[0]], past[days[1]])
        for t in order[:2]:
            ranks = [past[day][t]['rank'] if t in past[day] else None for day in days]
            eligible = ranks[1] > 10
            reaches = [day for day, r in zip(days[2:], ranks[2:]) if r is not None and r <= 10]
            observations.append({
                '周一': days[0], '剧名': t, '两日均在榜': len(changes), '上升名次': changes[t],
                '七天名次': ranks, '计入': eligible,
                '周三至周日首次进前十': reaches[0] if eligible and reaches else None,
            })
    return observations


observations = look_back()
samples = [o for o in observations if o['计入']]
hits = [o for o in samples if o['周三至周日首次进前十']]
assert len({o['剧名'] for o in samples}) == len(samples)
assert (len(observations), len(samples), len(hits)) == (28, 26, 6)
last_fast, last_other = observations[-2:]
assert last_fast['剧名'] == '一书解尽天下忧第三季'
assert last_fast['七天名次'] == [97, 51, 71, 85, 99, None, None]
assert last_other['剧名'] == '七零满仓过寒冬，我在林场狂炫肉'
assert last_other['七天名次'] == [95, 56, 36, 27, 16, 12, 13]
assert series(last_other['剧名'])[:2] == [11, 9] and last_other['周三至周日首次进前十'] is None
gains, movers = movers_on_tuesday(hot[START], hot[DATES[1]])
focus, second = movers[:2]
assert len(gains) == 85 and [gains[t] for t in movers[:3]] == [56, 15, 11]
assert focus == '豪情在天：我觉醒SSS异能' and second == '刚当兽医动物全来告状了'
assert series(focus) == [87, 31, 23, 18, 11, 9, 9]
assert series(second) == [84, 69, 65, 60, 64, 81, None]
assert {t for t in list(hot[START])[50:] if t in ever_top} == {focus}
weekend_only = [t for t in sun if not any(series(t)[:5])]
assert len(weekend_only) == 6 and set(swaps) - set(weekend_only) == {focus}
values = series(focus, hot, 'metric_value')
tenth = [hot[day][ts[9]]['metric_value'] for day, ts in zip(DATES, top)]
gaps = [v - threshold for v, threshold in zip(values, tenth)]
second_values = series(second, hot, 'metric_value')
second_gaps = [v - n if v is not None else None for v, n in zip(second_values, tenth)]
assert gaps[:4] == [-1071, -542, -448, -317] and second_gaps[:2] == [-1055, -853]
assert values[-3:] == [6125, 6418, 6618] and gaps[-3:] == [-13, 15, 4]
alias = {
    '废土黑作坊：从造一级弹开始第四季': '废土黑作坊 第四季',
    '天物觉醒：我能刻印一切魔法': '天物觉醒',
    '豪情在天：我觉醒SSS异能': '豪情在天',
}
assert set(alias) <= set(sun) and len({alias.get(t, t) for t in sun}) == 10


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
        put(58, 203, headline, 56, INK, 'title', limit=965)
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
    header(1, '周榜热播', '连升三天，一部第 9，一部跌出百强',
           f'短剧工程 · 红果短剧榜  /  {len(titles)} 部进过热播百强，{len(full)} 部七天全勤')
    d.rounded_rectangle((60, 295, 1020, 565), 16, fill=INK)
    put(88, 321, '周二升幅前两名', 34, GOLD, 'bold')
    put(990, 327, f'只比较周一、周二都在百强的 {len(gains)} 部剧', 26, WHITE, 'body', 'right')
    for x, label in [(90, '剧名'), (585, '周一'), (696, '周二'), (811, '升幅'), (945, '周日')]:
        put(x, 383, label, 27, WHITE, 'body', 'left' if x == 90 else 'center')
    d.line((90, 423, 990, 423), '#636456', 2)
    for i, t in enumerate(movers[:2]):
        y = 442 + i * 62
        put(90, y, t, 32, WHITE, 'bold', limit=440)
        for x, rank in zip((585, 696), series(t)[:2]):
            num(x, y, rank, 34, WHITE, 'center')
        num(811, y, f'+{gains[t]}', 34, WHITE, 'center')
        outcome = series(t)[-1]
        put(945, y-2, f'第 {outcome}' if outcome else '出榜', 35, GOLD, 'bold', 'center')
    put(60, 593, f'此前 {LOOKBACK} 周', 32, RUST, 'bold')
    put(250, 595, f'每周取升幅前二，共 {len(observations)} 部，去掉周二已进前十的 {len(observations)-len(samples)} 部', 28, SOFT, limit=770)
    put(60, 643, f'剩下 {len(samples)} 部里，只有 {len(hits)} 部在当周余下五天进过前十', 37, INK, 'bold', limit=960)
    put(60, 720, '全勤剧前十', 34, INK, 'title')
    put(272, 726, '按七天平均名次排序', 26, SOFT)
    put(838, 726, '平均名次', 26, SOFT, 'bold', 'right')
    put(1020, 726, '平均指数', 26, SOFT, 'bold', 'right')
    line(770, RUST, 3)
    for i, t in enumerate(weekly):
        y = 789 + 52*i
        c = RUST if i < 3 else SOFT
        num(100, y, f'{i+1:02}', 28, c)
        put(127, y, t, min(31, int(576 / len(t))), INK, 'bold', limit=577)
        num(838, y, f'{avg(t):.1f}', 30, c)
        num(1020, y, f'{avg(t, "metric_value"):,.0f}', 30)
        if i < 9:
            line(y+40, LINE, 1)
    return footer(1, '全勤指每天都进热播百强。非红果官方排名，热播指数不等于播放量。')


def page2():
    def rank_cells(t, y, compare=False):
        for i, rank in enumerate(series(t)):
            x = 517 + 78*i
            if rank is None:
                d.line((x-8, y+15, x+8, y+15), '#7E766A', 3)
                continue
            if compare and i == 4:
                c = TEAL if t == focus else RUST
                num(x, y-2, rank, 33, c, 'center')
                d.line((x-24, y+36, x+24, y+36), c, 3)
                continue
            if rank <= 10:
                bg = TEAL if rank <= 3 else '#DCE9DF'
                d.rounded_rectangle((x-33, y-11, x+33, y+41), 8, fill=bg)
            num(x, y+1, rank, 29, WHITE if rank <= 3 else TEAL if rank <= 10 else SOFT, 'center')

    header(2, '前十换血', '周日前十，有 6 部周末才进百强',
           '与周一相比换了 7 席。换进来的剧里，只有《豪情在天》周一就在榜。')
    put(60, 302, '周日前十', 35, INK, 'title')
    put(250, 309, '部分剧名简写', 26, SOFT)
    for i, day in enumerate(SLOT):
        put(517 + 78*i, 306, '周'+day, 28, SOFT, 'bold', 'center')
    line(357, TEAL, 3)
    for j, t in enumerate(sun):
        y = 381 + j*60
        if t in faces:
            d.ellipse((62, y+9, 77, y+24), fill=RUST)
        put(94, y+1, alias.get(t, t), 28, INK, 'bold', limit=377)
        rank_cells(t, y)
    line(973)
    d.ellipse((62, 1003, 77, 1018), fill=RUST)
    put(92, 998, '本期首次收录', 26, SOFT)
    for x, bg, label in [(331, TEAL, '前三'), (492, '#DCE9DF', '第 4 至 10 名')]:
        d.rounded_rectangle((x, 999, x+27, 1023), 4, fill=bg)
        put(x+42, 998, label, 25, SOFT)
    put(1019, 998, '短横线表示未进百强', 25, SOFT, 'body', 'right')
    d.rounded_rectangle((42, 1057, 1038, 1295), 16, '#F0E7D5')
    put(73, 1086, '周五，一部升，一部跌', 33, INK, 'bold', limit=409)
    for i, day in enumerate(SLOT):
        put(517 + 78*i, 1090, '周'+day, 27, RUST if i == 4 else SOFT, 'bold', 'center')
    for j, t in enumerate((focus, second)):
        y = 1162 + 67*j
        put(75, y, alias.get(t, t), 30, INK, 'bold', limit=395)
        rank_cells(t, y, compare=True)
    return footer(2, '红点指此前 41 期周榜前 50 和 104 期日榜前 100 均未收录，不代表新上线。')


def page3():
    header(3, '预约与题材', f'预约值降了 {leader_values[-2] - leader_values[-1]}，还是第一',
           '《持械入宋》第十三季，周六预约值 3,965，周日降至 3,400。')
    d.rounded_rectangle((60, 277, 1020, 508), 16, fill=INK)
    put(87, 301, '《持械入宋》第十三季  /  连续七天预约第一', 30, GOLD, 'bold')
    for j, v in enumerate(leader_values):
        x = 142 + j*132
        h = round(60*v/max(leader_values))
        d.rectangle((x-43, 425-h, x+43, 425), GOLD if j >= 5 else '#87AC9C')
        put(x, 439, '周'+SLOT[j], 24, WHITE, 'body', 'center')
        num(x, 471, f'{v:,}', 26, GOLD if j >= 5 else WHITE, 'center')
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
    put(60, 1043, '全周热播题材（至少 12 部）', 32, INK, 'title')
    put(1020, 1050, f'共 {leading_total} 部，占 {leading_total/len(titles):.1%}', 26, SOFT, 'body', 'right')
    line(1093, RUST, 3)
    for i, (genre, n) in enumerate(leading):
        x, y = 60 + (i//4)*506, 1113+(i%4)*50
        put(x, y, genre, 27, INK, 'bold')
        d.rounded_rectangle((x+139, y+5, x+364, y+23), 8, fill='#E6DFD2')
        d.rounded_rectangle((x+139, y+5, x+139+round(225*n/leading[0][1]), y+23), 8, fill=RUST)
        num(x+450, y, n, 28, RUST)
    return footer(3, '全周 189 部按完整剧名去重，各季分开算。预约值单位未披露。')


def caption():
    blocks = [
        f'厂牌榜 {ISSUE} · {START}—{END[5:]}',
        '12月22日，《豪情在天》从第87跳到第31，一天升了56名。升幅第二的是《刚当兽医动物全来告状了》。两部剧都连升三天。',
        '周五，兽医那部开始往下掉，周日跌出百强。《豪情在天》周五冲到第11，离第十名只差13点。周末两天都排第9，周日只领先第十名4点。',
        '周二升得最快的两部，当周能进前十吗？',
        f'往前翻{LOOKBACK}周（9月14日至12月20日），每周只比周一、周二都在百强的剧。取升幅前两名，共28部。去掉周二已在前十的2部，余下{len(samples)}部里，只有{len(hits)}部在随后五天进过前十。',
        f'只看一周也会看走眼。12月15日，《一书解尽天下忧》第三季升了{last_fast["上升名次"]}名，周六就掉出百强。《七零满仓过寒冬》升了{last_other["上升名次"]}名，周六到了第12，次周二才爬到第9。',
        '下次做选题表，我会多留一栏“次周二名次”。周日还没进前十，先别急着划掉。',
        f'图三里，《持械入宋》第十三季连拿七天预约第一，周日预约值比周六少了{leader_values[-2]-leader_values[-1]}。',
        '据短剧工程收录的红果短剧榜复算。排名非红果官方发布，第三方综合指数不等于播放量。图文含AI生成内容。',
    ]
    text = '\n　\n'.join(blocks)
    assert text.endswith('图文含AI生成内容。')
    assert all(series(t)[0] > series(t)[1] > series(t)[2] > series(t)[3] for t in (focus, second))
    assert 400 <= len(text) <= 480 and all(t.strip() for t in blocks), len(text)
    return text


def preview(text):
    headline, *paragraphs = text.split('\n　\n')
    labels = ['两部剧连升三天后的周日名次与全勤前十', '周日前十及两部剧的七天名次对照', '持械入宋第十三季的预约值走势与热门题材']
    cards = ''.join(f'<a href="{path}"><img src="{path}" alt="{label}" width="1080" height="1440"></a>'
                    for path, label in zip(NAMES, labels))
    body = ''.join(f'<p>{escape(p)}</p>' for p in paragraphs)
    links = ''.join(f'<a href="{url_for(day, b)}">{day[5:]} {BOARDS[b][0]}</a>'
                    for b in (1, 3) for day in DATES)
    weeks = []
    for i in range(LOOKBACK):
        days = PAST_DAYS[7*i:7*i+7]
        rows = []
        for item in observations[2*i:2*i+2]:
            first = item['周三至周日首次进前十']
            result = ('周二已进前十，剔除' if not item['计入'] else
                      f'{first[5:]} 进入前十' if first else '当周余下五天未进前十')
            ranks = ''.join(f'<td>{r or "—"}</td>' for r in item['七天名次'])
            rows.append(f'<tr><th colspan="7">{escape(item["剧名"])} · 升 {item["上升名次"]} 名</th></tr>'
                        f'<tr>{ranks}</tr><tr><td colspan="7">{result}</td></tr>')
        dates = ''.join(f'<th><a href="{url_for(day, 1)}">{day[5:]}</a></th>' for day in days)
        weeks.append(f'<table><caption>第 {i+1} 周</caption><thead><tr>{dates}</tr></thead>'
                     f'<tbody>{"".join(rows)}</tbody></table>')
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
a{{color:{TEAL}}} footer p a{{margin-right:16px;display:inline-block}}
details{{margin-top:18px}} summary{{cursor:pointer;color:{TEAL};font-weight:600}}
table{{width:100%;table-layout:fixed;border-collapse:collapse;margin:18px 0 30px;text-align:center}}
caption{{text-align:left;color:{RUST};font-weight:700}} th,td{{padding:4px 0}}
thead th{{white-space:nowrap;font-size:clamp(11px,3.1vw,14px)}} tbody th{{background:{BG};padding:5px}}
td[colspan]{{color:{SOFT};padding-bottom:10px}}
@media(max-width:850px){{section{{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;gap:10px}}section a{{flex:0 0 96%;scroll-snap-align:start}}body{{padding-top:16px}}}}
</style></head><body>
<header><strong>一人短剧厂牌　/　厂牌榜 {ISSUE}</strong><small>贴图预览　·　点图查看原尺寸</small></header>
<main><section>{cards}</section><article><h1>{headline}</h1>{body}
<footer><strong>核对资料 · 不随贴图发布</strong>
<p>短剧工程将页面标为红果短剧榜，热播指数说明提及抖音榜单数据。本文只复算该站公开排名。</p>
<details><summary>本期热播榜与预约榜原页</summary><p>{links}</p></details>
<details><summary>查看前 14 周的 28 条记录和原榜</summary>
<p>按完整剧名和季次匹配。每周在周一、周二均进百强的剧中取周二升幅前两名。剔除周二已在前十的 2 部，不递补。
余下 {len(samples)} 部里，{len(hits)} 部在同一周的周三至周日进过前十。跨到下一周不计。点日期可查原榜，横线表示当天未进百强。</p>
{''.join(weeks)}</details></footer></article></main></body></html>"""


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
        'prepared_date': '2026-12-28', 'status': PENDING,
        'cadence': '周报第十期。上期 12 月 27 日晚补发，本期单次改到周三 14:00 现发，需管理员扫码。',
        'planned_publish_at': '2026-12-30T14:00:00+08:00',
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
            '周二较周一上升': {'两日都在百强': len(gains), '升幅前二': [
                {'剧名': t, '上升名次': gains[t], '七天名次': series(t)} for t in movers[:2]]},
            '此前14周升幅复算': {
                '起止': [PAST_DAYS[0], PAST_DAYS[-1]], '周数': LOOKBACK,
                '取样': '每周取周一、周二都在百强的剧中周二名次上升最多的两部。入选后剔除周二已进前十者，不递补。只看当周周三至周日。',
                '原始样本': len(observations), '已进前十剔除': len(observations)-len(samples),
                '计入': len(samples), '当周余下五天进过前十': len(hits), '逐周记录': observations,
                '跨周反例': {'剧名': last_other['剧名'], '本期七天名次': series(last_other['剧名']),
                         '说明': '12 月 22 日排第 9，超出 12 月 14 日至 20 日的观察期，未计入 6 部。'},
            },
            '周日前十中本周末才进百强': weekend_only,
            '逐日对照': [{'日期': day, '剧名': focus, '指数': v, '第十名': ls[9],
                       '第十名指数': threshold, '相差': v-threshold,
                       '对照剧': second, '对照剧指数': sv, '对照剧相差': sg}
                      for day, v, ls, threshold, sv, sg in zip(DATES, values, top, tenth, second_values, second_gaps)],
            '首尾对比': {'换入': swaps, '其中首次收录': [t for t in swaps if t in faces], '换出': left},
            '新面孔': {'历史采样期数': history, '周榜前50期数': 41, '日榜前100期数': 104,
                       '本期': len(faces), '七天全勤': len(faces & full)},
            '预约': {'逐日榜首': [[day, t, booking[day][t]['metric_value']] for day, t in zip(DATES, bookleaders)],
                   '周日前八': [[i, t, booking[END][t]['genre'], booking[END][t]['metric_value']]
                            for i, t in enumerate(book8, 1)]},
            '热播题材': dict(sorted(genres.items(), key=lambda item: (-item[1], item[0]))),
            '至少12部的题材占比': f'{leading_total}/{len(titles)} = {leading_total/len(titles):.1%}',
            '好评': f'12 月 27 日原榜只展示两个分值，9 分 {scores[9]} 部、10 分 {scores[10]} 部，未另排名。',
        },
        'data_quality': {
            'source_rows': sum(a['rows'] for a in audit),
            'named_rows': sum(len(r) for bd in data.values() for r in bd.values()),
            'excluded_from_title_comparisons': excluded,
            'by_board': {BOARDS[b][0]: sum(len(rows) for rows in data[b].values()) for b in data},
            'archive': audit,
            'historical_hot': {'source_rows': sum(a['rows'] for a in past_audit), 'archive': past_audit},
        },
        'data_notes': [
            '本期七张热播原页均标为红果短剧榜，指数说明提及抖音榜单数据。不可作红果官方排名或播放量解读。',
            '短剧工程第三方日榜。按完整剧名匹配，各季单列。全勤指七天都在热播百强，按平均名次升序，平均热播指数取整。',
            '升幅只比较周一和周二同时在热播百强的剧。周末才进百强只看本期窗口，未据此推断上线时间。',
            '图二红点只对照此前 41 期周榜前 50 和 104 期日榜前 100。热播指数差按每天实际第十名计算，指数不等于播放量。',
            '预约榜 5 行无标题，按原排名保留，不纳入剧名匹配。预约值单位未披露，周六至周日的差值不能解释为取消预约的人数。',
            '热播题材按完整剧名去重。3 类各有 12 部，一并列出。其他为原榜分类。',
        ],
        'sources': [r['url'] for r in audit + past_audit],
        'assets_source': '公众号/榜单/_gen_week_018.py',
        'verification': {'local': '7 天 × 3 榜，原始名次均为 1 至 100，逐行核对存档。另核对前 14 周的 98 张热播原榜共 9,800 行，排除周二已进前十者后复算 26 部。三张贴图已验证尺寸、字形与文本边界。',
                         'backend': None, 'published': None},
    }
    quality = info['data_quality']
    assert quality['named_rows'] + len(excluded) == quality['source_rows'] == 2100
    assert quality['historical_hot']['source_rows'] == 9800 and page.count('<table>') == LOOKBACK
    RECORD.write_text(json.dumps(info, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    assert json.loads(RECORD.read_text(encoding='utf-8')) == info
    print(RECORD.name, len(text), 'characters')
    print(text)


if __name__ == '__main__':
    prepare()
