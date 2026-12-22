"""219 | 横店 AI 冲击。画 1—11 月剧组数字与 7 月扶持的效果，以及被替代与长出来的岗位。"""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FIG1 = BASE / "219_图1_横店数字_1080.png"
FIG2 = BASE / "219_图2_被替代与长出来_1080.png"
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
        self.text(64, 52, "一人短剧厂牌    /    横店", 36, PAPER, at="l")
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
    p = Poster(1400, "数据", "横店1—11月的数字与7月扶持", "中新网「三里河」· 12-21 单源报道")
    p.text(540, 344, "2026 年 1—11 月 · 横店接待剧组数（横店提供给「三里河」的数据）", 24, MUTED, "body")
    p.text(540, 378, "「数据显示」「统计显示」——原文未写第三方复核，统计项定义也未给", 24, MUTED, "body")

    # 数字
    p.box(PALE, 54, 396, 1026, 596)
    p.box(RED, 54, 396, 64, 596)
    p.text(96, 424, "数字 · 1—11 月接待剧组（横店口径）", 26, MUTED, "body", at="l")
    p.text(96, 470, "传统剧剧组 364 个，同比减少 22.39%", 28, INK, at="l")
    p.text(96, 512, "竖屏剧剧组 3223 个，同比减少 6.85%", 28, INK, at="l")
    p.text(96, 552, "负责人：真人竖屏短剧的开机规模、整体制作体量有所回落", 24, MUTED, "body", at="l")

    # AI 用到哪
    p.box(PALE, 54, 608, 1026, 808)
    p.box(RED, 54, 608, 64, 808)
    p.text(96, 636, "AI 用到哪 · 负责人说法（横店口径）", 26, MUTED, "body", at="l")
    p.text(96, 678, "标准化群像大场面、吊威亚、爆破等高成本高风险镜头", 25, INK, at="l")
    p.text(96, 718, "越来越多借助 AI 生成辅助完成，不再全部依赖实拍", 25, INK, at="l")
    p.text(96, 758, "「AI 现阶段更多是效率工具」；核心戏份、人物表演、关键场景落地横店实拍", 24, MUTED, "body", at="l")

    # 7 月扶持
    p.box(PALE, 54, 820, 1026, 1020)
    p.box(RED, 54, 820, 64, 1020)
    p.text(96, 848, "7 月扶持 · 免费用 70 万平方米", 26, MUTED, "body", at="l")
    p.text(96, 892, "50 万平方米摄影棚 + 20 万平方米现代戏场景免费使用", 25, INK, at="l")
    p.text(96, 934, "60 元/晚剧组置景用房 · 续集专项回馈 · 向现代戏、电影、综艺倾斜", 25, INK, at="l")
    p.text(96, 974, "本号 157 引的「70 余万平摄影棚 + 新增超 20 万平场景」与本篇分项对不上", 24, MUTED, "body", at="l")

    # 效果
    p.box(PALE, 54, 1032, 1026, 1280)
    p.box(RED, 54, 1032, 64, 1280)
    p.text(96, 1062, "效果 · 三季度对比二季度（环比，不是同比）", 26, MUTED, "body", at="l")
    p.text(96, 1110, "现代戏、院线电影项目 +60% · 竖屏短剧项目 +25%", 28, INK, at="l")
    p.text(96, 1154, "前三季度入境游客 +245% · 「十一」单日开拍体验组超 60 组", 25, INK, at="l")
    p.text(96, 1194, "暑期起 388 元「短剧拍摄体验」·「横店落地签」「全资进组」", 25, INK, at="l")
    p.text(96, 1232, "环比数字与游客数据同为横店口径；政策 7 月落地，未见同比数", 24, MUTED, "body", at="l")

    p.finish(FIG1, "据中新网「三里河」12-21 报道整理（单源）· 2026-12-22")


def stage():
    p = Poster(1400, "片场", "AI 冲击下：被替代与长出来的", "中新网「三里河」· 12-21 报道")
    p.text(540, 346, "同一篇报道里的五组说法，逐条标出处和口径", 27, MUTED, "body")
    rows = [
        ("替身", "AI 优先替代方向",
         [("横店观察：替身岗位收缩最为明显", 26, INK),
          ("背景路人群像、演员替身是 AI 优先替代方向", 25, INK),
          ("原文未给岗位数量；属横店观察，非统计", 25, MUTED)]),
        ("中腰部", "承压的演员",
         [("依赖套路化表演、同质化面孔的中腰部演员承压", 26, INK),
          ("有辨识度的实力派替代性低，仍是精品剧刚需", 25, INK),
          ("横店观察，非统计数据；原文未给人数", 25, MUTED)]),
        ("横漂", "转型的三个新去处",
         [("游客短剧指导、沉浸式演艺造梦师、实景互动演员", 26, INK),
          ("承接游客短剧拍摄、景区常态化演艺秀", 25, INK),
          ("横店引导转型；原文未给人数", 25, MUTED)]),
        ("AI 新岗", "复合型人才紧缺",
         [("AI 提示词工程师、AI 分镜师、虚拟制片统筹", 26, INK),
          ("数字人调校师等新岗位；复合型人才紧缺", 25, INK),
          ("要求：把片场审美、实拍经验注入 AI 生产流程", 25, MUTED)]),
        ("OPC", "数智影视创孵中心",
         [("成立 4 个多月，吸纳公司近 20 家", 26, INK),
          ("扶持小微工作室、独立创作者", 25, INK),
          ("入驻：枫叶互动、巨豹互娱等（带动近千名就业）", 25, MUTED)]),
    ]
    for i, (big, desc, lines) in enumerate(rows):
        top = 372 + i * 184
        p.box(PALE, 54, top, 1026, top + 172)
        p.box(RED, 54, top, 64, top + 172)
        p.text(96, top + 52, big, 44, RED, at="l")
        p.text(96, top + 98, desc, 24, INK, "body", at="l")
        for k, (s, size, color) in enumerate(lines):
            p.text(440, top + (42, 84, 126)[k], s, size, color, "body", at="l")
    p.finish(FIG2, "据中新网「三里河」12-21 报道整理（单源）· 2026-12-22")


if __name__ == "__main__":
    data()
    stage()
