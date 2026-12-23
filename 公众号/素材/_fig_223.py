"""223 | CNNIC 第58次报告：微短剧四组数字与口径。"""
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FIG1 = BASE / "223_图1_CNNIC微短剧数字_1080.png"
FIG2 = BASE / "223_图2_四组数字与口径_1080.png"
INK, PAPER, RED, GOLD = "#103E40", "#F9F2E1", "#B53421", "#DAB275"
MUTED, TAN, PALE = "#476360", "#D8C9A8", "#FFFDF5"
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
        self.text(64, 52, "一人短剧厂牌    /    CNNIC 报告", 36, PAPER, at="l")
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

    def box(self, fill, x, y, x1, y1):
        self.draw.rectangle(points((x, y, x1, y1)), fill=fill)

    def line(self, fill, width, *xy):
        self.draw.line(points(xy), fill, width=round(S * width), joint="curve")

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
    p = Poster(1400, "数据", "CNNIC 报告里的微短剧数字", "第58次《中国互联网络发展状况统计报告》· 12-23", title_size=64)
    p.text(540, 344, "数据截至 2026 年 9 月 · 网民 11.34 亿 · 互联网普及率 80.7%", 24, MUTED, "body")
    p.text(540, 378, "数字按央视新闻、光明日报「荧光实验室」转述整理（两源）", 24, MUTED, "body")

    # 微短剧用户
    p.box(PALE, 54, 396, 1026, 596)
    p.box(RED, 54, 396, 64, 596)
    p.text(96, 424, "微短剧用户 · 截至 2026 年 9 月", 26, MUTED, "body", at="l")
    p.text(96, 470, "7.7 亿人，较 2025 年 12 月增长 1.06 亿人", 30, INK, at="l")
    p.text(96, 512, "“用户规模增长最快的互联网应用”", 25, INK, at="l")
    p.text(96, 552, "IT之家：较 2025 年底提升 8.9 个百分点；本号换算 7.7÷11.34≈67.9%", 24, MUTED, "body", at="l")

    # 供给
    p.box(PALE, 54, 608, 1026, 808)
    p.box(RED, 54, 608, 64, 808)
    p.text(96, 636, "供给 · 下架与管理办法", 26, MUTED, "body", at="l")
    p.text(96, 682, "截至 9 月中旬，全网已下架微短剧 6.8 万部", 30, INK, at="l")
    p.text(96, 724, "《微短剧发展管理办法》9 月施行：AI 生成微短剧强制标注、分类备案", 25, INK, at="l")
    p.text(96, 764, "报告称行业精品化水平进一步提升；下架原因未分类、无平台明细", 24, MUTED, "body", at="l")

    # 出海
    p.box(PALE, 54, 820, 1026, 1020)
    p.box(RED, 54, 820, 64, 1020)
    p.text(96, 848, "出海 · 300 款应用与预计规模", 26, MUTED, "body", at="l")
    p.text(96, 894, "海外应用已突破 300 款；预计 2026 年出海 60 亿至 90 亿美元", 30, INK, at="l")
    p.text(96, 936, "AI 译制：字幕翻译、声线匹配、音画合成 6—7 小时一站式（IT之家）", 25, INK, at="l")
    p.text(96, 976, "IT之家按现汇率换算：约 402.74 亿至 604.12 亿元人民币", 24, MUTED, "body", at="l")

    # 同份报告的 AI 底数
    p.box(PALE, 54, 1032, 1026, 1280)
    p.box(RED, 54, 1032, 64, 1280)
    p.text(96, 1062, "同份报告的 AI 底数 · 与微短剧分开看", 26, MUTED, "body", at="l")
    p.text(96, 1110, "生成式 AI 用户 7.11 亿人，普及率 50.6%", 30, INK, at="l")
    p.text(96, 1150, "较 2025 年 12 月 +1.09 亿（+18.1%）；40 岁及以上占 35.7%", 25, INK, at="l")
    p.text(96, 1192, "AI 辅助消费决策的网民 1.91 亿（16.9%）", 24, MUTED, "body", at="l")
    p.text(96, 1234, "网络视频用户 11.03 亿（占网民 97.3%）；网民 11.34 亿（+836 万）", 24, MUTED, "body", at="l")

    p.finish(FIG1, "据央视新闻、光明日报转述 CNNIC 第58次报告 · 2026-12-23")


def stage():
    p = Poster(1400, "口径", "CNNIC 报告：四组数字与口径", "微短剧 7.7 亿 · 下架 6.8 万部 · 出海 300 款", title_size=64)
    p.text(540, 346, "数字按央视新闻、光明日报转述；67.9% 等换算为本号标注", 26, MUTED, "body")
    rows = [
        ("7.7亿", "微短剧用户（2026-09）", [
            ("较 2025 年 12 月 +1.06 亿，增长最快互联网应用", 24, INK),
            ("央视新闻、光明日报均转述 CNNIC 第58次报告", 24, INK),
            ("IT之家：较 2025 年底 +8.9 个百分点；本号换算 ≈67.9%", 24, MUTED)]),
        ("6.8万部", "全网下架（截至 9 月中旬）", [
            ("《微短剧发展管理办法》9 月施行", 24, INK),
            ("AI 生成微短剧强制标注、分类备案", 24, INK),
            ("下架原因未分类、无平台明细，不能推成违规比例", 24, MUTED)]),
        ("300款", "海外应用 / 预计出海", [
            ("预计 2026 年出海 60—90 亿美元", 24, INK),
            ("AI 译制 6—7 小时一站式（IT之家，据央视新闻）", 24, INK),
            ("IT之家换算约 402.74—604.12 亿元；未给测算方法", 24, MUTED)]),
        ("7.11亿", ("生成式 AI 用户 · 普及率 50.6%", 17), [
            ("较 2025 年 12 月 +1.09 亿（+18.1%）；40 岁+ 35.7%", 24, INK),
            ("AI 辅助消费决策的网民 1.91 亿，占网民 16.9%", 24, INK),
            ("不是“微短剧用户”数字：7.7 亿 ≠ 用 AI 看短剧的人", 24, MUTED)]),
    ]
    for i, (big, desc, lines) in enumerate(rows):
        top = 386 + i * 206
        p.box(PALE, 54, top, 1026, top + 192)
        p.box(RED, 54, top, 64, top + 192)
        p.text(96, top + 56, big, 44, RED, at="l")
        desc, dsize = desc if isinstance(desc, tuple) else (desc, 20)
        p.text(96, top + 106, desc, dsize, INK, "body", at="l")
        for k, (s, size, color) in enumerate(lines):
            p.text(RCOL, top + (46, 94, 142)[k], s, size, color, "body", at="l")
    p.text(540, 1244, "注：CNNIC 官网报告原文未打开；7.7 亿不是日活，未给统计定义。", 24, MUTED, "body")
    p.finish(FIG2, "据央视新闻、光明日报「荧光实验室」· 2026-12-23")


if __name__ == "__main__":
    data()
    stage()
