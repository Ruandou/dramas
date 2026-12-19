"""214 | 支付宝回应乐布丁。画三句回应，以及布丁币暂停领取与兑换的时间线。"""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FIG1 = BASE / "214_图1_三句回应_1080.png"
FIG2 = BASE / "214_图2_布丁币调整_1080.png"
INK, PAPER, RED, GOLD = "#103E40", "#F9F2E1", "#B53421", "#DAB275"
TEAL, MUTED, TAN, PALE, MINT = "#126052", "#476360", "#D8C9A8", "#FFFDF5", "#DFEDE0"
FONTS = Path("/System/Library/Fonts")
S = 3
RIGHT = 1016


@lru_cache(None)
def face(style, size):
    path, idx = {
        "title": ("Supplemental/Songti.ttc", 0),
        "bold": ("Hiragino Sans GB.ttc", 2),
        "body": ("Hiragino Sans GB.ttc", 0),
    }[style]
    return ImageFont.truetype(str(FONTS / path), size * S, index=idx)


def points(xy):
    return tuple(round(x * S) for x in xy)


class Poster:
    def __init__(self, height, section, title, label):
        self.h = height
        self.image = Image.new("RGB", (1080 * S, height * S), PAPER)
        self.draw = ImageDraw.Draw(self.image)
        self.box(INK, 0, 0, 1080, 103)
        self.text(64, 52, "一人短剧厂牌    /    乐布丁", 36, PAPER, at="l")
        self.text(1016, 52, section, 36, PAPER, at="r")
        self.box(GOLD, 0, 110, 1080, 114)
        self.text(540, 212, title, 68, INK, "title")
        self.text(540, 302, label, 38, RED)

    def text(self, x, y, s, size, color=INK, style="bold", at="m"):
        font = face(style, size)
        sw = 2 if style == "title" else 0
        l, t, r, b = self.draw.textbbox((0, 0), s, font=font, stroke_width=sw)
        x = round(x * S - {"l": l, "m": (l + r) / 2, "r": r}[at])
        y = round(y * S - (t + b) / 2)
        assert 39 * S <= x + l < x + r <= RIGHT * S and 0 < y + t < y + b < self.h * S, (s, (x + r) / S)
        self.draw.text((x, y), s, color, font=font, stroke_width=sw)

    def box(self, fill, *xy):
        self.draw.rectangle(points(xy), fill)

    def line(self, fill, width, *xy):
        self.draw.line(points(xy), fill, width=round(S * width), joint="curve")

    def dot(self, fill, x, y, r):
        self.draw.ellipse(points((x - r, y - r, x + r, y + r)), fill=fill)

    def chip(self, x, y, label, size=29, fill=MINT, color=TEAL, pad=30):
        w = int(self.draw.textlength(label, font=face("bold", size)) / S) + pad
        self.box(fill, x, y, x + w, y + size + 22)
        self.text(x + w / 2, y + (size + 22) / 2, label, size, color)
        return x + w

    def finish(self, path, note):
        for x in range(64, 1016, 28):
            self.line(TAN, 3, x, self.h - 104, x + 15, self.h - 104)
        self.text(540, self.h - 52, note, 30, MUTED, "body")
        result = self.image.resize((1080, self.h), Image.Resampling.LANCZOS)
        result.save(path, optimize=True)
        with Image.open(path) as saved:
            assert saved.size == result.size and saved.tobytes() == result.tobytes()
        print(path.name, result.size, path.stat().st_size)


