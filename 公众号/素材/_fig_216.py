"""216 | 张江青创营。画 12-19 论坛发布的内容，以及五个数字的口径。"""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FIG1 = BASE / "216_图1_张江论坛发布_1080.png"
FIG2 = BASE / "216_图2_张江数字口径_1080.png"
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
        self.text(64, 52, "一人短剧厂牌    /    张江青创营", 36, PAPER, at="l")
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
        self.draw.rectangle(points(xy), fill=fill)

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


def forum():
    p = Poster(1400, "论坛", "张江青创营：论坛发布了什么", "浦东国际人才港论坛 AIGC 产业人才分论坛 · 12-19")
    p.text(540, 344, "指导：浦东新区人才工作局 · 浦东新区文化体育和旅游局 · 上海市张江科学城建设管理办公室", 21, MUTED, "body")
    p.text(540, 378, "主办：上海张江（集团）有限公司　承办：上海市金融数据港开发有限公司", 24, MUTED, "body")

    # 基地
    p.box(PALE, 54, 404, 1026, 604)
    p.box(RED, 54, 404, 64, 604)
    p.text(96, 434, "张江青创营 AIGC 短剧创业基地", 27, MUTED, "body", at="l")
    p.text(994, 434, "2026-03-27 揭牌", 25, MUTED, "body", at="r")
    p.text(96, 482, "累计入驻 18 家企业 · 注册资本 1.4 亿元", 36, INK, at="l")
    p.text(96, 530, "覆盖创作平台、内容制作、培训、投资、算力服务、海外发行等环节", 27, INK, "body", at="l")
    p.text(96, 570, "三大功能：AIGC 全链条培训体系 · 接单变现平台 · 全球发行服务", 27, INK, "body", at="l")

    # 三年目标
    p.box(PALE, 54, 620, 1026, 790)
    p.box(RED, 54, 620, 64, 790)
    p.text(96, 650, "三年目标 · 沈啸强（上海市金融数据港开发有限公司总经理）", 27, MUTED, "body", at="l")
    p.text(96, 698, "「努力在未来 3 年发展培育 1000 家 AIGC 领域的 OPC 企业」", 31, INK, at="l")
    p.text(96, 744, "已入驻 18 家是现状；1000 家是未来 3 年要培育的目标", 25, MUTED, "body", at="l")

    # 接单广场
    p.box(PALE, 54, 806, 1026, 1048)
    p.box(RED, 54, 806, 64, 1048)
    p.text(96, 836, "AIGC 视听内容接单广场 · 论坛发布，金融数据港牵头", 27, MUTED, "body", at="l")
    p.text(96, 882, "「四方共拓」：整合张江科学城 2.4 万家企业真实需求", 34, INK, at="l")
    p.text(96, 928, "金融数据港牵头 · 浦东融媒体中心支持 · 上海电信市场拓展 · 耘擎文化日常运营", 24, INK, "body", at="l")
    p.text(96, 970, "整合张江科学城 2.4 万家企业的宣传片、产品推广、文旅出海等真实业务需求", 25, INK, "body", at="l")
    p.text(96, 1012, "2.4 万家是需求池不是订单；发单量、成交额未披露；获奖作品可优先对接孵化", 25, MUTED, "body", at="l")

    # 张江杯
    p.box(PALE, 54, 1064, 1026, 1268)
    p.box(RED, 54, 1064, 64, 1268)
    p.text(96, 1094, "「张江杯」国际青年 AIGC 视听内容创新创业大赛 · 本届", 27, MUTED, "body", at="l")
    x = 96
    for label in ("45 部入围决赛", "10 部获奖", "一等奖《太空电梯》"):
        x = p.chip(x, 1118, label, 26) + 12
    p.text(96, 1198, "一等奖：陈强（南京中医药大学康复护理专业毕业），正考虑来沪就业或成立 OPC", 25, INK, "body", at="l")
    p.text(96, 1238, "圆桌话题：爆款短剧生产 · 创作工具迭代 · AI+视听人才标准 · 青年创业路径", 25, INK, "body", at="l")

    p.finish(FIG1, "据科技日报、上观新闻（网易号转载）报道整理 · 2026-12-21")


def numbers():
    p = Poster(1400, "口径", "张江这五个数字，各指什么", "科技日报 / 上观新闻（网易号转载）· 12-20")
    p.text(540, 346, "同一场论坛（12-19，张江科学会堂）：现状、目标、上限，逐项标清", 27, MUTED, "body")
    rows = [
        ("18 家", "已入驻（现状）",
         [("基地 2026-03-27 揭牌（张江青创营）", 26, INK),
          ("累计入驻企业 18 家，注册资本 1.4 亿元", 25, INK),
          ("覆盖创作、制作、培训、投资、算力、海外发行", 25, MUTED)]),
        ("1000 家", "三年目标（OPC）",
         [("沈啸强（上海市金融数据港开发有限公司总经理）", 24, INK),
          ("努力在未来 3 年发展培育 1000 家", 26, INK),
          ("AIGC 领域的 OPC 企业；目标是培育，不是现状", 25, MUTED)]),
        ("2.4 万家", "企业需求池（不是订单）",
         [("接单广场「四方共拓」：金融数据港牵头", 26, INK),
          ("浦东融媒体中心 · 上海电信 · 耘擎文化（上观）", 24, INK),
          ("整合 2.4 万家企业需求；发单量、成交额未披露", 24, MUTED)]),
        ("500 万元", "最高支持（上限）",
         [("顾姬兰（浦东新区文化产业促进中心）", 26, INK),
          ("品牌化项目最高可获 500 万元专项资金支持", 25, INK),
          ("上观称文化创意产业专项资金；细则、窗口未公布", 25, MUTED)]),
        ("全国首个", "仅见上观标题",
         [("上观标题：全国首个聚焦 AIGC 短剧的青创载体", 25, INK),
          ("上观正文与科技日报正文均写「全国率先」", 25, INK),
          ("无第三方认定；基地 3 月已揭牌，论坛是推介", 25, MUTED)]),
    ]
    for i, (big, desc, lines) in enumerate(rows):
        top = 372 + i * 184
        p.box(PALE, 54, top, 1026, top + 172)
        p.box(RED, 54, top, 64, top + 172)
        p.text(96, top + 52, big, 40 if i == 4 else 44, RED, at="l")
        p.text(96, top + 98, desc, 24, INK, "body", at="l")
        for k, (s, size, color) in enumerate(lines):
            p.text(440, top + (42, 84, 126)[k], s, size, color, "body", at="l")
    p.finish(FIG2, "据科技日报、上观新闻（网易号转载）报道整理 · 2026-12-21")


if __name__ == "__main__":
    forum()
    numbers()
