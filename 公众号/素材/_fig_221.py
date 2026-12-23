"""221 | 盐言故事年度榜与无锡梁溪 IP 共创。画平台口径数字，以及榜单、基地与共创计划。"""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FIG1 = BASE / "221_图1_盐言IP家底_1080.png"
FIG2 = BASE / "221_图2_榜单基地共创_1080.png"
INK, PAPER, RED, GOLD = "#103E40", "#F9F2E1", "#B53421", "#DAB275"
TEAL, MUTED, TAN, PALE, MINT = "#126052", "#476360", "#D8C9A8", "#FFFDF5", "#DFEDE0"
FONTS = Path("/System/Library/Fonts")
S = 3
RIGHT = 1016
RCOL = 360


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
    def __init__(self, height, section, title, label, title_size=68):
        self.h = height
        self.image = Image.new("RGB", (1080 * S, height * S), PAPER)
        self.draw = ImageDraw.Draw(self.image)
        self.box(INK, 0, 0, 1080, 103)
        self.text(64, 52, "一人短剧厂牌    /    盐言故事", 36, PAPER, at="l")
        self.text(1016, 52, section, 36, PAPER, at="r")
        self.box(GOLD, 0, 110, 1080, 114)
        self.text(540, 212, title, title_size, INK, "title")
        self.text(540, 302, label, 38, RED)

    def text(self, x, y, s, size, color=INK, style="bold", at="m"):
        font = face(style, size)
        sw = 2 if style == "title" else 0
        l, t, r, b = self.draw.textbbox((0, 0), s, font=font, stroke_width=sw)
        x = round(x * S - {"l": l, "m": (l + r) / 2, "r": r}[at])
        y = round(y * S - (t + b) / 2)
        assert 39 * S <= x + l < x + r <= RIGHT * S and 0 < y + t < y + b < self.h * S, (s, (x + r) / S, (y + b) / S)
        self.draw.text((x, y), s, color, font=font, stroke_width=sw)

    def box(self, fill, *xy):
        self.draw.rectangle(points(xy), fill=fill)

    def line(self, fill, width, *xy):
        self.draw.line(points(xy), fill, width=round(S * width), joint="curve")

    def dot(self, fill, x, y, r):
        self.draw.ellipse(points((x - r, y - r, x + r, y + r)), fill=fill)

    def finish(self, path, note):
        for x in range(64, 1016, 28):
            self.line(TAN, 3, x, self.h - 104, x + 15, self.h - 104)
        self.text(540, self.h - 52, note, 30, MUTED, "body")
        result = self.image.resize((1080, self.h), Image.Resampling.LANCZOS)
        result.save(path, optimize=True)
        with Image.open(path) as saved:
            assert saved.size == result.size and saved.tobytes() == result.tobytes()
        print(path.name, result.size, path.stat().st_size)


