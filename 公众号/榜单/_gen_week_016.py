#!/usr/bin/env python3
"""厂牌榜 016。只读取本地日榜，生成三张贴图、可粘贴文案与待发记录。"""
import json
import sqlite3
from collections import Counter
from datetime import date, timedelta
from io import BytesIO
from itertools import groupby

from PIL import Image, ImageDraw
from fontTools.ttLib import TTFont

import _gen_board as g
from fetch import BOARDS, url_for

ISSUE = '016'
MON = date(2026, 12, 7)
DATES = [(MON + timedelta(days=i)).isoformat() for i in range(7)]
START, END = DATES[0], DATES[-1]
PREFIX = f'榜{ISSUE}_'
NAMES = [PREFIX + f'贴图{i}_{label}_1080.png' for i, label in
         enumerate(['周榜热播', '周榜换血', '预约与题材'], 1)]
RECORD = g.OUT / (PREFIX + '编辑信息.json')
COPY = g.OUT / (PREFIX + '贴图文案.txt')
PENDING = '已备稿，未上传、未发表、未定时'
W, H = 1080, 1440
INK, RUST, TEAL = '#262922', '#AB3A25', '#196455'
BG, SOFT, LINE, GOLD = '#F7F3E9', '#655F55', '#D8D1C2', '#FFD299'
WHITE = '#FFFCF5'
SLOT = list('一二三四五六日')


def named_rows(rows, day, board, excluded):
    """先验原始名次，再剔除缺名行。保留来源名次，禁止下一名递补。"""
    if [r['rank'] for r in rows] != list(range(1, 101)):
        raise ValueError(f'{day} {BOARDS[board][0]} 原始名次不连续')
    named = {}
    for r in rows:
        title = (r['title'] or '').strip()
        if not title or title.startswith('（无标题'):
            # 本期唯一已核实的缺名在未引用的预约榜尾部。若来源补正，正常纳入。
            if (day, board, r['rank']) != ('2026-12-11', 3, 96):
                raise ValueError(f'{day} {BOARDS[board][0]} 第 {r["rank"]} 名缺名，需复核')
            excluded.append({
                'date': day, 'board': BOARDS[board][0], 'rank': r['rank'],
                'title': None, 'genre': r['genre'], 'listed_on': r['listed_on'],
                'metric_value': r['metric_value'], 'source': url_for(day, board),
                'reason': '原榜剧名为空，详情链接未指向具体剧目。保留该名次，不据邻日排名推定剧名。',
            })
            continue
        if title in named:
            raise ValueError(f'{day} {BOARDS[board][0]} 有重复剧名《{title}》')
        named[title] = r
    return named


def load(db_path=g.DB):
    db = sqlite3.connect(f'file:{db_path}?mode=ro', uri=True)
    db.row_factory = sqlite3.Row
    data, excluded = {}, []
    row_count = 0
    try:
        for b in (1, 2, 3):
            data[b] = {}
            for day in DATES:
                rows = list(db.execute('SELECT * FROM snapshot WHERE board=? AND edition_date=? ORDER BY rank', (b, day)))
                row_count += len(rows)
                data[b][day] = named_rows(rows, day, b, excluded)
        prior = {r[0] for r in db.execute(
            "SELECT DISTINCT title FROM snapshot WHERE board=1 AND edition_date<? "
            "AND trim(title)<>'' AND title NOT LIKE '（无标题%'", (START,))}
        archive_sizes = Counter(n for n, in db.execute(
            'SELECT COUNT(*) FROM snapshot WHERE board=1 AND edition_date<? GROUP BY edition_date', (START,)))
        assert archive_sizes == {50: 41, 100: 90}
        history = sum(archive_sizes.values())
        prev_date = (MON - timedelta(days=1)).isoformat()
        prev = dict(db.execute('SELECT title, rank FROM snapshot WHERE board=1 AND edition_date=?', (prev_date,)))
    finally:
        db.close()
    return data, prior, history, prev_date, prev, row_count, excluded


