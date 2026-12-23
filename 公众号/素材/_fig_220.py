"""220 | 「AI+网络视听」调研报告。画成本/产量/回本线，以及五种平台合作模式。"""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FIG1 = BASE / "220_图1_成本产量回本_1080.png"
FIG2 = BASE / "220_图2_五种合作模式_1080.png"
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
    def __init__(self, height, section, title, label, title_size=68):
        self.h = height
        self.image = Image.new("RGB", (1080 * S, height * S), PAPER)
        self.draw = ImageDraw.Draw(self.image)
        self.box(INK, 0, 0, 1080, 103)
        self.text(64, 52, "一人短剧厂牌    /    报告", 36, PAPER, at="l")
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
    p = Poster(1400, "成本", "AI短剧的成本、产量与回本线", "流媒体网·视听潮 · 12-21 单源报告")
    p.text(540, 344, "《2026年“AI+网络视听”调研报告》（林沛｜视听潮，12-21）", 24, MUTED, "body")
    p.text(540, 378, "数字为报告口径或转述口径；转述 DataEye 等数据，未回查原始报告", 24, MUTED, "body")

    # 每分钟成本
    p.box(PALE, 54, 396, 1026, 596)
    p.box(RED, 54, 396, 64, 596)
    p.text(96, 424, "每分钟成本 · 报告口径", 26, MUTED, "body", at="l")
    p.text(96, 470, "AI 真人短剧：约 4000～5000 元/分钟 → 约 1000 元", 28, INK, at="l")
    p.text(96, 512, "AI 漫剧：2024 年约 1.5 万元/分钟 → 2026 年约 1000 元", 25, INK, at="l")
    p.text(96, 552, "报告原话：AI真人短剧每分钟成本约4000～5000元，2026年降到约1000元", 24, MUTED, "body", at="l")

    # 一部剧
    p.box(PALE, 54, 608, 1026, 808)
    p.box(RED, 54, 608, 64, 808)
    p.text(96, 636, "一部剧 · 总成本（报告换算示例）", 26, MUTED, "body", at="l")
    p.text(96, 678, "60 集×2 分钟腰部剧：真人五六十万元 → AI 不到 20 万元", 28, INK, at="l")
    p.text(96, 718, "一部 AI 漫剧总成本约 10 万～12 万元", 25, INK, at="l")
    p.text(96, 758, "承制报价 1000～2000 元/分钟（高品质 3000～5000 元）——成本≠报价", 24, MUTED, "body", at="l")

    # 产量
    p.box(PALE, 54, 820, 1026, 1020)
    p.box(RED, 54, 820, 64, 1020)
    p.text(96, 848, "产量 · 上线微短剧（报告口径）", 26, MUTED, "body", at="l")
    p.text(96, 892, "前 8 个月上线 43 万部，是 2025 全年的 13 倍，AI 剧占比超九成", 28, INK, at="l")
    p.text(96, 934, "2026 一季度：约 12.8 万部，其中 AI 微短剧约 12.2 万部（超 95%）", 25, INK, at="l")
    p.text(96, 974, "两个区间、口径不同；报告未标统计方，不能互相换算", 24, MUTED, "body", at="l")

    # 回本
    p.box(PALE, 54, 1032, 1026, 1280)
    p.box(RED, 54, 1032, 64, 1280)
    p.text(96, 1062, "回本 · DataEye 口径（报告转述）", 26, MUTED, "body", at="l")
    p.text(96, 1110, "上半年抖音端 AI 剧与漫剧 22.19 万部，破亿 1055 部（0.47%）", 28, INK, at="l")
    p.text(96, 1154, "以 5000 万播放为回本门槛，达标不足 1.3%——约每 77 部 1 部", 25, INK, at="l")
    p.text(96, 1194, "AI 漫剧爆款率不足 0.1%；春节档真人短剧上线量约 AI 剧 1/50", 25, INK, at="l")
    p.text(96, 1232, "总播放量却是 AI 剧的 25 倍；均为报告转述口径、未回查原始报告", 24, MUTED, "body", at="l")

    p.finish(FIG1, "据流媒体网·视听潮 12-21 调研报告整理（单源）· 2026-12-22")


def stage():
    p = Poster(1400, "模式", "五种合作模式：谁出钱、谁拿版权", "流媒体网·视听潮 · 12-21 报告归纳", title_size=62)
    p.text(540, 346, "2026 年平台与 AI 创作者的五种主流合作模式（报告归纳，可混合）", 27, MUTED, "body")
    rows = [
        ("定制承制", "平台全额投资",
         [("版权归平台；团队拿固定承制费，现金流稳", 26, INK),
          ("每分钟 1000～2000 元；高品质 3000～5000 元", 25, INK),
          ("30 集以上总预算多数 7 万～20 万元；例《封刀》", 25, MUTED)]),
        ("自制进组", "以岗位身份进组",
         [("AI 导演、美术、后期进组，领岗位薪酬、无分成", 26, INK),
          ("版权全归平台；多用于 S 级自制、重大主题 AIGC", 25, INK),
          ("例 芒果 TV 灵创剧场部分重点 IP 系列项目", 25, MUTED)]),
        ("分账自主", "自筹成本、平台分账",
         [("版权归创作方、无保底；中小 AI 短剧团队最多用", 26, INK),
          ("30 集以上算力+人工综合成本普遍 7 万～8 万元", 25, INK),
          ("分账超过这条线才回本；爆款小概率、大量不盈利", 25, MUTED)]),
        ("创投孵化", "大赛、创投大会、创作营",
         [("给 IP、算力、种子投资、绿色通道、流量扶持", 26, INK),
          ("如 爱奇艺纳逗 AIGC 创投大会、B 站 AI 影像大赛", 25, INK),
          ("获奖≠落地：大量项目止步样片，一轮游不少", 25, MUTED)]),
        ("工具自助", "开放工具、不签约",
         [("开放 AI 工作台、剪辑、生成工具，自助上线", 26, INK),
          ("收益来自平台通用分账；统一审核与 AIGC 标识", 25, INK),
          ("剪映、腾讯 Work Rally、B 站工具；无定向扶持", 25, MUTED)]),
    ]
    for i, (big, desc, lines) in enumerate(rows):
        top = 372 + i * 184
        p.box(PALE, 54, top, 1026, top + 172)
        p.box(RED, 54, top, 64, top + 172)
        p.text(96, top + 52, big, 44, RED, at="l")
        p.text(96, top + 98, desc, 24, INK, "body", at="l")
        for k, (s, size, color) in enumerate(lines):
            p.text(440, top + (42, 84, 126)[k], s, size, color, "body", at="l")
    p.finish(FIG2, "据流媒体网·视听潮 12-21 调研报告整理（单源）· 2026-12-22")


if __name__ == "__main__":
    data()
    stage()
