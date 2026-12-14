"""第 199 篇的交接图、对照帧和封面。只读旧片，不联网，不改动任何视频。

在有本地样片的工作区运行 python3 公众号/素材/_gen_199.py。
依赖 Pillow、ffmpeg、ffprobe。未随 Git 分发的视频缺失时保留现有 PNG。
"""

import hashlib
import io
import json
import re
import subprocess
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


OUT = Path(__file__).resolve().parent
PROJECT = OUT.parents[1] / "dramas" / "掘金女王：1990股市风云"
MEDIA = PROJECT / "assets/generated/EP05"
VIDEO = MEDIA / "EP05_成片_字幕.mp4"
SRT = PROJECT / "剧本/EP05/EP05_对白.srt"
FIG1 = "199_图1_初版交接_1080.png"
FIG2 = "199_图2_台词错位_1080.png"
FIG3 = "199_图3_纸条对照帧_1080.png"
COVER = "封面_199_一个人管30台电脑_900x383.png"
INK, NIGHT, MINT = "#0B3435", "#082A2D", "#99E5CB"
PAPER, SUN, WHITE = "#F8F5EB", "#FFBE4E", "#FFFDF5"
GREY, PALE = "#47615D", "#B8D2C8"


def verify():
    files = sorted(MEDIA.glob("EP05-SEG??.mp4"))
    if len(files) != 9 or not VIDEO.is_file():
        raise FileNotFoundError(f"需要第 5 集的 9 个分段和带字幕成片，目录为 {MEDIA}")
    assert [f.name for f in files] == [f"EP05-SEG{i:02}.mp4" for i in range(1, 10)]
    assert len({hashlib.sha256(f.read_bytes()).digest() for f in files}) == 8
    tasks = json.loads((PROJECT / "assets/tasks_minimax_video.json").read_text(encoding="utf-8"))["tasks"]
    rows = [t for t in tasks if t.get("params", {}).get("segment_id", "").startswith("EP05-SEG")]
    saved = {int(t["params"]["segment_id"][-2:]): Path(t.get("local_mp4") or "").name for t in rows}
    assert len(rows) == 9 and saved == {
        1: files[0].name, **{n: files[n].name for n in range(2, 9)}, 9: ""
    }
    assert next(t for t in rows if t["params"]["segment_id"] == "EP05-SEG09")["status"] == "submitted"
    data = files[0].read_bytes()
    assert data == files[1].read_bytes() and len(data) == 1596548
    assert hashlib.sha256(data).hexdigest() == "e3b4c32ac00204b3518dde7a910e9c9a798fa8a0ba1894ef4bf35032ecbdd0a9"
    assert hashlib.sha256(VIDEO.read_bytes()).hexdigest() == "5b12e545710bb2eef97390e795d395508b83534c096885e1d4d6b73e11b379ea"
    for file in files + [VIDEO]:
        info = json.loads(subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "stream=codec_type:format=duration",
            "-of", "json", str(file)
        ]))
        assert {s["codec_type"] for s in info["streams"]} == {"audio", "video"}
        if file in files[:2]:
            assert float(info["format"]["duration"]) == 12.25
    cues = SRT.read_text(encoding="utf-8").strip().split("\n\n")
    assert len(cues) == 39 and "就是这儿" in cues[0] and "临时工不能进" in cues[5]

    def ms(t):
        hh, mm, ss, ms = map(int, re.split("[:,]", t))
        return ((hh * 60 + mm) * 60 + ss) * 1000 + ms

    times = [[ms(t) for t in c.splitlines()[1].split(" --> ")] for c in cues]
    assert times[4][1] == 12680 and times[5][0] == 12250
    assert sum(a[1] > b[0] for a, b in zip(times, times[1:])) == 5
    assert "怎么回事" in cues[8] and "时候未到" in cues[38]
    for i, t in ((4, 8500), (4, 9500), (4, 12500), (5, 12500), (8, 25000), (38, 97500)):
        assert times[i][0] <= t < times[i][1]


@lru_cache(None)
def font(size, bold):
    mac = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
    if mac.exists():
        return ImageFont.truetype(str(mac), size, index=2 if bold else 0)
    weight = "Bold" if bold else "Regular"
    return ImageFont.truetype(f"/usr/share/fonts/opentype/noto/NotoSansCJK-{weight}.ttc", size, index=2)


def label(draw, x, y, words, size, color, *, bold=True, align="l", bounds=None):
    face = font(size, bold)
    width, height = draw.im.size
    l, t, r, b = draw.textbbox((x, y), words, font=face, anchor=align+"t")
    lo, hi = bounds or (0, width)
    assert lo <= l and r <= hi and 0 <= t and b <= height, (words, (l, t, r, b), (lo, hi))
    draw.text((x, y), words, font=face, anchor=align+"t", fill=color)


