"""按第 200 篇的公开查询快照绘制应用搜索对照图、双商店份额图、封面，并生成离线校样。"""
from functools import lru_cache
from pathlib import Path
from html import escape
from base64 import b64encode
import json
import re

from PIL import Image, ImageDraw, ImageFont
from _md2html import convert


ROOT = Path(__file__).resolve().parent
SNAP = json.loads((ROOT / "200_实测记录.json").read_text())
BRANDS = ("ReelShort", "DramaBox", "DramaWave")
TERMS = (*BRANDS, "short drama")
RESULTS = {term: SNAP[term]["results"] for term in TERMS}
SEARCH_TIME = SNAP["ReelShort"]["checked_at"][11:16]
# 扬帆出海 2026-12-10，2026 年 1—11 月 App Store 和 Google Play 两店合计。
# 以千分之一为单位，保证两端互补，图中金额仅指应用内付费。
ANDROID_DOWNLOAD, IOS_IAP = 817, 632
SHARES = ((1000 - ANDROID_DOWNLOAD, ANDROID_DOWNLOAD), (IOS_IAP, 1000 - IOS_IAP))
ART = ROOT / "200_图1_美区搜索对照_1080.png"
MIX = ROOT / "200_图2_下载与内购_1080.png"
COVER = ROOT / "封面_200_搜ReelShort_900x383.png"
PREVIEW = ROOT / "200_图文预览.html"
ARTICLE = ROOT.parent / "文章" / "200_发布版.md"
INK, SUB, LIGHT = "#101F2D", "#42596A", "#D4DDDD"
PAPER, WHITE, MINT = "#FAF8F2", "#FFFFFF", "#A4F5D6"
ORANGE, RED, GREEN = "#FF8058", "#B43D16", "#006854"


def ids(items):
    return [item["trackId"] for item in items]


def verify():
    a, b, c, other = [ids(RESULTS[key]) for key in TERMS]
    for term, size in zip(TERMS, (17, 18, 18, 19)):
        record = SNAP[term]
        assert len(set(ids(RESULTS[term]))) == len(RESULTS[term]) == size == record["resultCount"]
        assert record["http"] == 200 and record["checked_at"][11:16] == SEARCH_TIME
        assert record["url"] == ("https://itunes.apple.com/search?term=" +
                                 term.replace(" ", "%20") + "&country=us&entity=software&limit=20")
    assert a[:4] == b[:4] == [6445905219, 6670430706, 6504849169, 6448176203]
    assert c[:4] == [a[1], a[0], a[2], a[3]]
    assert other[:4] == [a[0], a[3], 6464002625, a[2]]
    assert len(set(a) & set(b) & set(c)) == 11 and len(set(a + b + c)) == 25
    assert len(set(a + b + c + other)) == 28
    assert RESULTS[BRANDS[0]][4]["primaryGenreName"] == "Lifestyle"
    assert 1636235979 not in a + b + c + other and SNAP["reel_id"]["resultCount"] == 0
    assert ids(SNAP["box_id"]["results"]) == [a[0]]
    assert SNAP["listing"]["show_name"] == SNAP["drama"]["show_name"]
    assert SNAP["drama"]["matched_numbers"] == list(range(1, 64))
    assert SNAP["drama"]["distinct_episode_links"] == 63
    assert SHARES == ((183, 817), (632, 368))


@lru_cache(None)
def face(size, kind):
    if kind in ("en", "heavy", "medium"):
        return ImageFont.truetype("/System/Library/Fonts/Avenir Next.ttc", size,
                                  index={"en": 0, "heavy": 8, "medium": 5}[kind])
    return ImageFont.truetype("/System/Library/Fonts/Hiragino Sans GB.ttc",
                              size, index=2 if kind == "bold" else 0)


def label(draw, x, y, text, size, color=INK, kind="bold", anchor="lt", bounds=(0, 1080)):
    font = face(size, kind)
    box = draw.textbbox((x, y), text, font=font, anchor=anchor)
    assert bounds[0] <= box[0] and box[2] <= bounds[1], (text, box, bounds)
    draw.text((x, y), text, color, font=font, anchor=anchor)


def short(item):
    return item["trackName"].replace("\xa0", " ").split(" - ")[0]