data, prior, history, prev_date, prev, row_count, excluded = load()
hot, rating, booking = (data[b] for b in (1, 2, 3))
named_count = sum(len(rows) for board in data.values() for rows in board.values())
assert row_count == named_count + len(excluded) == 2100
titles = set().union(*hot.values())
full = set.intersection(*(set(r) for r in hot.values()))
faces = titles - prior
top = [list(hot[day])[:10] for day in DATES]
sun = top[-1]
held = set.intersection(*map(set, top))
swaps = [t for t in sun if t not in top[0]]
new_sun = [t for t in swaps if t in faces]
old_sun = [t for t in swaps if t in prior]
dropped = [t for t in hot[START] if t not in hot[END]]
assert held == set(top[0]) & set(sun)
assert len(held) == 3 and len(new_sun) == 5 and len(old_sun) == 2
assert all(t in faces and all(t not in hot[d] for d in DATES[:5]) for t in sun[:3])
assert all(t in hot[START] for t in old_sun)
assert len(prev) == 100 and all(t in prev for t in old_sun)
assert '鬼域新序' in held and '鬼域新序' in prev and hot[END]['鬼域新序']['is_new'] == 1
assert not any(t in faces for t in held)
# 周一前十追踪去向，周日前十追溯来源。不能把前十换人和掉出百强混算。
left = [t for t in top[0] if t not in sun]
down = sorted((t for t in left if t in hot[END]), key=lambda t: hot[END][t]['rank'])
gone = [t for t in left if t not in hot[END]]
assert len(left) == len(swaps) == len(down) + len(gone) == 7
assert gone == ['万妖图录传之云州异客']
assert all(t in full for t in down)
assert sum(t in faces for t in sun) == len(new_sun)


def ranks(t, board=hot):
    return [board[d][t]['rank'] if t in board[d] else None for d in DATES]


def values(t, board=hot):
    return [board[d][t]['metric_value'] for d in DATES]


def avg(t):
    return sum(ranks(t)) / 7


weekly = sorted(full, key=lambda t: (avg(t), t))[:10]
assert len({avg(t) for t in weekly}) == 10
champ = weekly[0]
leaders = [ls[0] for ls in top]
runs = [(title, len(list(items))) for title, items in groupby(leaders)]
assert [n for t, n in runs] == [2, 3, 1, 1] and runs[1][0] == champ
assert len(set(leaders)) == 4
assert leaders[-2:] == ['满院亲戚全是上古大妖第九季', '魔神人生：弃子问天第五季']
assert champ == '贴地武夫，谁教他练剑起飞的！第一季'
assert ranks('灵葫仙缘：凡夫问道')[:5] == [2]*5 and ranks('鬼域新序')[-2:] == [10, 10]
climber = max((t for t in sun if t in full), key=lambda t: ranks(t)[0] - ranks(t)[-1])
path = ranks(climber)
assert climber == '师承家学，困厄自消' and path == [47, 28, 14, 10, 9, 9, 8]
assert ranks(gone[0]) == [10, 19, 25, 27, 35, 46, None]
assert set(sun) & faces & full == {climber}
assert all(len({r[t]['genre'] for r in hot.values() if t in r}) == 1 for t in titles)
genres = Counter(next(r[t]['genre'] for r in hot.values() if t in r) for t in titles)
six = sorted(genres.items(), key=lambda rec: (-rec[1], rec[0]))[:6]
six_total = sum(n for _, n in six)
book8 = [r for r in booking[END].values() if r['rank'] <= 8]
assert [r['rank'] for r in book8] == list(range(1, 9))
book1, book2 = [r['title'] for r in book8[:2]]
assert ranks(book1, booking) == [1] * 7
bookvals = values(book1, booking)
change = (bookvals[-1] / bookvals[0] - 1) * 100
third = leaders[0]
assert third in down and third.endswith('第三季') and book2 == third[:-3] + '第四季'
assert all(book2 in rows for rows in booking.values())
series = third.split('：')[0]
assert all(b > a for a, b in zip(values(book2, booking), values(book2, booking)[1:]))
scores = Counter(r['metric_value'] for r in rating[END].values())
assert set(scores) == {9, 10}
# 短标题仅用于图表狭列，保留季次。完整剧名见全勤榜、预约榜和编辑底稿。
alias = {
    '废土黑作坊：从造一级弹开始第三季': '废土黑作坊 第三季',
    '贴地武夫，谁教他练剑起飞的！第一季': '贴地武夫 第一季',
    '满院亲戚全是上古大妖第九季': '满院亲戚全是上古大妖 第九季',
    '魔神人生：弃子问天第五季': '魔神人生 第五季',
    '聚宝仙盆之杂灵根才是真BOSS第十八季': '聚宝仙盆 第十八季',
    '灵葫仙缘：凡夫问道': '灵葫仙缘',
}
assert set(alias) <= titles
assert len(set(alias.get(t, t) for t in sun)) == 10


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
    put(60, 1384, '短剧工程 · 第三方数据', 23, SOFT)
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
    header(1, '周榜热播', f'前十换了 {len(left)} 席，只有 {len(gone)} 部跌出百强',
           f'红果短剧热播榜  /  全周 {len(titles)} 部进过百强，{len(full)} 部七天全勤')
    d.rounded_rectangle((60, 300, 1020, 589), 16, fill=INK)
    put(94, 331, '周一前十', 28, GOLD, 'bold')
    put(473, 331, '周日名次', 28, GOLD, 'bold')
    d.line((94, 377, 984, 377), '#616252', 2)
    for j, (items, label) in enumerate([(held, '留在前十'), (down, '排第 11 至 100 名'), (gone, '跌出百强')]):
        y = 404 + j * 65
        num(95, y-2, len(items), 38, GOLD, 'left')
        put(132, y, '部' + label, 31, WHITE, 'bold', limit=310)
        if j == 2:
            detail = f'《{gone[0]}》未上榜'
        else:
            detail = '第 ' + '、'.join(str(r) for r in sorted(hot[END][t]['rank'] for t in items)) + ' 名'
        put(473, y, detail, 31, WHITE, 'bold', limit=520)
    put(60, 623, '全勤剧前十', 36, INK, 'title')
    put(282, 633, f'{len(full)} 部全勤剧按平均名次排序', 25, SOFT)
    put(838, 632, '平均名次', 25, SOFT, 'bold', 'right')
    put(1020, 632, '平均指数', 25, SOFT, 'bold', 'right')
    line(682, RUST, 3)
    for i, t in enumerate(weekly):
        y = 706 + 56*i
        c = RUST if i < 3 else SOFT
        num(100, y, f'{i+1:02}', 28, c)
        put(127, y, t, 31, INK, 'bold', limit=577)
        num(838, y, f'{avg(t):.1f}', 30, c)
        num(1020, y, f'{sum(values(t))/7:,.0f}', 30)
        if i < 9:
            line(y+43, LINE, 1)
    return footer(1, '全勤指每天都进热播百强。周榜由本号复算，热播指数不等于播放量。')


