"""203 手绘图解。依据大赛公告（2026-10-08）及央广网、江西都市现场 2026-12-11 报道。"""
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FIG1 = BASE / "203_图1_赛程与领奖_1080.png"
FIG2 = BASE / "203_图2_评分表_1080.png"
PAPER, INK, RED, DARK = "#F8F2E3", "#113F41", "#B53421", "#082F34"
GOLD, GREY, SKY, PINK = "#BD934E", "#476361", "#D9E3D8", "#F1DDCB"
TEAL, SAGE, SAND, LINE = "#2F6260", "#7E9F88", "#E3D7BD", "#DCCFB4"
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
    def __init__(self, height, tag, title, head):
        self.h = height
        self.im = Image.new("RGB", scale([1080, height]), PAPER)
        self.d = ImageDraw.Draw(self.im)
        self.box(INK, 0, 0, 1080, 16)
        self.line(GOLD, 3, 0, 25, 1080, 25)
        self.text(62, 94, head, 35, INK, "hei", "l")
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


def arrow(s, x0, y, x1, col=GOLD):
    s.line(col, 4, x0, y, x1-14, y)
    s.poly(col, x1-16, y-12, x1, y, x1-16, y+12)


def first():
    s = Sheet(1600, "赛程  /  领奖", "163 部报名，16 个奖", "江西省首届 AI+OPC 微短剧创作大赛")
    # 163 个色块：前 16 个获奖、接着 24 个进决赛未获奖、其余未进决赛。
    cols, total = 15, 163
    assert 16+24+123 == total
    s.text(64, 330, "每一格 = 1 部作品", 30, GREY, "regular", "l")
    for i in range(total):
        r, c = divmod(i, cols)
        x, y = 64 + 48*c, 368 + 44*r
        col = RED if i < 16 else INK if i < 40 else SAND
        s.box(col, x, y, x+34, y+34)
    last = divmod(total-1, cols)
    assert last == (10, 12)
    legend = ("获奖 16", RED), ("进决赛 24", INK), ("未进决赛 123", SAND)
    for j, (label, col) in enumerate(legend):
        y = 380 + 56*j
        s.box(col, 812, y, 836, y+24)
        s.text(846, y+12, label, 28, GREY, "hei", "l")

    s.line(GOLD, 2, 62, 880, 1018, 880)
    s.text(64, 916, "从报名到拿奖", 36, INK, "hei", "l")
    stages = ((212, "163", INK, "报名",
               ("AI仿真人剧 99 · AI漫剧 64", "省内 130 部 · 省外 33 部")),
              (533, "40", INK, "进决赛",
               ("两赛道各 20 个", "现场答辩 · 全程录像")),
              (878, "16", RED, "获奖",
               ("每赛道一等1 二等2 三等5", "奖金 5 万 / 3 万 / 2 万")))
    for x, num, col, name, subs in stages:
        s.text(x, 992, num, 96, col, "number")
        s.text(x, 1060, name, 36, INK, "hei")
        for k, sub in enumerate(subs):
            s.text(x, 1102 + 38*k, sub, 25, GREY, "regular")
    for x0, x1 in ((300, 405), (618, 732)):
        arrow(s, x0, 990, x1)

    s.line(GOLD, 2, 62, 1184, 1018, 1184)
    s.text(64, 1224, "领奖前，还有一道注册关", 38, RED, "hei", "l")
    s.text(1012, 1226, "OPC = 一人公司", 28, GREY, "hei", "r")
    s.round("#FBF5E7", 12, 62, 1258, 1018, 1436, outline=RED, width=3)
    rows = ("① 赛后 2 个月内，在江西省内完成 OPC（一人公司）注册登记",
            "② 申报人任法定代表人兼唯一股东；公司主要经营内容与获奖项目一致",
            "③ 以这家公司作为项目奖金接收主体")
    for k, row in enumerate(rows):
        l, _, r, _ = face("hei", 28).getbbox(row)
        assert r-l < G*(1000-94), row
        s.text(94, 1302 + 50*k, row, 28, DARK, "hei", "l")
    s.finish(FIG1, "据大赛公告、央广网及江西都市现场 12 月 11 日报道绘制。",
             "每格 1 部作品；42 万元为按公告标准推算的满额奖金。")


def second():
    s = Sheet(1500, "评分表  /  附件 2", "100 分，五块怎么分", "江西省首届 AI+OPC 微短剧创作大赛")
    rows = (
        ("主题契合度与内容表达", 25, INK, "主题鲜明，紧扣大赛主题和题材，生动讲好江西故事"),
        ("作品质量与完成度", 25, TEAL, "剧情完整、逻辑连贯、节奏紧凑，人物鲜明，视听规范"),
        ("AIGC 技术应用水平", 20, RED, "工具使用合理高效，画面生成、角色表演、配音剪辑有创新"),
        ("作品传播推广计划", 15, GOLD, "计划清晰可行，目标平台明确，推广策略合理"),
        ("落地可行性与发展前景", 15, SAGE, "创业愿景明确，在江西落地可行，能长期运营和持续创作"),
    )
    assert sum(r[1] for r in rows) == 100
    widths = [round(952*v/100) for v in (25, 25, 20, 15, 15)]
    widths[-1] += 952 - sum(widths)
    assert sum(widths) == 952
    s.text(64, 330, "五项分值，合起来是满分 100", 31, GREY, "hei", "l")
    x = 64
    for (name, score, col, _), w in zip(rows, widths):
        s.box(col, x, 366, x+w, 446)
        s.text(x+w/2, 406, str(score), 44, DARK if col in (GOLD, SAGE) else PAPER, "number")
        x += w
    for j, (name, score, col, note) in enumerate(rows):
        t = 498 + 136*j
        s.box(col, 64, t, 78, t+104)
        s.text(98, t+30, name, 38, INK, "hei", "l")
        s.text(1012, t+38, str(score), 64, RED if j == 4 else INK, "number", "r")
        s.text(98, t+84, note, 28, GREY, "regular", "l")
        if j < 4:
            s.line(LINE, 1.5, 64, t+122, 1016, t+122)
    s.round(PINK, 12, 64, 1196, 1016, 1302, outline=RED, width=2.5)
    s.text(92, 1234, "报名表另附：AI 工具使用清单 · 作品传播推广计划", 32, DARK, "hei", "l")
    s.text(92, 1280, "公告注明：两项材料均“将作为评分依据”", 28, GREY, "regular", "l")
    s.finish(FIG2, "据大赛公告附件 2《评选标准》整理，文字有压缩。",
             "满分 100 分；评选标准原文见江西省广播电视局官网公告。")


if __name__ == "__main__":
    first()
    second()
