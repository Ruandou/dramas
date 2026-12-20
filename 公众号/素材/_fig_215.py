"""215 | 上海网文周。画开幕式报告的网文出海数字，以及沙龙里四个数字的口径。"""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FIG1 = BASE / "215_图1_报告里的网文出海_1080.png"
FIG2 = BASE / "215_图2_沙龙数字口径_1080.png"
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
        self.text(64, 52, "一人短剧厂牌    /    上海网文周", 36, PAPER, at="l")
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
        assert 39 * S <= x + l < x + r <= RIGHT * S and 0 < y + t < y + b < self.h * S, (s, (x + r) / S, (y + b) / S)
        self.draw.text((x, y), s, color, font=font, stroke_width=sw)

    def box(self, fill, *xy):
        self.draw.rectangle(points(xy), fill)

    def line(self, fill, width, *xy):
        self.draw.line(points(xy), fill, width=round(S * width), joint="curve")

    def dot(self, fill, x, y, r):
        self.draw.ellipse(points((x - r, y - r, x + r, y + r)), fill=fill)

    def chip(self, x, y, label, size=27, fill=MINT, color=TEAL, pad=28):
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


def report():
    p = Poster(1400, "报告", "报告里的网文出海", "《2026中国网络文学出海趋势报告》· 12-18 发布")
    p.text(540, 346, "以中国音像与数字出版协会行业调查和阅文集团材料为主要分析蓝本", 27, MUTED, "body")

    # 市场规模
    p.box(PALE, 54, 372, 1026, 552)
    p.box(RED, 54, 372, 64, 552)
    p.text(96, 406, "市场规模", 27, MUTED, "body", at="l")
    p.text(96, 452, "网文海外市场：29.05 亿元 → 69.83 亿元", 36, INK, at="l")
    p.text(96, 502, "· 2021 年 → 2025 年（「十四五」时期）", 28, INK, "body", at="l")
    p.text(96, 536, "这是网络文学海外市场规模，不是短剧市场", 26, MUTED, "body", at="l")

    # WebNovel
    p.box(PALE, 54, 572, 1026, 822)
    p.box(RED, 54, 572, 64, 822)
    p.text(96, 606, "WebNovel（起点国际）2026", 27, MUTED, "body", at="l")
    p.text(96, 652, "原创作品量百万级别，606 部阅读量破千万", 36, INK, at="l")
    p.text(96, 706, "· 签约作者中「00后」占半壁江山，「05后」同比增长超 50%", 28, INK, "body", at="l")
    p.text(96, 752, "· 12 月初 6 部入藏大英图书馆，累计 44 部；《诡秘之主》领跑", 28, INK, "body", at="l")
    p.text(96, 798, "· 《大秦》登美、英、法、比利时等七国相关榜单前五", 28, INK, "body", at="l")

    # AI 翻译
    p.box(PALE, 54, 842, 1026, 1012)
    p.box(TEAL, 54, 842, 1026, 848)
    p.text(86, 878, "AI 翻译", 29, TEAL, at="l")
    p.text(994, 878, "WebNovel 平台口径", 25, MUTED, "body", at="r")
    p.text(86, 928, "AI 翻译作品累计上线超 53000 部", 38, INK, at="l")
    p.text(86, 980, "其中超 3 万部是中国网文翻译作品", 27, INK, "body", at="l")

    # AI 漫剧
    p.box(PALE, 54, 1032, 1026, 1282)
    p.box(RED, 54, 1032, 64, 1282)
    p.text(96, 1066, "AI 漫剧 · ToonScroll（今年 5 月上线）", 27, MUTED, "body", at="l")
    x = 96
    for label in ("7 部播放破亿", "25 部破 5000 万", "115 部破 1000 万"):
        x = p.chip(x, 1090, label, 27) + 12
    p.text(96, 1182, "· 最受欢迎 10 部漫剧中，7 部改编自 WebNovel 原创小说", 28, INK, "body", at="l")
    p.text(96, 1228, "· 北京日报客户端提到《我人类的身份，被恶灵老婆曝光了》播放量破亿", 26, INK, "body", at="l")

    p.finish(FIG1, "据中新网、北京日报、上海证券报、澎湃新闻整理 · 2026-12-20")