def page2():
    header(2, '前十换血', f'周日前十里，有 {len(new_sun)} 张新面孔',
           f'周日的前三名，周五都没进百强。周日第 {path[-1]} 名，周一还排在第 {path[0]}。')
    put(60, 302, '周日前十', 35, INK, 'title')
    put(250, 311, '剧名用简称', 24, SOFT)
    for i, day in enumerate(SLOT):
        put(517 + 78*i, 306, '周'+day, 26, SOFT, 'bold', 'center')
    line(357, TEAL, 3)
    for j, t in enumerate(sun):
        y = 384 + j*65
        if t in faces:
            d.ellipse((62, y+9, 77, y+24), fill=RUST)
        put(94, y+1, alias.get(t, t), 28, INK, 'bold', limit=377)
        for i, r in enumerate(ranks(t)):
            x = 517 + 78*i
            if r is not None and r <= 10:
                bg = TEAL if r <= 3 else '#DCE9DF'
                d.rounded_rectangle((x-33, y-11, x+33, y+41), 8, fill=bg)
            num(x, y+1, r or '-', 29, WHITE if r and r <= 3 else
                TEAL if r and r <= 10 else SOFT if r else '#7E766A', 'center')
    line(1030)
    d.ellipse((62, 1063, 77, 1078), fill=RUST)
    put(92, 1058, '本周首次收录', 26, SOFT)
    for x, bg, label in [(331, TEAL, '前三'), (492, '#DCE9DF', '第 4 至 10 名')]:
        d.rounded_rectangle((x, 1059, x+27, 1083), 4, fill=bg)
        put(x+42, 1058, label, 25, SOFT)
    put(1019, 1058, '短横线表示未进百强', 25, SOFT, 'body', 'right')
    d.rounded_rectangle((60, 1120, 1020, 1286), 16, '#E5EEE5')
    put(88, 1149, f'换入的 {len(swaps)} 部里，{len(old_sun)} 部此前就上过榜', 32, TEAL, 'bold')
    put(988, 1154, '12 月 6 日 → 13 日', 26, TEAL, 'body', 'right')
    for j, t in enumerate(old_sun):
        x = 88 + 476*j
        a, b = prev[t], ranks(t)[-1]
        put(x, 1217, f'{t}   {a} 名 → {b} 名', 28, INK, 'bold')
    return footer(2, f'全周 {len(titles)} 部中，{len(faces)} 部在此前 {history} 期热播记录里未出现。分季统计。')


