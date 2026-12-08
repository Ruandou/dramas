#!/usr/bin/env python3
"""「厂牌榜」周榜（015）三张贴图：热播全勤 / 换血 / 预约与题材。

窗口 2026-11-30—12-06（7 个采样日）。数据来自 data/bangdan.sqlite。
文案里的数字全部由 SQL 现算，不沿用上期硬编码。
运行：/usr/local/bin/python3 _gen_week_015.py
"""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _gen_board as g
from PIL import Image, ImageDraw
from fontTools.ttLib import TTFont

ISSUE = '015'
START, END = '2026-11-30', '2026-12-06'
BOOKING_START = START
W, H = 1080, 1440


def wrap_title(d, title, limit=640):
    return g.fit(d, title, 28, 'bold', limit)


def week_rows(limit=10):
    return g.query(
        "SELECT title, COUNT(DISTINCT edition_date) d, AVG(rank) ar, MIN(rank) br, "
        "AVG(metric_value) av, genre FROM snapshot WHERE board=1 "
        "AND edition_date BETWEEN ? AND ? GROUP BY title "
        "ORDER BY d DESC, ar ASC LIMIT ?", (START, END, limit))


def new_faces(limit=8):
    return g.query(
        "SELECT s.title, MIN(s.rank) br, COUNT(DISTINCT s.edition_date) d, MIN(s.edition_date) f "
        "FROM snapshot s WHERE s.board=1 AND s.edition_date BETWEEN ? AND ? "
        "AND s.title NOT IN (SELECT title FROM snapshot WHERE board=1 AND edition_date < ?) "
        "GROUP BY s.title ORDER BY br ASC LIMIT ?", (START, END, START, limit))


def dropped(limit=5):
    return g.query(
        "SELECT rank, title FROM snapshot WHERE board=1 AND edition_date=? "
        "AND title NOT IN (SELECT title FROM snapshot WHERE board=1 AND edition_date=?) "
        "ORDER BY rank LIMIT ?", (START, END, limit))


def dropped_count():
    return g.query(
        "SELECT COUNT(*) FROM snapshot WHERE board=1 AND edition_date=? "
        "AND title NOT IN (SELECT title FROM snapshot WHERE board=1 AND edition_date=?)",
        (START, END))[0][0]


def total_titles():
    return g.query(
        "SELECT COUNT(DISTINCT title) FROM snapshot WHERE board=1 "
        "AND edition_date BETWEEN ? AND ?", (START, END))[0][0]


def full_count():
    return g.query(
        "SELECT COUNT(*) FROM (SELECT title FROM snapshot WHERE board=1 "
        "AND edition_date BETWEEN ? AND ? GROUP BY title "
        "HAVING COUNT(DISTINCT edition_date)=7)", (START, END))[0][0]


def new_face_count():
    return g.query(
        "SELECT COUNT(DISTINCT title) FROM snapshot WHERE board=1 "
        "AND edition_date BETWEEN ? AND ? AND title NOT IN "
        "(SELECT title FROM snapshot WHERE board=1 AND edition_date < ?)",
        (START, END, START))[0][0]


def top10_new_faces():
    return g.query(
        "SELECT COUNT(*) FROM (SELECT title FROM snapshot WHERE board=1 "
        "AND edition_date=? ORDER BY rank LIMIT 10) t "
        "WHERE title NOT IN (SELECT title FROM snapshot WHERE board=1 AND edition_date < ?)",
        (END, START))[0][0]


def top10_overlap():
    start = {r[0] for r in g.query(
        "SELECT title FROM snapshot WHERE board=1 AND edition_date=? ORDER BY rank LIMIT 10", (START,))}
    end = {r[0] for r in g.query(
        "SELECT title FROM snapshot WHERE board=1 AND edition_date=? ORDER BY rank LIMIT 10", (END,))}
    return len(start & end)


