"""204 手绘图解。依据新疆维吾尔自治区广播电视局 2026-12-10《若干措施》原文；报道口径对照见正文。"""
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FIG1 = BASE / "204_图1_十五条结构_1080.png"
FIG2 = BASE / "204_图2_时限标尺_1080.png"
PAPER, INK, RED, DARK = "#F8F2E3", "#113F41", "#B53421", "#082F34"
GOLD, GREY, PINK, LINE = "#BD934E", "#476361", "#F1DDCB", "#DCCFB4"
TEAL, SAGE, SAND = "#2F6260", "#7E9F88", "#E3D7BD"
G = 3


def scale(coords):
    return tuple(round(z * G) for z in coords)


@lru_cache(None)
def face(kind, size):
    font, index = {"song": ("Supplemental/Songti.ttc", 0),
                   "hei": ("Hiragino Sans GB.ttc", 2),
                   "regular": ("Hiragino Sans GB.ttc", 0),
                   "number": ("Supplemental/Baskerville.ttc", 1)}[kind]
    return ImageFont.truetype("/System/Library/Fonts/" + font, G * size, index=index)


class Sheet:
    def __init__(self, height, tag, title, head, head_size=35):
        self.h = height
        self.im = Image.new("RGB", scale([1080, height]), PAPER)
        self.d = ImageDraw.Draw(self.im)
        self.box(INK, 0, 0, 1080, 16)
        self.line(GOLD, 3, 0, 25, 1080, 25)
        self.text(62, 94, head, head_size, INK, "hei", "l")
        self.text(1011, 94, tag, 35, RED, "hei", "r")
        self.line(INK, 3, 64, 148, 1016, 148)
        self.line(INK, 1, 64, 155, 1016, 155)
        self.text(540, 253, title, 81, INK)

    def text(self, x, y, msg, size, color, kind="song", anchor="m"):
        f = face(kind, size)
        l, t, r, b = f.getbbox(msg)
        x0 = round(G*x - {"l": l, "r": r, "m": (l+r)/2}[anchor])
        y0 = round(G*y - (t+b)/2)
        assert 40*G <= x0+l < x0+r <= 1040*G and 0 < y0+t < y0+b < self.im.height, msg
        self.d.text((x0, y0), msg, color, font=f)

    def box(self, col, *xy):
        self.d.rectangle(scale(xy), col)

    def poly(self, col, *xy):
        self.d.polygon(scale(xy), col)

    def line(self, col, w, *xy):
        self.d.line(scale(xy), col, width=round(w*G), joint="curve")

    def round(self, col, radius, *xy, outline=None, width=1):
        self.d.rounded_rectangle(scale(xy), round(G*radius), col,
                                 outline=outline, width=round(G*width))

    def finish(self, path, note1, note2):
        y = self.h-151
        self.line(GOLD, 2, 62, y, 1018, y)
        self.poly(RED, 540, y-10, 550, y, 540, y+10, 530, y)
        for i, msg in enumerate((note1, note2)):
            self.text(64, y+51+48*i, msg, 33, GREY, "regular", "l")
        out = self.im.resize((1080, self.h), Image.Resampling.LANCZOS)
        out.save(path, optimize=True)
        with Image.open(path) as check:
            assert check.size == out.size and check.tobytes() == out.tobytes()
        print(path.name, out.size, path.stat().st_size)