def chart():
    img = Image.new("RGB", (1080, 1350), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 1079, 225), fill=INK)
    label(d, 56, 43, "苹果美国区  /  公开应用搜索", 34, MINT)
    label(d, 1020, 45, "2026.12.14   " + SEARCH_TIME, 35, WHITE, "en", "rt")
    label(d, 52, 115, "搜三个品牌，前四款是同一批", 65, WHITE)
    # 三列均按 Apple Search API 的原始顺序展示，颜色只用来识别前两款。
    centers = (249, 568, 887)
    colors = {"DramaBox": ("#DBF1E8", GREEN), "DramaWave": ("#FFE4D7", RED)}
    for x, term in zip(centers, BRANDS):
        frame = (x-147, x+147)
        label(d, x, 287, term, 46, INK, "en", "mm", frame)
        label(d, x, 351, f"搜出 {len(RESULTS[term])} 款", 34, SUB, "regular", "mm", frame)
        d.line((x-147, 399, x+147, 399), fill=INK, width=4)
        for rank, item in enumerate(RESULTS[term][:4]):
            name, y = short(item), 466 + rank*112
            bg, fg = colors.get(name, ("#ECEDE9", INK))
            d.rounded_rectangle((x-147,y-47,x+147,y+47), radius=12, fill=bg)
            label(d, x, y, name, 44, fg, "en", "mm", frame)
    for rank in range(4):
        label(d, 49, 466+rank*112, str(rank+1), 40, SUB, "en", "mm")
    d.rectangle((46, 897, 1034, 1144), fill=INK)
    generic = RESULTS["short drama"]
    label(d, 83, 940, "只搜", 40, WHITE)
    label(d, 186, 942, "short drama", 44, MINT, "en")
    label(d, 997, 942, f"搜出 {len(generic)} 款", 36, WHITE, "regular", "rt")
    for rank, item in enumerate(generic[:4]):
        x = 175 + rank*244
        name = short(item)
        label(d, x, 1036, str(rank+1), 30, "#BFD1DC", "medium", "mm")
        label(d, x, 1087, name, 38, ORANGE if name=="ShortMax" else WHITE,
              "en", "mm", (x-118, x+118))
    label(d, 51, 1194, "图中仅展示每次返回的前四条。应用名有简写。", 35, SUB, "regular")
    label(d, 51, 1262, "本号实测  /  北京时间  /  上限 20 条，手机端顺序可能不同", 32, SUB, "regular")
    return img