def new_face_full_count():
    return g.query(
        "SELECT COUNT(*) FROM (SELECT title FROM snapshot WHERE board=1 "
        "AND edition_date BETWEEN ? AND ? AND title NOT IN "
        "(SELECT title FROM snapshot WHERE board=1 AND edition_date < ?) "
        "GROUP BY title HAVING COUNT(DISTINCT edition_date)=7)",
        (START, END, START))[0][0]


def new_face_best_full():
    return g.query(
        "SELECT title, AVG(rank) ar FROM snapshot WHERE board=1 "
        "AND edition_date BETWEEN ? AND ? AND title NOT IN "
        "(SELECT title FROM snapshot WHERE board=1 AND edition_date < ?) "
        "GROUP BY title HAVING COUNT(DISTINCT edition_date)=7 ORDER BY ar LIMIT 1",
        (START, END, START))[0]


def single_day_peak():
    return g.query(
        "SELECT edition_date, title, metric_value FROM snapshot WHERE board=1 "
        "AND edition_date BETWEEN ? AND ? ORDER BY metric_value DESC LIMIT 1",
        (START, END))[0]


def champ_days_at_top():
    return g.query(
        "SELECT COUNT(*) FROM snapshot WHERE board=1 AND rank=1 "
        "AND edition_date BETWEEN ? AND ? AND title=?", (START, END, week_rows(1)[0][0]))[0][0]


def daily_champs():
    from datetime import date, timedelta
    out = []
    lo = date.fromisoformat(START)
    for i in range((date.fromisoformat(END) - lo).days + 1):
        d = (lo + timedelta(days=i)).isoformat()
        r = g.query("SELECT title, metric_value FROM snapshot WHERE board=1 "
                    "AND edition_date=? ORDER BY rank LIMIT 1", (d,))[0]
        out.append((d[5:], r[0], r[1]))
    return out


def booking_start_top():
    rows = g.query(
        "SELECT title, metric_value FROM snapshot WHERE board=3 AND edition_date=? "
        "ORDER BY rank LIMIT 1", (BOOKING_START,))
    return rows[0] if rows else None


def booking_daily_top():
    from datetime import date, timedelta
    out = []
    lo = date.fromisoformat(BOOKING_START)
    for i in range((date.fromisoformat(END) - lo).days + 1):
        d = (lo + timedelta(days=i)).isoformat()
        r = g.query("SELECT title, metric_value FROM snapshot WHERE board=3 "
                    "AND edition_date=? ORDER BY rank LIMIT 1", (d,))[0]
        out.append((d[5:], r[0], r[1]))
    return out


def booking(limit=8):
    return g.query("SELECT rank, title, genre, metric_value FROM snapshot "
                   "WHERE board=3 AND edition_date=? ORDER BY rank LIMIT ?", (END, limit))


def booking_top8_genres():
    return g.query(
        "SELECT COUNT(DISTINCT genre) FROM (SELECT genre FROM snapshot WHERE board=3 "
        "AND edition_date=? ORDER BY rank LIMIT 8)", (END,))[0][0]


def genres(limit=6):
    return g.query("SELECT genre, COUNT(DISTINCT title) n FROM snapshot WHERE board=1 "
                   "AND edition_date BETWEEN ? AND ? GROUP BY genre ORDER BY n DESC, genre LIMIT ?",
                   (START, END, limit))


def ping_note():
    """好评榜不做的理由按本期末日实际档位生成，不沿用上期数字。"""
    rows = g.query('SELECT metric_value v, COUNT(*) n FROM snapshot WHERE board=2 AND edition_date=? '
                   'GROUP BY metric_value ORDER BY v ASC', (END,))
    assert len(rows) == 2, rows
    (lo, nlo), (hi, nhi) = rows
    return f'本号不做好评榜：{END[5:]} 仅 {lo} 分（{nlo} 部）与 {hi} 分（{nhi} 部）两档。'


