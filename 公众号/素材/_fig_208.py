"""208 | AI短剧培训。按央视报道画收入对比与收费数字，再画从广告到判决的流程。"""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FIG1 = BASE / "208_图1_数字对比_1080.png"
FIG2 = BASE / "208_图2_从广告到判决_1080.png"
INK, PAPER, RED, GOLD = "#103E40", "#F9F2E1", "#B53421", "#DAB275"
TEAL, MUTED, TAN, PALE, MINT = "#126052", "#476360", "#D8C9A8", "#FFFDF5", "#DFEDE0"
FONTS = Path("/System/Library/Fonts")
S = 3


@lru_cache(None)
def face(style, size):
    path, idx = {
        "title": ("Supplemental/Songti.ttc", 0),
        "bold": ("Hiragino Sans GB.ttc", 2),
        "body": ("Hiragino Sans GB.ttc", 0),
    }[style]
    return ImageFont.truetype(str(FONTS / path), size*S, index=idx)


def points(xy):
    return tuple(round(x*S) for x in xy)


class Poster:
    def __init__(self, height, section, title, label):
        self.h = height
        self.image = Image.new("RGB", (1080*S, height*S), PAPER)
        self.draw = ImageDraw.Draw(self.image)
        self.box(INK, 0, 0, 1080, 103)
        self.text(64, 52, "一人短剧厂牌    /    AI短剧培训", 36, PAPER, at="l")
        self.text(1016, 52, section, 36, PAPER, at="r")
        self.box(GOLD, 0, 110, 1080, 114)
        self.text(540, 215, title, 76, INK, "title")
        self.text(540, 311, label, 40, RED)

    def text(self, x, y, s, size, color=INK, style="bold", at="m"):
        font = face(style, size)
        sw = 2 if style == "title" else 0
        l, t, r, b = self.draw.textbbox((0, 0), s, font=font, stroke_width=sw)
        x = round(x*S - {"l": l, "m": (l+r)/2, "r": r}[at])
        y = round(y*S - (t+b)/2)
        assert 39*S <= x+l < x+r <= 1041*S and 0 < y+t < y+b < self.h*S, s
        self.draw.text((x, y), s, color, font=font, stroke_width=sw)

    def box(self, fill, *xy):
        self.draw.rectangle(points(xy), fill)

    def line(self, fill, width, *xy):
        self.draw.line(points(xy), fill, width=round(S*width), joint="curve")

    def dot(self, fill, x, y, r):
        self.draw.ellipse(points((x-r, y-r, x+r, y+r)), fill)

    def finish(self, path, note):
        for x in range(64, 1016, 28):
            self.line(TAN, 3, x, self.h-104, x+15, self.h-104)
        self.text(540, self.h-52, note, 32, MUTED, "body")
        result = self.image.resize((1080, self.h), Image.Resampling.LANCZOS)
        result.save(path, optimize=True)
        with Image.open(path) as saved:
            assert saved.size == result.size and saved.tobytes() == result.tobytes()
        print(path.name, result.size, path.stat().st_size)


def money():
    p = Poster(1400, "数字对比", "宣传的和报道的数字", "月入过万  vs  新人 2000—3000 元/月")
    p.box(INK, 54, 378, 1026, 434)
    p.text(80, 406, "月收入（元 / 月）", 34, PALE, at="l")
    p.text(1000, 406, "报道里的说法", 34, PALE, at="r")
    rows = (
        ("广告里的承诺", "月入过万", 10000, "10000 元/月", RED),
        ("新人平均", "2000—3000 元/月", 3000, "2000—3000 元/月", TEAL),
        ("半年到一年", "4000—5000 元/月", 5000, "4000—5000 元/月", TEAL),
    )
    scale, bar_x = 260/10000, 478
    for i, (name, sub, top, shown, color) in enumerate(rows):
        y = 434 + 116*i
        p.box(PALE, 54, y, 1026, y+116)
        p.text(80, y+58, name, 42, INK, at="l")
        w = max(top*scale, 10)
        p.box("#E9DFC8", bar_x, y+38, bar_x+260, y+78)
        p.box(color, bar_x, y+38, bar_x+w, y+78)
        p.text(1000, y+58, shown, 38, color, at="r")
        p.line(TAN, 2, 54, y+116, 1026, y+116)
    p.text(540, 838, "央视报道里出现的收费数字", 44, TEAL)
    chips = (
        ("4880 元/月", "李女士：一个月不挣钱就退款"),
        ("1880 元", "孔先生两次工具费：880+1000"),
        ("100—7000 元", "同一机构学员间缴费差"),
        ("300 元", "王某的定金，余款被分期催收"),
    )
    for i, (big, sub) in enumerate(chips):
        col, row = i % 2, i // 2
        x = 54 + col*496
        y = 880 + row*156
        p.box(PALE, x, y, x+476, y+144)
        p.box(MINT, x, y, x+8, y+144)
        p.text(x+34, y+52, big, 46, INK, at="l")
        p.text(x+34, y+104, sub, 28, MUTED, "body", at="l")
    p.finish(FIG1, "据央视报道  ·  工资为受访者估算，非平台统计")


def chain():
    p = Poster(1580, "流程", "从一则广告到一份判决", "央视调查里的一条链路")
    steps = (
        ("刷到广告", "「零基础学AI短剧」「包接单」「月入过万」", "一些短视频平台上的培训广告"),
        ("加销售微信", "许诺「边学边接单」「赚不到钱包退款」", "再推销软件、授权等增值服务"),
        ("交费报名", "同一机构：有人交 100 元，有人交 7000 元", "还可以办理分期缴费"),
        ("上课", "只有录播课，提问无人回应", "再收工具费：880 元、1000 元"),
        ("想退课", "只付 300 元定金、余款未缴，也被催收", "合同里还设有苛刻条款"),
        ("起诉", "佛山禅城法院认定机构构成欺诈", "同一被告在该法院有 7 起案件"),
    )
    y0, step = 372, 150
    for i, (title, d1, d2) in enumerate(steps):
        y = y0 + i*step
        p.dot(TEAL if i < 5 else RED, 118, y+70, 34)
        p.text(118, y+70, str(i+1), 40, PAPER)
        p.text(178, y+34, title, 44, INK, at="l")
        p.text(178, y+86, d1, 36, MUTED, "body", at="l")
        p.text(178, y+130, d2, 36, MUTED, "body", at="l")
        if i < 5:
            p.line(TAN, 2, 64, y+step, 1016, y+step)
    p.box(MINT, 54, 1296, 1026, 1404)
    p.text(540, 1336, "维权路径：线上开庭，诉讼费 25 元，不必请律师", 40, TEAL)
    p.text(540, 1384, "留好聊天记录、支付凭证、协议和异议记录", 36, MUTED, "body")
    p.finish(FIG2, "据央视报道整理  ·  2026 年 12 月")


if __name__ == "__main__":
    money()
    chain()