def page3():
    header(3, '预约与题材', f'《{series}》第四季预约值连涨六天',
           f'第三季热播从第 1 降到第 {ranks(third)[-1]}，第四季预约从第 {ranks(book2, booking)[0]} 升到第 {ranks(book2, booking)[-1]}。')
    d.rounded_rectangle((60, 274, 1020, 499), 16, fill=INK)
    put(85, 299, f'《{series}》', 26, GOLD, 'bold')
    for i, day in enumerate(SLOT):
        put(356 + i*101, 298, '周'+day, 25, WHITE, 'body', 'center')
    for j, (label, seq) in enumerate([('第三季热播名次', ranks(third)),
                                      ('第四季预约名次', ranks(book2, booking)),
                                      ('第四季预约值', values(book2, booking))]):
        y = 349 + j*51
        color = GOLD if j == 2 else WHITE
        put(92, y, label, 27, color, 'bold')
        for i, val in enumerate(seq):
            num(356 + i*101, y, f'{val:,}', 27, color, 'center')
    put(60, 535, f'{int(END[5:7])} 月 {int(END[8:])} 日预约榜', 36, INK, 'title')
    put(740, 541, '题材', 26, SOFT, 'bold')
    put(1020, 541, '预约值', 26, SOFT, 'bold', 'right')
    line(589, TEAL, 3)
    for i, r in enumerate(book8):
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
    return footer(3, '热播、预约分榜计名次。预约值单位未披露，无法换算成预约人数。')


def caption():
    blocks = [
        f'厂牌榜 {ISSUE} · {START}—{END[5:]}',
        f'12月7日到13日，红果短剧热播榜前十换了{len(left)}席。跌出前十的{len(left)}部剧，周日还有{len(down)}部在百强。'
        f'周一的冠军《{series}》第三季，周日排第{ranks(third)[-1]}。',
        f'周一前十里，唯一跌出百强的是《{gone[0]}》。它周一排第{ranks(gone[0])[0]}，周二跌到第{ranks(gone[0])[1]}，'
        f'周六还在第{ranks(gone[0])[5]}。如果只追前十，周二到周六这五天就都漏掉了。',
        f'再看补进前十的{len(swaps)}部。往前多翻一天，12月6日《{old_sun[0]}》排第{prev[old_sun[0]]}，'
        f'《{old_sun[1]}》排第{prev[old_sun[1]]}。另{len(new_sun)}部在本号此前{history}期热播记录里都没出现过，图二用红点标了出来。',
        f'这{len(new_sun)}部里，只有《{climber}》七天全勤，从周一第{path[0]}升到周日第{path[-1]}。'
        '周日的前三名，周五都还没进百强。',
        '《鬼域新序》在13日的原榜上标了“新”，为什么图二没有红点？'
        f'12月6日它就排第{prev["鬼域新序"]}，接下来七天的名次是{"、".join(map(str, ranks("鬼域新序")))}，一天都没离开前十。',
        f'再看预约榜。《{series}》第四季从第{ranks(book2, booking)[0]}升到第{ranks(book2, booking)[-1]}，'
        f'预约值从{values(book2, booking)[0]:,}涨到{values(book2, booking)[-1]:,}。'
        f'《{book1}》七天都排第一，周日预约值{bookvals[-1]:,}，比周一的{bookvals[0]:,}高{change:.1f}%。',
        '本号按短剧工程12月7日至13日的日榜复算，非平台官方排名。按完整剧名比对，不同季分开算。'
        '早期按周采样，部分期次只列前50，首次收录不代表新上线。图文含AI生成内容。',
    ]
    text = '\n　\n'.join(blocks)
    assert len(text) <= 600 and all(t.strip() for t in blocks)
    return text