def monitor(d, x, y, w, n):
    h = round(w * .63)
    color = (MINT, "#50B89D", SUN, "#5DAD9D", MINT)[n % 5]
    d.rounded_rectangle((x, y, x+w, y+h), 5, fill="#174748", outline=color, width=3)
    d.rectangle((x+w*.42, y+h, x+w*.58, y+h*1.16), fill=color)
    d.rounded_rectangle((x+w*.22, y+h*1.16, x+w*.78, y+h*1.23), 2, fill=color)
    d.polygon([(x+w*.42, y+h*.28), (x+w*.42, y+h*.73), (x+w*.64, y+h*.50)], fill=color)


def flow():
    im = Image.new("RGB", (1080, 1024), PAPER)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1079, 482), fill=NIGHT)
    label(d, 58, 50, "杭州余杭   /   铭兴文化", 33, MINT)
    label(d, 58, 124, "一台主机负责一部剧的素材", 60, WHITE)
    for j in range(3):
        for i in range(10):
            monitor(d, 62 + i*98, 228+j*77, 69, (i+2*j))
    d.line((84, 548, 84, 844), fill="#97B7AA", width=5)
    for y, name, main, detail, accent in [
        (545, "制作", "工程师监控 30 台主机", "导入剧本、生成画面、自动剪辑", INK),
        (685, "交接", "快的时候一天出 30 本初版", "后期精剪部门接收素材", "#A23E18"),
        (825, "出海", "打磨成片，做本地化调整", "之后发往海外平台", INK),
    ]:
        d.ellipse((68, y+5, 100, y+37), fill=accent, outline=PAPER, width=4)
        label(d, 141, y+2, name, 39, accent)
        label(d, 306, y, main, 45, accent)
        label(d, 306, y+64, detail, 35, GREY, bold=False)
    d.line((58, 956, 1022, 956), fill="#ADC3B9", width=2)
    label(d, 58, 975, "据杭州网 2026 年 12 月 10 日报道绘制", 30, GREY, bold=False)
    return im


def sample(seconds):
    # 从本号带字幕样片解码整帧。保留原始比例、画面内文字和所有边缘。
    raw = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-ss", str(seconds), "-i", str(VIDEO),
        "-frames:v", "1", "-vf", "scale=480:-1:flags=lanczos",
        "-pix_fmt", "rgb24", "-f", "rawvideo", "-"
    ])
    assert len(raw) == 480 * 840 * 3
    return Image.frombytes("RGB", (480, 840), raw)


def comparison(title, pair, caption):
    im = Image.new("RGB", (1080, 1350), NIGHT)
    d = ImageDraw.Draw(im)
    label(d, 44, 44, "本号 AI 短剧样片    /    第五集《大户室门口》", 32, MINT)
    label(d, 44, 115, title, 57, WHITE, bounds=(44, 1036))
    for x, color, (time, name, note) in zip((44, 556), (MINT, SUN), pair, strict=True):
        label(d, x, 221, name, 37, color, bounds=(x, x+268))
        label(d, x+480, 221, f"{time:.2f} 秒", 38, color, align="r", bounds=(x+269, x+480))
        d.rectangle((x, 276, x+479, 282), fill=color)
        im.paste(sample(time), (x, 283))
        label(d, x+240, 1162, note, 40, color, align="m", bounds=(x, x+480))
    d.line((44, 1250, 1036, 1250), fill="#396060", width=2)
    label(d, 44, 1280, caption, 33, WHITE, bold=False, bounds=(44, 1036))
    return im


def dialogue():
    return comparison(
        "“临时工不能进”先出现在字幕里",
        [(12.50, "第 2 个文件", "两句字幕叠在一起"), (25.00, "第 3 个文件", "字幕已是“怎么回事”")],
        "听原声，保安到第 3 个文件开头才说“临时工不能进”。",
    )


def paper():
    return comparison(
        "保安手里已经有纸了",
        [(8.50, "保安接纸后", "看左下角的手"), (9.50, "一秒后", "两人手里都有纸")],
        "两帧都取自第 1 个文件。分镜里只写了一张纸条。",
    )


def cover():
    im = Image.new("RGB", (900, 383), NIGHT)
    d = ImageDraw.Draw(im)
    for side, x in enumerate((34, 660)):
        for j in range(5):
            for i in range(3):
                monitor(d, x+74*i, 40+65*j, 57, i+j*3+side)
    for x in (258, 642):
        d.line((x, 40, x, 343), fill="#316161", width=2)
    for y, words, size, color in [
        (53, "一个人管", 54, WHITE),
        (139, "30台电脑", 76, SUN),
        (262, "AI短剧剪完了？", 45, MINT),
    ]:
        label(d, 450, y, words, size, color, align="m", bounds=(277, 623))
    return im


if __name__ == "__main__":
    verify()
    pictures = {FIG1: flow(), FIG2: dialogue(), FIG3: paper(), COVER: cover()}
    for name, im in pictures.items():
        buf = io.BytesIO()
        im.save(buf, "PNG", optimize=True)
        Image.open(io.BytesIO(buf.getvalue())).verify()
        p = OUT / name
        if p.exists() and name == COVER:
            print(p.name, "保留现有封面")
            continue
        p.write_bytes(buf.getvalue())
        assert p.read_bytes() == buf.getvalue()
        print(p.name, im.size, p.stat().st_size)