def page(title, subtitle):
    g.BOXES.clear()
    im = Image.new('RGB', (W, H), g.PAPER)
    d = ImageDraw.Draw(im)
    d.rectangle((72, 44, 83, 66), fill=g.RUST)
    g.put(d, 100, 44, f'一人短剧厂牌 / 厂牌榜 {ISSUE}', 21, g.DIM, 'bold')
    g.put(d, W - 72 - d.textlength(f'{START}—{END}', font=g.font(20, 'number')), 44,
          f'{START}—{END}', 20, g.RUST, 'number')
    title_size = 46
    while title_size > 30 and d.textlength(title, font=g.font(title_size, 'title')) > W - 144:
        title_size -= 2
    g.put(d, 72, 92, title, title_size, g.INK, 'title')
    sub_size = 24
    while sub_size > 16 and d.textlength(subtitle, font=g.font(sub_size, 'body')) > W - 144:
        sub_size -= 1
    g.put(d, 72, 158, subtitle, sub_size, g.DIM)
    return im, d


def save(im, name, foot_lines):
    d = ImageDraw.Draw(im)
    y = H - 34 - 32 * len(foot_lines)
    d.line((72, y - 18, W - 72, y - 18), fill=g.LINE, width=2)
    for line in foot_lines:
        g.put(d, 72, y, line, 21, g.DIM)
        y += 32
    dest = g.OUT / name
    im.quantize(colors=192, method=Image.Quantize.MEDIANCUT,
                dither=Image.Dither.NONE).save(dest, optimize=True)
    print(name, im.size, f'{dest.stat().st_size / 1024:.1f} KB')


def check_glyphs():
    for (path, index), chars in g.GLYPHS.items():
        ff = TTFont(path, fontNumber=index)
        cmap = ff.getBestCmap()
        missing = sorted(c for c in chars if ord(c) not in cmap)
        ff.close()
        assert not missing, (path, index, missing)


def page1():
    champ = week_rows(1)[0]
    champ_days = champ_days_at_top()
    champs = daily_champs()
    champ_titles = Counter(t for _d, t, _v in champs)
    short = champ[0].split(chr(65306))[0]
    im, d = page(f'本周热播：{short} 7 天全勤，{champ_days} 天登顶',
                 f'7 个采样日 / {total_titles()} 部曾上榜 / {full_count()} 部全勤 / 按平均名次排序')
    y = 216
    rows = week_rows(10)
    for i, (title, days, ar, br, av, genre) in enumerate(rows, 1):
        g.row_badge(d, y, i, g.RUST if i <= 3 else '#a2988a')
        g.put(d, 124, y + 2, wrap_title(d, title, 560), 28, g.INK, 'bold', 700)
        g.put(d, 710, y + 6, f'{days} 天 · 均 {ar:.1f}', 21, g.DIM, 'body', 900)
        txt = f'{av:.0f}'
        g.put(d, 1008 - d.textlength(txt, font=g.font(28, 'number')), y + 3, txt, 28, g.RUST, 'number')
        if i < len(rows):
            d.line((124, y + 48, W - 72, y + 48), fill='#e6ded0', width=1)
        y += 56

    y += 14
    d.line((72, y + 24, W - 72, y + 24), fill=g.GOLD, width=3)
    g.put(d, 72, y - 8, '本周掉出前 100', 28, g.INK, 'title')
    g.put(d, 340, y, f'{START[5:]} 在榜 / {END[5:]} 不在（{dropped_count()} 部）', 20, g.DIM)
    y += 50
    for rank, title in dropped(5):
        g.row_badge(d, y, rank, '#a2988a')
        g.put(d, 124, y + 2, wrap_title(d, title, 560), 27, g.DIM, 'bold', 700)
        y += 50

    peak_d, peak_t, peak_v = single_day_peak()
    others = [(dd, t, v) for dd, t, v in champs if t != champ[0]]
    y += 16
    d.rounded_rectangle((72, y, 1008, y + 180), radius=12, fill=g.INK)
    g.put(d, 100, y + 16, '周冠看两把尺子', 21, '#bdb3a1')
    g.put(d, 100, y + 48,
          f'全勤 + 均名 {champ[2]:.1f} + 均指数 {champ[4]:,.0f}：{champ[0]}', 24, '#f0c588', 'bold', 960)
    g.put(d, 100, y + 86, f'单日最高 {peak_v:,}（{peak_d[5:]}，{peak_t}）', 23, '#f0c588', 'bold', 960)
    if others:
        od, ot, ov = others[-1]
        g.put(d, 100, y + 120, f'7 天 {len(champ_titles)} 个单日冠军：{champ[0]} {champ_days} 天。',
              20, '#bdb3a1', 'body', 960)
        g.put(d, 100, y + 150, f'{od} 换成 {ot} {ov:,}，本周首次上榜。', 20, '#bdb3a1', 'body', 960)
    else:
        g.put(d, 100, y + 120, f'7 天只有 {champ[0]} 一个单日冠军，共 {champ_days} 天登顶。',
              20, '#bdb3a1', 'body', 960)

    save(im, f'榜{ISSUE}_贴图1_周榜热播_1080.png', [
        f'口径：7 个采样日（{START[5:]}—{END[5:]}）平均名次与平均指数；指数为第三方转算。',
        '全勤＝7 天均在前 100；「均」为算术平均，不代表平台官方排名。',
    ])