def prepare():
    if RECORD.exists():
        old = json.loads(RECORD.read_text(encoding='utf-8'))
        if old.get('status') != PENDING or old.get('draft_id') or old.get('published_url'):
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
    info = {
        'form': '贴图（图片消息）',
        'issue': ISSUE, 'edition_window': f'{START}~{END}',
        'prepared_date': '2026-12-14', 'status': PENDING,
        'cadence': '周报第八期。按惯例周一 14:00 现发，本次仅备稿。',
        'title_optional': None, 'title_note': '标题栏留空，描述首行作标题。段间保留全角空格行。',
        'description_chars': len(text), 'description_chars_note': '含首行、标点、换行与段间全角空格，按本号短项控制在600字符以内。',
        'description': text, 'copy_file': COPY.name,
        'images': NAMES, 'image_spec': '1080×1440，3:4，按文件编号 1、2、3 顺序上传',
        'image_bytes': [(g.OUT / name).stat().st_size for name in NAMES],
        'planned_settings': {'creation_source': '含AI生成内容', 'group_notification': False, 'scheduled': False, 'original': False},
        'draft_id': None, 'scheduled_at': None, 'published_at': None, 'published_url': None,
        'key_data': {
            '热播': {'去重剧名': len(titles), '七天全勤': len(full), '七天均在前十': [t for t in weekly if t in held],
                   '周一在百强且周日不在': len(dropped), '其中周一名次最靠前的五部': dropped[:5]},
            '周一前十去向': {t: ranks(t) for t in top[0]},
            '周一前十分组': {'仍在前十': len(held), '第11至100名': len(down), '未进百强': len(gone)},
            '榜首': [{'日期': day, '剧名': t, '热播指数': hot[day][t]['metric_value']} for day, t in zip(DATES, leaders)],
            '全勤前十': [{'剧名': t, '七天名次': ranks(t), '平均名次': round(avg(t), 1),
                       '平均指数': round(sum(values(t))/7)} for t in weekly],
            '周日前十逐日名次': {t: ranks(t) for t in sun},
            '首尾对比': {'换入': swaps, '其中新面孔': new_sun, '上周日百强名次': {t: prev[t] for t in old_sun}},
            '新面孔': {'历史采样期数': history, '本期': len(faces), '七天全勤': len(faces & full)},
            '分季对照': {'热播剧名': third, '热播名次': ranks(third),
                       '预约剧名': book2, '预约名次': ranks(book2, booking), '预约值': values(book2, booking)},
            '预约': {'七日冠军': book1, '每日预约值': bookvals, '首末变化': f'{change:+.1f}%',
                   '周日第二名': book2,
                   '周日前八': [[r['rank'], r['title'], r['genre'], r['metric_value']] for r in book8]},
            '热播题材前六': dict(six), '前六占比': f'{six_total}/{len(titles)} = {six_total / len(titles):.1%}',
            '好评': f'12 月 13 日仅两档，9 分 {scores[9]} 部、10 分 {scores[10]} 部，未另做排名。',
        },
        'data_quality': {
            'source_rows': row_count, 'named_rows': named_count,
            'excluded_from_title_comparisons': excluded,
            'by_board': {BOARDS[b][0]: sum(len(rows) for rows in data[b].values()) for b in data},
        },
        'data_notes': [
            '短剧工程的红果短剧榜为第三方数据。全勤指七天均在热播前百，周榜按七天平均名次升序，平均热播指数取整展示。',
            f'周一前十中只有一部在周日跌出百强。周一百强中周日不在榜的共有{len(dropped)}部，分母不同。',
            '从周二到周六，《万妖图录传之云州异客》依次排第19、25、27、35、46。五次均在前十以外、百强以内。',
            '12 月 13 日短剧工程给《鬼域新序》标了“新”，本号逐日核查后未将它列入新面孔，不推断该标识的含义。',
            '逐日名次按周一至周日排列，空值表示当日未进百强。七席变动只比首尾两天，另核实三部留榜剧整周未掉出前十。',
            f'新面孔按热播归档中 {START} 前的完整剧名比对。早期有周采样和仅列前 50 的期次。不同季单列，不按原站“新”标识判断。',
            '预约榜只比较逐日榜首和《废土黑作坊》第四季，另列周日前八。所引用的每行都有原始剧名和名次。',
        ],
        'sources': [url_for(day, b) for day in DATES for b in (1, 2, 3)] + [url_for(prev_date, 1)],
        'assets_source': '公众号/榜单/_gen_week_016.py',
        'verification': {'local': f'7 天 × 3 榜，原始名次均为 1 至 100。{row_count} 条中有 {named_count} 条具名。三张 PNG 已核验尺寸、字形和文本边界。',
                         'backend': None, 'published': None},
    }
    RECORD.write_text(json.dumps(info, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    assert json.loads(RECORD.read_text(encoding='utf-8'))['description'] == text
    print(RECORD.name, len(text), 'characters')
    print(text)


if __name__ == '__main__':
    prepare()