def shares():
    img = Image.new("RGB", (1080, 1080), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 1079, 220), fill=INK)
    label(d, 58, 43, "ReelShort   /   2026 年 1—11 月", 36, MINT)
    label(d, 54, 113, "下载量和内购收入，哪端占得多？", 59, WHITE)
    for top, name, (ios, android) in zip((283, 547), ("下载量", "应用内付费收入"), SHARES):
        label(d, 60, top, name, 51)
        label(d, 1019, top + 14, "两家商店合计 100%", 33, SUB, "regular", "rt")
        start, end = top+91, top+199
        split = 60 + round(960 * ios / 1000)
        d.rectangle((60, start, split-1, end), fill=GREEN)
        d.rectangle((split, start, 1019, end), fill="#E3C9A7")
        for x0, x1, value, fg in ((60, split, ios, WHITE), (split, 1020, android, INK)):
            label(d, (x0+x1)//2, top+145, f"{value / 10:.1f}%", 47, fg, "en", "mm", (x0, x1))
    for x, color, text in [(60, GREEN, "苹果  App Store"), (554, "#E3C9A7", "安卓  Google Play")]:
        d.rectangle((x,806,x+38,844), fill=color)
        label(d, x+58, 806, text, 39, INK)
    d.line((60, 897, 1018, 897), fill=LIGHT, width=3)
    label(d, 60, 935, "据扬帆出海 12 月 10 日报道，未单列美国区。", 35, SUB, "regular")
    label(d, 60, 1000, "18.3% 和 36.8% 由 100% 减去另一端占比得出。", 34, SUB, "regular")
    return img


def cover():
    # 中央 383 × 383 为转发卡安全区，左右只放图形。
    img = Image.new("RGB", (900, 383), INK)
    d = ImageDraw.Draw(img)
    for i in range(5):
        x, y = 662 + i*12, 67 + 54*i
        d.rounded_rectangle((x, y, x+28, y+28), radius=8, fill=MINT if i < 4 else ORANGE)
        d.rounded_rectangle((x+43, y+3, 875-(i%3)*31, y+11), radius=4,
                            fill="#CDDFDF" if i < 4 else ORANGE)
        d.rounded_rectangle((x+43, y+19, x+129-(i%2)*23, y+25), radius=3, fill="#496174")
    d.line((152, 210, 221, 289), fill=MINT, width=29)
    d.ellipse((207, 275, 235, 303), fill=MINT)
    d.ellipse((15, 65, 198, 248), outline=MINT, width=19)
    d.polygon([(86, 115), (86, 197), (151, 156)], fill=ORANGE)
    zone = (266, 634)
    label(d, 450, 55, "苹果美区搜索", 39, MINT, "bold", "mt", zone)
    label(d, 450, 137, "ReelShort", 66, WHITE, "heavy", "mt", zone)
    label(d, 450, 251, "17 款里没它", 55, ORANGE, "bold", "mt", zone)
    return img


def preview():
    md = ARTICLE.read_text()
    title = escape(md.splitlines()[0][2:])
    body = convert(md)
    for index, (asset, alt) in enumerate(((ART, "苹果美区四次搜索前四条对照"),
                                          (MIX, "两家商店下载和内购收入份额")), 1):
        uri = "data:image/png;base64," + b64encode(asset.read_bytes()).decode("ascii")
        body, n = re.subn(rf"<p>【图 {index}：[^】]+】</p>",
                          f'<img src="{uri}" alt="{alt}">', body)
        assert n == 1
    assert "【图" not in body
    # 以应用 ID 对齐四次结果。顺序优先沿用首次出现，核稿表不进入发布正文。
    positions = [{key: n for n, key in enumerate(ids(RESULTS[term]), 1)} for term in TERMS]
    names = {}
    for items in RESULTS.values():
        for item in items:
            names.setdefault(item["trackId"], item["trackName"].replace("\xa0", " "))
    table = []
    for app_id, name in names.items():
        ranks = "".join(f"<td>{column.get(app_id, '—')}</td>" for column in positions)
        table.append(f"<tr><td>{escape(name)}<br><small>{app_id}</small></td>{ranks}</tr>")
    head = "".join(f"<th>{term}</th>" for term in TERMS)
    html = f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title>
<style>
*{{box-sizing:border-box}}body{{font:17px/1.85 -apple-system,BlinkMacSystemFont,sans-serif;color:#1e2630;margin:0}}
main{{margin:auto;max-width:670px;padding:30px 20px 54px}}h1{{font-size:26px;line-height:1.45;margin:8px 0}}
h2{{font-size:21px;line-height:1.55;margin:38px 0 14px}}p{{margin:20px 0;overflow-wrap:anywhere}}
header,details{{color:#46616d;font-size:14px}}header{{margin-bottom:34px}}
img{{display:block;width:100%;height:auto;margin:28px auto}}strong,a{{color:#006854}}a{{text-underline-offset:4px}}
article h2:last-of-type~p{{font-size:15px;color:#596873}}details{{padding:16px;background:#f4f7f5;margin-top:36px}}
summary{{cursor:pointer;font-weight:bold}}table{{border-collapse:collapse;width:100%;font-size:13px;margin-top:16px}}
table{{table-layout:fixed}}th:first-child{{width:35%}}small{{color:#657684}}td,th{{overflow-wrap:anywhere;border-bottom:1px solid #ccd9d6;text-align:center;padding:6px 2px}}td:first-child,th:first-child{{text-align:left}}
@media(max-width:550px){{details{{margin-inline:-16px;padding:9px}}table{{font-size:12px}}th{{font-size:10px}}}}
</style><main><h1>{title}</h1><header>一人短剧厂牌　·　2026 年 12 月 14 日　·　本地校样</header>
<article>{body}</article><details><summary>附录仅供核稿　展开核对 {len(table)} 款应用</summary>
<p>数字为各次查询的返回次序，横线表示本次未返回。</p>
<table><thead><tr><th>应用名称</th>{head}</tr></thead>
<tbody>{''.join(table)}</tbody></table></details></main></html>"""
    PREVIEW.write_text(html)
    assert PREVIEW.read_text() == html


if __name__ == "__main__":
    verify()
    for draw_fn, path, size in [(chart, ART, (1080, 1350)), (shares, MIX, (1080, 1080)),
                                 (cover, COVER, (900, 383))]:
        canvas = draw_fn()
        canvas.save(path, optimize=True)
        with Image.open(path) as saved:
            assert saved.size == size and saved.tobytes() == canvas.tobytes()
        print(path.name, size)
    preview()
    print(PREVIEW.name)