def page2():
    best, best_ar = new_face_best_full()
    im, d = page(f'本周换血：{END[5:]} 前十 {top10_new_faces()} 席新面孔',
                 f'新面孔 {new_face_count()} 部 / {END[5:]} 前十 {top10_new_faces()} 席 / '
                 f'新面孔中 {new_face_full_count()} 部全勤')
    y = 216
    g.put(d, 72, y, '每日榜首', 30, g.INK, 'title')
    d.line((72, y + 46, W - 72, y + 46), fill=g.RUST, width=3)
    y += 66
    champs = daily_champs()
    for date, title, value in champs:
        g.put(d, 72, y + 2, date, 22, g.GOLD, 'number')
        g.put(d, 160, y + 1, wrap_title(d, title, 620), 24, g.INK, 'bold', 800)
        txt = f'{value}'
        g.put(d, 1008 - d.textlength(txt, font=g.font(24, 'number')), y + 2, txt, 24, g.RUST, 'number')
        if date != champs[-1][0]:
            d.line((160, y + 40, W - 72, y + 40), fill='#e6ded0', width=1)
        y += 46

    y += 18
    g.put(d, 72, y, '新面孔 TOP8', 30, g.INK, 'title')
    g.put(d, 300, y + 10, '本周首次出现 / 按最高名次', 21, g.DIM)
    d.line((72, y + 46, W - 72, y + 46), fill=g.TEAL, width=3)
    y += 66
    for title, br, days, first in new_faces(8):
        g.row_badge(d, y, br, g.TEAL if br <= 3 else '#a2988a')
        g.put(d, 124, y + 2, wrap_title(d, title, 560), 28, g.INK, 'bold', 700)
        g.put(d, 710, y + 6, f'{days} 天 · {first[5:]} 起', 21, g.DIM, 'body', 990)
        y += 52

    y += 10
    d.rounded_rectangle((72, y, 1008, y + 92), radius=12, fill='#e8f0ec')
    g.put(d, 100, y + 16, f'{START[5:]} 的前十，到 {END[5:]} 只剩 {top10_overlap()} 部。', 24, g.TEAL, 'bold', 960)
    g.put(d, 100, y + 56, f'新面孔里 {new_face_full_count()} 部 7 天全勤，{best} 均名 {best_ar:.1f}。',
          20, g.DIM, 'body', 960)

    save(im, f'榜{ISSUE}_贴图2_周榜换血_1080.png', [
        '新面孔＝本周之前从未进入过热播榜前 100 的剧；不等于新上线。',
        '按剧名字符串判定：同系列新季（如第三季、第七季）也单独算新面孔。',
        '榜单为第三方转算指数，非平台官方排名，不构成投资参考。',
    ])