def response():
    p = Poster(1400, "回应", "蚂蚁集团的三句回应",
               "支付宝 App「乐布丁」短剧入口 · 12月18日")
    p.text(540, 346, "蚂蚁集团向财闻回应（财闻 12-18 19:29 报道）", 27, MUTED, "body")

    cards = [
        (372, 164, "回应 01", "乐布丁小程序去年就已存在",
         ["并非支付宝近期主动推出的新业务"]),
        (550, 200, "回应 02", "首页出现与搜索、设置有关",
         ["与用户经常搜索或主动设置有关", "属于支付宝平台生态的一部分"]),
        (764, 200, "回应 03", "支付宝没有进军短剧行业的计划",
         ["蚂蚁集团向财闻表示", "IT时代网 12-19 00:29 同题跟进"]),
    ]
    for y, h, tag, main, subs in cards:
        p.box(PALE, 54, y, 1026, y + h)
        p.box(RED, 54, y, 64, y + h)
        p.text(96, y + 34, tag, 27, MUTED, "body", at="l")
        p.text(96, y + 82, main, 36, INK, at="l")
        for k, line in enumerate(subs):
            p.text(96, y + 128 + k * 40, "· " + line, 28, INK, "body", at="l")

    # 运营主体
    p.box(PALE, 54, 980, 1026, 1190)
    p.box(TEAL, 54, 980, 1026, 986)
    p.text(86, 1018, "公开信息里的运营主体", 29, TEAL, at="l")
    p.text(994, 1018, "报道引述，本号未另行核对", 25, MUTED, "body", at="r")
    p.text(86, 1060, "上海有好柿信息技术有限公司", 38, INK, at="l")
    x = 86
    for label in ("2023年11月成立", "注册资本1000万元", "4名自然人股东"):
        x = p.chip(x, 1086, label, 27) + 14
    p.text(86, 1160, "部分股东及高管在支付宝、蚂蚁集团相关企业任职", 27, INK, "body", at="l")

    # 入口实测
    p.box(PALE, 54, 1200, 1026, 1286)
    p.text(86, 1222, "IT之家 12-18 实测：入口仍在", 26, INK, at="l")
    x = 450
    for label in ("首页常用栏", "更多服务", "购物娱乐", "乐布丁主页"):
        x = p.chip(x, 1238, label, 22) + 10
    p.finish(FIG1, "据财闻（同花顺转载）、IT之家、IT时代网报道整理 · 2026-12-19")


def coin():
    p = Poster(1340, "公告", "布丁币暂停领取与兑换", "乐布丁小程序公告 · 12月18日起")

    # 时间线
    p.box(PALE, 54, 350, 1026, 566)
    p.line(TAN, 4, 180, 422, 900, 422)
    cols = [
        (180, "12月17日", ["入口上线被报道", "支付宝方面暂未回应"]),
        (540, "12月18日", ["蚂蚁回应 + 小程序公告", "「没有进军短剧计划」"]),
        (900, "12月19日", ["IT时代网同题跟进", "00:29 发布"]),
    ]
    for x, date, lines in cols:
        p.dot(RED, x, 422, 11)
        p.text(x, 388, date, 30, RED)
        for k, line in enumerate(lines):
            p.text(x, 462 + k * 36, line, 24, INK, "body")

    # 调整了什么
    p.box(PALE, 54, 592, 1026, 850)
    p.box(RED, 54, 592, 64, 850)
    p.text(96, 632, "公告里调整了什么", 31, INK, at="l")
    p.text(996, 632, "据 IT之家引述小程序公告", 25, MUTED, "body", at="r")
    changes = [
        "布丁币的领取关闭（签到、看剧得币等）",
        "权益兑换功能关闭",
        "已持有的布丁币继续保留，不会清零、不受影响",
    ]
    for k, line in enumerate(changes):
        p.text(96, 698 + k * 54, "· " + line, 30, INK, "body", at="l")

    # 没写的
    p.box(PALE, 54, 874, 1026, 1092)
    p.box(TEAL, 54, 874, 1026, 880)
    p.text(86, 916, "公告和回应都没写", 31, TEAL, at="l")
    x = 86
    for label in ("调整原因", "恢复时间", "内容来源与分账", "入口后续是否保留"):
        x = p.chip(x, 950, label, 29) + 14
    p.text(86, 1044, "同一天出现的回应（财闻 19:29）与公告，报道没有说明两者是否有关", 26, INK, "body", at="l")

    p.box("#F6E7D2", 54, 1112, 1026, 1180)
    p.text(540, 1146, "蚂蚁回应：没有进军短剧行业的计划 · 乐布丁去年就已存在", 29, RED)
    p.finish(FIG2, "据财闻（同花顺转载）、IT之家、IT时代网报道整理 · 2026-12-19")


if __name__ == "__main__":
    response()
    coin()
