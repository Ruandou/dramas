"""209 | 支付宝乐布丁。画入口与三栏、布丁币链路，以及京东/支付宝两种接入方式的对照。"""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FIG1 = BASE / "209_图1_乐布丁结构_1080.png"
FIG2 = BASE / "209_图2_两家入口_1080.png"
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
        self.text(64, 52, "一人短剧厂牌    /    乐布丁", 36, PAPER, at="l")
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

    def arrow(self, fill, x0, y0, x1, y1, w=4, head=14):
        self.line(fill, w, x0, y0, x1, y1)
        if abs(x1 - x0) >= abs(y1 - y0):
            d = 1 if x1 > x0 else -1
            self.line(fill, w, x1, y1, x1 - d*head, y1 - head, x1, y1, x1 - d*head, y1 + head)
        else:
            d = 1 if y1 > y0 else -1
            self.line(fill, w, x0, y0, x1, y1, x1 - head, y1 - d*head, x1, y1, x1 + head, y1 - d*head)

    def finish(self, path, note):
        for x in range(64, 1016, 28):
            self.line(TAN, 3, x, self.h-104, x+15, self.h-104)
        self.text(540, self.h-52, note, 32, MUTED, "body")
        result = self.image.resize((1080, self.h), Image.Resampling.LANCZOS)
        result.save(path, optimize=True)
        with Image.open(path) as saved:
            assert saved.size == result.size and saved.tobytes() == result.tobytes()
        print(path.name, result.size, path.stat().st_size)


def structure():
    p = Poster(1400, "页面", "乐布丁短剧长什么样", "支付宝首页 · 免费看剧 · 布丁币")
    p.box(INK, 54, 372, 1026, 448)
    p.text(80, 410, "入口：支付宝首页常用栏（更多服务 / 购物娱乐）", 34, PALE, at="l")
    p.text(540, 492, "点开直达短剧主页，不用跳转外部 App", 36, MUTED, "body")
    tabs = (("首页", ["多部短剧", "现代、成长、亲情", "系统、悬疑等"]),
            ("兑优惠", ["布丁币兑换", "外卖、出行、", "影音权益"]),
            ("我的", ["报道未展开"]))
    for i, (name, lines) in enumerate(tabs):
        x = 54 + i*330
        p.box(PALE, x, 540, x+316, 730)
        p.box(TEAL if i < 2 else TAN, x, 540, x+316, 552)
        p.text(x+158, 590, name, 46, INK)
        for k, line in enumerate(lines):
            p.text(x+158, 652 + k*38, line, 27, MUTED, "body")
    p.text(540, 768, "底部三栏（IT之家、新浪科技、大河财立方口径一致）", 32, MUTED, "body")
    p.line(TAN, 2, 64, 818, 1016, 818)
    p.text(540, 868, "布丁币怎么来，能换什么", 42, TEAL)
    for i, (x, label) in enumerate(((70, "签到"), (210, "看剧等任务"))):
        p.box(PALE, x, 926, x+128, 1000)
        p.text(x+64, 963, label, 33, INK)
    p.arrow(RED, 344, 963, 430, 963)
    p.box(RED, 436, 916, 590, 1010)
    p.text(513, 963, "布丁币", 38, PAPER)
    p.arrow(RED, 594, 963, 660, 963)
    for i, label in enumerate(("闪购外卖红包", "影视 App 季卡红包", "公交地铁红包")):
        y = 906 + i*52
        p.box(MINT, 668, y, 1016, y+44)
        p.text(842, y+22, label, 29, TEAL)
    p.box("#F6E7D2", 54, 1100, 1026, 1178)
    p.text(540, 1139, "报道未写：兑换比例、每日上限、完整片单", 38, RED)
    p.finish(FIG1, "据四家媒体报道整理 · 2026-12-17")


def compare():
    p = Poster(1280, "对照", "两家入口，各接各的生意", "把看剧接到购物，还是接到支付权益")
    cols = (
        (54, "京东", "追剧福利社", RED, (
            "11 月传闻内测的小程序",
            "短剧免费 · 看剧领福利",
            "剧中同款直接买，京东发货",
            "媒体称从知情人士处获悉",
            "接到：购物 / 电商",
        )),
        (530, "支付宝", "乐布丁", TEAL, (
            "12 月 17 日上线",
            "支付宝首页常用栏入口",
            "主打免费看短剧",
            "布丁币兑外卖、出行、影音红包",
            "接到：支付 / 本地生活权益",
        )),
    )
    for x, tag, name, color, lines in cols:
        p.box(PALE, x, 378, x+496, 900)
        p.box(color, x, 378, x+496, 392)
        p.box(color, x+28, 420, x+150, 466)
        p.text(x+89, 443, tag, 30, PAPER)
        p.text(x+28, 530, name, 52, INK, at="l")
        for i, line in enumerate(lines):
            y = 618 + i*52
            body = i == len(lines) - 1
            p.text(x+28, y, line, 30, color if body else MUTED, "bold" if body else "body", at="l")
    p.text(540, 960, "京东侧为传闻与知情人士口径；支付宝入口经 IT之家测试。", 32, MUTED, "body")
    p.text(540, 1016, "两家均未公布内容来源、结算方式或完整官方细则。", 34, RED)
    p.finish(FIG2, "据大河财立方、IT之家等 2026-12-17 报道整理")


if __name__ == "__main__":
    structure()
    compare()