def page3():
    bstart = booking_start_top()
    bend = booking(1)[0]
    b3 = booking(3)
    gs = genres(6)
    top6 = sum(n for _g, n in gs)
    total = total_titles()
    chg = (bend[3] - bstart[1]) / bstart[1] * 100
    champs = Counter(t for _d, t, _v in booking_daily_top())
    lead = '、'.join(f'{t.split(chr(65306))[0]} {n} 天'
                     for t, n in sorted(champs.items(), key=lambda kv: (-kv[1], kv[0])))
    im, d = page(f'预约榜首：{lead}',
                 f'预约值 {bstart[1]:,} → {bend[3]:,}（{chg:+.1f}%） / 榜首 7 天 {len(champs)} 部轮换 / 题材按本周去重')
    y = 216
    g.put(d, 72, y, '预约榜 TOP8', 30, g.INK, 'title')
    g.put(d, 300, y + 10, f'{END[5:]} / 当日预约值', 21, g.DIM)
    d.line((72, y + 46, W - 72, y + 46), fill=g.GOLD, width=3)
    y += 66
    for rank, title, genre, value in booking(8):
        g.row_badge(d, y, rank, g.GOLD if rank <= 3 else '#a2988a')
        g.put(d, 124, y + 2, wrap_title(d, title, 520), 27, g.INK, 'bold', 660)
        g.put(d, 670, y + 6, g.fit(d, genre, 20, 'body', 110), 20, g.DIM, 'body', 800)
        txt = f'{value}'
        g.put(d, 1008 - d.textlength(txt, font=g.font(27, 'number')), y + 3, txt, 27, g.GOLD, 'number')
        y += 54

    y += 14
    g.put(d, 72, y, '本周题材', 30, g.INK, 'title')
    g.put(d, 300, y + 10, '曾上榜去重剧数 / 前 6', 21, g.DIM)
    d.line((72, y + 46, W - 72, y + 46), fill=g.RUST, width=3)
    y += 66
    for i, (genre, n) in enumerate(gs, 1):
        g.row_badge(d, y, i, g.RUST if i <= 3 else '#a2988a')
        g.put(d, 124, y + 2, genre, 28, g.INK, 'bold', 740)
        txt = f'{n}'
        g.put(d, 1008 - d.textlength(txt, font=g.font(28, 'number')), y + 3, txt, 28, g.RUST, 'number')
        if i < 6:
            d.line((124, y + 46, W - 72, y + 46), fill='#e6ded0', width=1)
        y += 52

    y += 12
    d.rounded_rectangle((72, y, 1008, y + 158), radius=12, fill='#f7e9e3')
    word = '升' if chg > 0 else '降'
    g.put(d, 100, y + 14,
          f'{BOOKING_START[5:]} {bstart[0]} {bstart[1]:,} 登顶；{END[5:]} {bend[3]:,}，值{word} {abs(chg):.1f}%。',
          20, g.RUST, 'bold', 980)
    g.put(d, 100, y + 50,
          f'7 天榜首 {len(champs)} 部轮换：{lead}。',
          20, g.RUST, 'bold', 980)
    g.put(d, 100, y + 86,
          f'{END[5:]} 第二 {b3[1][3]:,}、第三 {b3[2][3]:,}；榜首题材 {bend[2]}，前八覆盖 {booking_top8_genres()} 个题材。',
          20, g.DIM, 'body', 980)
    g.put(d, 100, y + 120,
          f'{gs[0][0]} {gs[0][1]} 部占 {gs[0][1] / total * 100:.1f}%；前六合计 {top6} 部，占 {top6 / total * 100:.1f}%。',
          19, g.DIM, 'body', 980)

    save(im, f'榜{ISSUE}_贴图3_预约与题材_1080.png', [
        f'来源 duanjugongcheng.com/cn/bangdan/{END}，第三方转算指数。',
        f'预约对比用 {BOOKING_START[5:]} 与 {END[5:]}；预约值含义官方未说明，题材按本周曾上榜去重。',
        ping_note(),
    ])


if __name__ == '__main__':
    for fn in (page1, page2, page3):
        fn()
    check_glyphs()
    print(f'PASS: 字形覆盖、量宽、边界、不重叠；{len(g.BOXES)} 个文本框（末页）')
    print('done')
