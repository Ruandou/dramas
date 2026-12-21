"""218 | 公募基金 AI 投教短剧。画华夏基金 30 集短剧的剧信息、剧情、热度、表态，以及 5 家基金公司各自的做法。"""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FIG1 = BASE / "218_图1_华夏30集_1080.png"
FIG2 = BASE / "218_图2_基金公司做法_1080.png"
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
        self.text(64, 52, "一人短剧厂牌    /    公募投教", 36, PAPER, at="l")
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


def xia():
    p = Poster(1400, "作品", "华夏这30集讲了什么", "北京商报 / 中国证券报 · 12-18 上线")
    p.text(540, 344, "《投资江湖之秘籍风云录》· AI 武侠投教短剧 · 红果短剧 App", 24, MUTED, "body")
    p.text(540, 378, "30 集 · 总时长约 30 分钟 · 10 个常见投资误区单元、30 个剧情切片", 24, MUTED, "body")

    # 剧信息
    p.box(PALE, 54, 396, 1026, 596)
    p.box(RED, 54, 396, 64, 596)
    p.text(96, 424, "剧 · 12-18 上线红果短剧 App", 26, MUTED, "body", at="l")
    p.text(96, 470, "《投资江湖之秘籍风云录》30 集，总时长约 30 分钟", 28, INK, at="l")
    p.text(96, 512, "舞台「净值山庄」· 10 个常见投资误区单元 · 30 个剧情切片", 25, INK, "body", at="l")
    p.text(96, 552, "华夏基金：AI 武侠投教短剧，探索用 AI 生产内容", 24, MUTED, "body", at="l")

    # 剧情
    p.box(PALE, 54, 608, 1026, 808)
    p.box(RED, 54, 608, 64, 808)
    p.text(96, 636, "剧情 · 把常见投资误区写进江湖（北京商报）", 26, MUTED, "body", at="l")
    p.text(96, 678, "追涨杀跌 · 看短期排名 · 频繁折腾 · 信玄学 · 迷信暴富秘籍", 25, INK, at="l")
    p.text(96, 718, "满仓押注 · 盲目听信评论区 → 《闲钱入场》《长期持有》《分散配置》《理性看波动》", 23, INK, at="l")
    p.text(96, 758, "角色：风哥、榜一姐、老稳、玄玄子 · 中国基金报", 24, MUTED, "body", at="l")

    # 热度
    p.box(PALE, 54, 820, 1026, 1020)
    p.box(RED, 54, 820, 64, 1020)
    p.text(96, 848, "热度 · 红果站内「热度值」，不是播放量、不是收入", 26, MUTED, "body", at="l")
    p.text(96, 892, "北京商报：截至 12-20 18 时 1696 万热度、超 260 次收藏、106 次点赞", 25, INK, "body", at="l")
    p.text(96, 934, "中国证券报（12-20 19:29）：目前红果热度值已经超过 1800 万", 25, INK, "body", at="l")
    p.text(96, 974, "两个读数相隔一个多小时；热度值不是播放量，也不是收入", 24, MUTED, "body", at="l")

    # 华夏基金表态
    p.box(PALE, 54, 1032, 1026, 1280)
    p.box(RED, 54, 1032, 64, 1280)
    p.text(96, 1062, "华夏基金表态 · 探索用 AI 生产内容、拓展投教传播场景", 26, MUTED, "body", at="l")
    p.text(96, 1110, "「用老百姓听得懂、看得进去的烟火气表达，让专业投教真正走出圈层」", 28, INK, at="l")
    p.text(96, 1154, "投资者教育基地：继续围绕普通人的真实需求输出内容", 25, INK, "body", at="l")
    p.text(96, 1194, "北京商报：公募品牌部人士称脚本与成品均经合规审核、剧中有风险提示", 24, MUTED, "body", at="l")
    p.text(96, 1232, "中国基金报：有基金公司称剧本多次打磨修改，「与合规反复拉扯」", 24, MUTED, "body", at="l")

    p.finish(FIG1, "据北京商报、中国证券报、中国基金报报道整理 · 2026-12-21")


def firms():
    p = Poster(1400, "做法", "基金公司 AI 投教各做到哪一步", "北京商报 / 中国证券报 / 中国基金报 · 12 月")
    p.text(540, 346, "同一件事里的 5 家基金公司做法，逐条标出处和口径", 27, MUTED, "body")
    rows = [
        ("华夏基金", "30集武侠投教剧",
         [("《投资江湖之秘籍风云录》：30 集 · 约 30 分钟", 25, INK),
          ("10 个误区单元 · 30 个切片 · 红果短剧 App", 25, INK),
          ("红果热度 1696 万（12-20 18 时）→ 超 1800 万", 25, MUTED)]),
        ("易方达", "重生 · 穿越短视频",
         [("中国证券报：《这辈子投资我只做一件事》", 26, INK),
          ("《穿越回古代搞事业》在小红书等平台走红", 25, INK),
          ("把红利指数投资融进剧情", 25, MUTED)]),
        ("天弘基金", "小猫拟人角色",
         [("中国证券报：大喵今、妙脆角猫、喵德赛、喵娜", 26, INK),
          ("AI 短视频科普主动 ETF、算力、红利等热词", 25, INK),
          ("从近期热门话题切入，小猫形象受网友喜爱", 25, MUTED)]),
        ("永赢基金", "黄金股 AI 短剧",
         [("中国证券报：《穿越之觉醒理财系统》", 26, INK),
          ("首期聚焦黄金股投资；依托黄金股 ETF 经验", 25, INK),
          ("讲清黄金股为何比黄金弹性高", 25, MUTED)]),
        ("南方基金", "热梗 AI 短视频",
         [("北京商报：3、4 月《你是否在雪山救过一只白狐》", 25, INK),
          ("借热梗科普赎回费查询（南方基金服务+）", 25, INK),
          ("广发、兴证全球：虚拟 IP；兴全《研究员请回答》", 25, MUTED)]),
    ]
    for i, (big, desc, lines) in enumerate(rows):
        top = 372 + i * 184
        p.box(PALE, 54, top, 1026, top + 172)
        p.box(RED, 54, top, 64, top + 172)
        p.text(96, top + 52, big, 44, RED, at="l")
        p.text(96, top + 98, desc, 24, INK, "body", at="l")
        for k, (s, size, color) in enumerate(lines):
            p.text(440, top + (42, 84, 126)[k], s, size, color, "body", at="l")
    p.finish(FIG2, "据北京商报、中国证券报、中国基金报（转载页）整理 · 2026-12-21")


if __name__ == "__main__":
    xia()
    firms()
