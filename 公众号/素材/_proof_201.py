"""按 2026-12-02 的分段清单复算并生成图二，只读本地材料。"""
from hashlib import sha256

import yaml
from PIL import Image, ImageDraw

from _gen_201 import ROOT, BLUE, SKY, WHITE, PAPER, LINE, MUTED, INK, YELLOW, label

REPO = ROOT.parents[1]
SHEET = REPO / "dramas/这间铺子只卖近路/剧本/EP01/EP01_segments.yaml"
ORIGINAL = "93009dfa4174d8791f2eb6d4a0f88aecf10deecd79abc625585c840ece64e727"
SECOND = ROOT / "201_图2_六张参考图_1080.png"


def recount():
    sheet = SHEET.read_bytes()
    assert sha256(sheet).hexdigest() == ORIGINAL, "原始清单有变，请对照提交 5825a434"
    doc = yaml.safe_load(sheet)
    assert doc["defaults"]["model"] == "MiniMax-H3"
    rows = doc["segments"]
    assert len(rows) == 12 and sum(row["duration_sec"] for row in rows) == 120
    refs, files, names = [], {}, {}
    for i, row in enumerate(rows, 1):
        assert row["segment_id"] == f"EP01-SEG{i:02d}"
        api = row["api"]
        urls = {k: v for group in ("look_urls", "scene_urls", "prop_urls")
                for k, v in row["assets"].get(group, {}).items()}
        ids = []
        for item in api["content_roles"]:
            if item["role"] != "reference_image" or item["file"] == "first_frame":
                continue
            key = item["file"]
            assert item["label"] == f"图{len(ids)+1}"
            assert files.setdefault(key, urls[key]) == urls[key]
            ids.append(key)
        assert len(ids) == len(set(ids))
        refs.append(ids)
        if i in (7, 8):
            for item in api["subjects"]:
                assert names.setdefault(item["file"], item["name"]) == item["name"]
    counts = [len(ids) for ids in refs]
    assert len(files) == len(set(files.values())) == 17
    assert counts == [5, 6, 5, 4, 5, 5, 6, 6, 4, 5, 5, 5]
    seven, eight = refs[6:8]
    assert eight == seven[:2][::-1] + seven[2:]
    assert [names[k] for k in seven] == [
        "阿芥", "石榴", "西市收茶货主", "双门小铺", "收钱铜碗与一文钱", "石榴的茶担"]
    assert "还没有钱落碗" in rows[6]["api"]["summary"]
    assert "松拳" in rows[7]["api"]["shots"][0]["visual"]
    return counts, len(files), [[names[k] for k in pair[:2]] for pair in (seven, eight)]


def chart(counts, total, pair):
    img = Image.new("RGB", (1080, 1350), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 1079, 235), fill=BLUE)
    label(d, 60, 54, "《这间铺子只卖近路》第一集", 39, WHITE)
    label(d, 1016, 54, "12 段  /  120 秒", 36, SKY, anchor="rt")
    label(d, 57, 132, f"这集用 {total} 张，单段最多 {max(counts)} 张", 66, WHITE)
    label(d, 63, 286, "每段带了几张参考图？", 48)
    label(d, 1016, 300, "横轴为段号", 33, MUTED, "regular", "rt")
    for i, n in enumerate(counts, 1):
        x = 111 + 78 * (i - 1)
        tone = BLUE if i in (7, 8) else MUTED
        y = 620 - 33 * n
        d.rounded_rectangle((x-25, y, x+25, 620), 8,
                            fill=BLUE if i in (7, 8) else SKY)
        d.rectangle((x-25, 605, x+25, 620), fill=BLUE if i in (7, 8) else SKY)
        label(d, x, y-36, str(n), 44, tone, "heavy", "mm")
        label(d, x, 662, str(i), 37, tone, "heavy" if i in (7, 8) else "en", "mm")
    d.line((60, 620, 1018, 620), fill=LINE, width=2)
    d.line((60, 722, 1018, 722), fill=LINE, width=3)
    label(d, 62, 770, "同一组图，石榴换了位置", 49)
    for j, (x, people) in enumerate(zip((256, 824), pair)):
        label(d, x, 883, f"第 {7+j} 段", 41, MUTED, anchor="mm")
        for idx, person in enumerate(people):
            y = 973 + 118 * idx
            d.rounded_rectangle((x-194, y-47, x+194, y+47), radius=16,
                                fill=YELLOW if person == "石榴" else SKY)
            label(d, x-142, y, f"图 {idx+1}", 37, INK, "regular", "lm")
            label(d, x+60, y, person, 51, INK, anchor="mm")
    for start, end, color, width in [(973, 1091, MUTED, 6), (1091, 973, PAPER, 25),
                                      (1091, 973, BLUE, 10)]:
        d.line((469, start, 611, end), fill=color, width=width)
        if color != PAPER:
            dy = 1 if end > start else -1
            d.polygon([(611, end), (581, end-6*dy), (599, end-28*dy)], fill=color)
    label(d, 62, 1176, "图 3 至图 6 仍依次为收茶人、小铺、铜碗与钱、茶担", 35, INK)
    d.line((61, 1241, 1018, 1241), fill=LINE, width=3)
    label(d, 61, 1275, "据本号 12 月 2 日分段清单复算，未计独立首帧。", 34, MUTED, "regular")
    return img


if __name__ == "__main__":
    data = recount()
    print(data)
    art = chart(*data)
    art.save(SECOND, optimize=True)
    with Image.open(SECOND) as saved:
        assert saved.size == (1080, 1350) and saved.tobytes() == art.tobytes()
    print(SECOND.name, SECOND.stat().st_size)