def salon():
    p = Poster(1400, "沙龙", "沙龙里的数字，各指什么", "上海证券报 / 澎湃新闻报道 · 2026-12-19")
    p.text(540, 346, "12月18日两场主题沙龙：《出海新航道》《AI时代如何讲好故事》", 27, MUTED, "body")

    # 约 300 部
    p.box(PALE, 54, 372, 1026, 540)
    p.box(RED, 54, 372, 64, 540)
    p.text(96, 428, "约 300 部", 46, RED, at="l")
    p.text(96, 484, "奈飞 AI 辅助影视作品", 25, INK, "body", at="l")
    p.text(440, 414, "美国电影协会大中华区总裁、亚太区副总裁冯伟介绍", 24, INK, "body", at="l")
    p.text(440, 456, "「AI 辅助生成」含分镜、后期、发行、宣发等环节", 25, INK, "body", at="l")
    p.text(440, 500, "非奈飞官方披露；「影视作品」不是短剧", 25, MUTED, "body", at="l")

    # 约 30%
    p.box(PALE, 54, 552, 1026, 672)
    p.box(RED, 54, 552, 64, 672)
    p.text(96, 598, "约 30%", 46, RED, at="l")
    p.text(96, 646, "降本幅度", 25, INK, "body", at="l")
    p.text(440, 596, "冯伟转述的降本幅度；基线、统计期原文未给", 27, INK, "body", at="l")
    p.text(440, 638, "不能直接套到短剧制作成本上", 25, MUTED, "body", at="l")

    # D30
    p.box(PALE, 54, 684, 1026, 856)
    p.box(RED, 54, 684, 64, 856)
    p.text(96, 724, "D30 约 2%", 44, RED, at="l")
    p.chip(96, 760, "北美约 3%", 24, MINT, TEAL, 24)
    p.text(440, 720, "全球短剧应用第 30 天留存（DataEye 口径）", 27, INK, "body", at="l")
    p.text(440, 764, "庄雅云：多数用户看完一部剧即流失", 27, INK, "body", at="l")
    p.text(440, 808, "样本、平台范围、统计期未披露", 25, MUTED, "body", at="l")

    # 九成 -> 过半
    p.box(PALE, 54, 868, 1026, 1038)
    p.box(RED, 54, 868, 64, 1038)
    p.text(96, 914, "九成 → 过半", 42, RED, at="l")
    p.text(96, 978, "译制 → 本土内容", 25, INK, "body", at="l")
    p.text(440, 904, "早年间九成出海微短剧是译制内容", 27, INK, "body", at="l")
    p.text(440, 948, "预计今年年底海外本土内容占比达一半以上", 27, INK, "body", at="l")
    p.text(440, 996, "是预计，非已实现统计", 25, MUTED, "body", at="l")

    # 同场还有
    p.box(PALE, 54, 1060, 1026, 1288)
    p.box(TEAL, 54, 1060, 1026, 1066)
    p.text(86, 1098, "同场还有", 29, TEAL, at="l")
    p.text(86, 1148, "· 网文 IP 强连载属性，可提升短剧、漫剧爆款率、降低试错成本（庄雅云）", 26, INK, "body", at="l")
    p.text(86, 1194, "· 古羲：做漫剧开头三秒要抓人；预判明年 AI 互动影游、动画大电影有亮点", 26, INK, "body", at="l")
    p.text(86, 1240, "· 宋智群：《似锦》将登陆美国、加拿大、墨西哥 Fast Channel 频道", 26, INK, "body", at="l")

    p.finish(FIG2, "据上海证券报、澎湃新闻报道整理 · 2026-12-20")


if __name__ == "__main__":
    report()
    salon()