def first():
    s = Sheet(1660, "结构  /  原文", "15 项措施，六部分怎么分",
              "关于推进新疆题材微短剧高质量发展的若干措施", head_size=31)
    s.text(64, 328, "自治区广播电视局 2026-12-10 发布 · 条号按原文顺序", 30, GREY, "regular", "l")
    blocks = (
        ("一", "优化政务服务，提升内容管理质效", "措施 1—3", INK,
         "报审时限 · 协审机制 · 重点选题储备库（每年集中评审一次）"),
        ("二", "完善配套服务，助力拍摄降本增效", "措施 4—7", TEAL,
         "场景库与拍摄服务手册 · 人才清单 · 来疆交通 · 创作全周期服务"),
        ("三", "深化平台合作，拓宽传播破圈路径", "措施 8—9", INK,
         "有线电视 / IPTV 专区 · 中亚「包尔萨克时间」栏目"),
        ("四", "创新业态融合，激活多元发展动能", "措施 10—11", TEAL,
         "跟着微短剧去旅行、去滑雪 · 微短剧+ 电商等方向"),
        ("五", "深耕产教融合，培育本土专业人才", "措施 12—13", INK,
         "产教融合 · 公益讲堂 · AIGC 专题培训 · 剧本征集"),
        ("六", "拓宽资金渠道，汇聚内外扶持资源", "措施 14—15", RED,
         "每年重点扶持不少于 3 部 · 联合投资 / 版权预购 / 收益分账"),
    )
    y0, step, bh = 372, 154, 140
    for i, (ordn, name, rng, col, desc) in enumerate(blocks):
        y = y0 + step*i
        s.round("#FBF5E7", 12, 62, y, 1018, y+bh, outline=LINE, width=1.6)
        s.d.ellipse(scale((112-38, y+70-38, 112+38, y+70+38)), col)
        s.text(112, y+70, ordn, 46, PAPER)
        s.text(170, y+42, name, 33, INK, "hei", "l")
        s.text(1004, y+44, rng, 26, GREY, "regular", "r")
        s.text(170, y+96, desc, 27, DARK, "regular", "l")
    yb = 1302
    s.round("#FBF5E7", 12, 62, yb, 1018, yb+152, outline=RED, width=2.5)
    s.text(94, yb+44, "只有一处写了数量：每年重点扶持不少于 3 部", 32, DARK, "hei", "l")
    s.text(94, yb+102, "原文没写：单部金额 · 申报时间 · 申报入口 · 评审办法", 28, GREY, "regular", "l")
    s.finish(FIG1, "据自治区广播电视局 12-10 原文整理，条号按原文顺序。",
             "新疆日报的落地数字与「提速 3 倍」等表述不在原文里。")


def second():
    s = Sheet(1446, "时限  /  原文", "两个时限，各缩短多少", "新疆题材微短剧备案审核时限")
    s.text(64, 328, "在自治区广播电视局申报的新疆题材微短剧", 30, GREY, "regular", "l")
    s.text(1014, 328, "每格 = 1 个工作日", 28, GREY, "hei", "r")
    cell, gap, ch = 34, 5, 50

    def bar(y, n, col):
        for i in range(n):
            x = 64 + i*(cell+gap)
            s.box(col, x, y, x+cell, y+ch)
        return 64 + n*(cell+gap) - gap

    # 规划备案审核：20 → 5
    s.text(64, 402, "规划备案审核", 40, INK, "hei", "l")
    s.text(64, 462, "原来  20 个工作日", 28, GREY, "regular", "l")
    bar(486, 20, INK)
    s.text(64, 580, "现在  5 个工作日", 28, RED, "regular", "l")
    assert bar(604, 5, RED) == 64 + 5*39 - 5
    s.text(930, 566, "缩短", 27, GREY, "hei")
    s.text(930, 624, "15", 84, RED, "number")
    s.text(930, 690, "个工作日", 26, GREY, "hei")
    s.line(GOLD, 2, 62, 720, 1018, 720)

    # 上线备案审核：20 → 15
    s.text(64, 770, "上线备案审核", 40, INK, "hei", "l")
    s.text(64, 830, "原来  20 个工作日", 28, GREY, "regular", "l")
    bar(854, 20, INK)
    s.text(64, 948, "现在  15 个工作日", 28, RED, "regular", "l")
    bar(972, 15, RED)
    s.text(930, 936, "缩短", 27, GREY, "hei")
    s.text(930, 990, "5", 84, RED, "number")
    s.text(930, 1054, "个工作日", 26, GREY, "hei")
    s.line(GOLD, 2, 62, 1084, 1018, 1084)

    s.round(PINK, 12, 62, 1106, 1018, 1234, outline=RED, width=2.2)
    s.text(92, 1140, "新疆日报 12-14 报道：提速 3 倍，特殊情况下 1 至 2 天完成审核", 29, DARK, "hei", "l")
    s.text(92, 1196, "原文只有 20→5、20→15 两档时限，没有「特殊情况」条款和换算说明。", 26, GREY, "regular", "l")
    s.finish(FIG2, "据自治区广播电视局 12-10《若干措施》第 1 条原文绘制。",
             "缩短数按原文时限相减：20-5=15、20-15=5。")


if __name__ == "__main__":
    first()
    second()