def data():
    p = Poster(1400, "数字", "盐言故事 IP：四组平台口径数字", "新浪科技 · 无锡博报 · 12-21 双源报道", title_size=64)
    p.text(540, 344, "2026 无锡·知乎“网络文学+”产业合作对接会（12-20，惠山映月里）", 24, MUTED, "body")
    p.text(540, 378, "新浪科技 + 无锡博报双源；数字为知乎/盐言故事平台口径，未给统计方法", 24, MUTED, "body")

    # 版权合作
    p.box(PALE, 54, 396, 1026, 596)
    p.box(RED, 54, 396, 64, 596)
    p.text(96, 424, "版权合作 · 截至 2026 年 Q3 末", 26, MUTED, "body", at="l")
    p.text(96, 470, "2026 年版权合作作品总量同比增 34 倍", 28, INK, at="l")
    p.text(96, 512, "新浪科技原文用「暴增 34 倍」；未给绝对数量与统计方法", 25, INK, at="l")
    p.text(96, 552, "活动 12-20 无锡惠山映月里；数据为知乎/盐言平台口径", 24, MUTED, "body", at="l")

    # 改编上线
    p.box(PALE, 54, 608, 1026, 808)
    p.box(RED, 54, 608, 64, 808)
    p.text(96, 636, "改编上线 · 2026 年 Q3", 26, MUTED, "body", at="l")
    p.text(96, 682, "改编自盐言故事 IP 的漫剧、短剧突破 2000 部", 28, INK, at="l")
    p.text(96, 724, "折算约每天 22 部进入供给（本号复算：2000 ÷ 92 天）", 25, INK, at="l")
    p.text(96, 764, "10-28 媒体已披露同组数字（当时为平台单源稿）", 24, MUTED, "body", at="l")

    # 爆款率
    p.box(PALE, 54, 820, 1026, 1020)
    p.box(RED, 54, 820, 64, 1020)
    p.text(96, 848, "爆款率 · 2026 年 9 月单月", 26, MUTED, "body", at="l")
    p.text(96, 894, "IP 版权售卖改编爆款率 20%，单部最高播放量 12.8 亿", 28, INK, at="l")
    p.text(96, 936, "单月、单部口径；爆款判定标准与统计方法未公布", 25, INK, at="l")
    p.text(96, 976, "不能把 20% 或 12.8 亿外推为全年或整体水平", 24, MUTED, "body", at="l")

    # 储备
    p.box(PALE, 54, 1032, 1026, 1280)
    p.box(RED, 54, 1032, 64, 1280)
    p.text(96, 1062, "储备 · 无锡博报 12-21 口径", 26, MUTED, "body", at="l")
    p.text(96, 1110, "数百部 IP 售出影视版权，5000 多部制成有声剧", 28, INK, at="l")
    p.text(96, 1154, "近百万字现实题材储备于「盐珍阁」", 25, INK, at="l")
    p.text(96, 1194, "来源：无锡广电梁溪融媒体中心；未给书目与授权金额", 24, MUTED, "body", at="l")

    p.finish(FIG1, "据新浪科技、无锡博报 12-21 报道（双源）· 2026-12-22")


def stage():
    p = Poster(1400, "现场", "12-20 现场：榜单、基地与共创计划", "现场 · 惠山映月里 · 双源报道", title_size=60)
    p.text(540, 346, "现场发布：榜单、基地、共创计划（12-20，无锡惠山映月里）", 27, MUTED, "body")
    rows = [
        ("年度榜", "12-20 · 惠山映月里", [
            ("80 部作品、20 位优秀作者入选", 26, INK),
            ("覆盖 盐言三绝、短篇、中长篇、影视、短剧、漫剧等", 24, INK),
            ("完整名单未公布；《胤都异妖录》《河清海晏》为例", 24, MUTED)]),
        ("共创计划", "盐言故事 × 梁溪区", [
            ("「盐言故事×梁溪」影视人才与 IP 共创计划签约", 26, INK),
            ("星途闪耀、新脑科技、久时科技、梦唐传媒、尚林科技等", 24, INK),
            ("对接影视园区、AIGC 平台、短剧制作公司、词元超市", 25, INK)]),
        ("创作者基地", "崇安寺钟楼图书馆", [
            ("「无锡·盐言故事空间」落地梁溪区", 26, INK),
            ("提供采风、孵化、产业对接一体化载体", 25, INK),
            ("盐言故事首个创作者基地（新浪科技口径）", 25, MUTED)]),
        ("文旅线", "跟着故事游无锡", [
            ("「跟着盐言故事游无锡·梁溪首站」启动", 26, INK),
            ("惠山古镇、南长街、古运河成为行走素材库", 25, INK),
            ("惠山映月里万象街「盐言故事」主题市集", 25, MUTED)]),
        ("三场仪式", "签约 · 合作 · 启幕", [
            ("「盐言故事 落笔无锡」文化生态签约", 26, INK),
            ("「盐言故事 字映梁溪」影视短剧漫剧合作", 25, INK),
            ("「无锡·盐言故事空间」创作者基地启幕", 25, MUTED)]),
    ]
    for i, (big, desc, lines) in enumerate(rows):
        top = 372 + i * 184
        p.box(PALE, 54, top, 1026, top + 172)
        p.box(RED, 54, top, 64, top + 172)
        p.text(96, top + 52, big, 44, RED, at="l")
        p.text(96, top + 98, desc, 24, INK, "body", at="l")
        for k, (s, size, color) in enumerate(lines):
            p.text(RCOL, top + (42, 84, 126)[k], s, size, color, "body", at="l")
    p.finish(FIG2, "据新浪科技、无锡博报 12-21 报道整理（双源）· 2026-12-22")


if __name__ == "__main__":
    data()
    stage()
