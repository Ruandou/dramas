"""222 | 2026 金橙指数：指标权重与样本，以及微短剧四个走向。"""
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FIG1 = BASE / "222_图1_金橙指数指标_1080.png"
FIG2 = BASE / "222_图2_微短剧四个走向_1080.png"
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
        self.text(64, 52, "一人短剧厂牌    /    金橙指数", 36, PAPER, at="l")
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
    p = Poster(1400, "指标", "金橙指数：四项一级指标与权重", "新华社 · 广电智库 · 北京商报 · 三源报道", title_size=64)
    p.text(540, 344, "2026 金橙指数发布会（12-22，北京房山）· 中国网络视听协会发布", 24, MUTED, "body")
    p.text(540, 378, "指标为协会发布口径；权重为约数，具体算法未披露", 24, MUTED, "body")

    # 一级指标
    p.box(PALE, 54, 396, 1026, 596)
    p.box(RED, 54, 396, 64, 596)
    p.text(96, 424, "一级指标 · 四项", 26, MUTED, "body", at="l")
    p.text(96, 470, "传播力 · 引导力 · 影响力 · 公信力", 30, INK, at="l")
    p.text(96, 512, "传播力、影响力、公信力组成客观指数；引导力为专业指数", 25, INK, at="l")
    p.text(96, 552, "客观指数权重约占 2/3，专业指数约占 1/3", 24, MUTED, "body", at="l")

    # 权重结构
    p.box(PALE, 54, 608, 1026, 808)
    p.box(RED, 54, 608, 64, 808)
    p.text(96, 636, "权重结构 · 约数", 26, MUTED, "body", at="l")
    p.text(96, 682, "客观指数约 2/3，引导力约 1/3", 28, INK, at="l")
    p.text(96, 724, "客观：播放、社交热度、搜索热度、用户反馈等 7 项二级、20 余项三级", 25, INK, at="l")
    p.text(96, 764, "专业：思想性、观赏性、艺术性、创新性 + 媒体、评论、从业者舆情", 24, MUTED, "body", at="l")

    # 样本与窗口
    p.box(PALE, 54, 820, 1026, 1020)
    p.box(RED, 54, 820, 64, 1020)
    p.text(96, 848, "样本 · 观测窗口", 26, MUTED, "body", at="l")
    p.text(96, 894, "2025 年 6 月—2026 年 10 月上线播出作品", 28, INK, at="l")
    p.text(96, 936, "七个品类、逾 50 万部；数据处理规模达千亿级", 25, INK, at="l")
    p.text(96, 976, "微短剧 · 播客 · 综艺 · 纪录片 · 动画片 · 网络故事片 · 电视剧（网络剧）", 23, MUTED, "body", at="l")

    # 出品与工具
    p.box(PALE, 54, 1032, 1026, 1280)
    p.box(RED, 54, 1032, 64, 1280)
    p.text(96, 1062, "出品与工具", 26, MUTED, "body", at="l")
    p.text(96, 1110, "中国网络视听协会出品；中国传媒大学国家传播创新研究中心参与设计开发", 25, INK, at="l")
    p.text(96, 1150, "清华、北大、人大、云合数据提供学术与技术支持；连续发布三年", 24, INK, at="l")
    p.text(96, 1192, "上线常态化监测平台；微信小程序「金橙表现力」面向全行业开放", 24, MUTED, "body", at="l")
    p.text(96, 1234, "专业版数据看板面向主管部门；发布会与房山区政府联办", 24, MUTED, "body", at="l")

    p.finish(FIG1, "据新华社、国家广电智库、北京商报（三源）· 2026-12-23")


def stage():
    p = Poster(1400, "走向", "微短剧的四个走向", "协会秘书长周结概括 · 新华社 12-22 报道", title_size=68)
    p.text(540, 346, "2026 金橙指数微短剧板块：四个走向与代表作品", 27, MUTED, "body")
    rows = [
        ("多元跨越", "“套路复刻”到“多元跨越”", [
            ("《马背摇篮》《扁担银行》：挖掘红色主题", 24, INK),
            ("《荆棘花开》：家暴防治、未成年人保护入悬疑", 24, INK),
            ("《万家灯火之小巷无小事》：取材基层治理案例", 24, INK)]),
        ("人物驱动", "“钩子驱动”到“人物驱动”", [
            ("《盛夏芬德拉》：构图、光影、声音对标电影化", 24, INK),
            ("《小满人间》：寒冬实景，摒弃同质化网红滤镜", 24, INK),
            ("《冒姓琅琊》系列第三部：追更动力转向人物命运", 24, INK)]),
        ("IP 系列", "“单部爆款”到“IP 系列”", [
            ("某短剧平台系列 IP：8 月 23 个，9 月增至 41 个", 24, INK),
            ("AI 剧百强榜：61 部为系列续作", 24, INK),
            ("一些高分系列超 10 季；平台与榜单未点名", 24, MUTED)]),
        ("全民共创", "“科班主导”到“全民共创”", [
            ("《持械入宋》：6 名主创非科班，播放破 120 亿次", 24, INK),
            ("缙云《好一朵山茶花》：第一集播放超 30 万次", 24, INK),
            ("带动当地茶油产业增收超百万元", 24, MUTED)]),
    ]
    for i, (big, desc, lines) in enumerate(rows):
        top = 386 + i * 206
        p.box(PALE, 54, top, 1026, top + 192)
        p.box(RED, 54, top, 64, top + 192)
        p.text(96, top + 56, big, 44, RED, at="l")
        p.text(96, top + 106, desc, 20, INK, "body", at="l")
        for k, (s, size, color) in enumerate(lines):
            p.text(RCOL, top + (46, 94, 142)[k], s, size, color, "body", at="l")
    p.text(540, 1244, "注：某短剧平台、AI 剧百强榜未点名；120 亿次为新华社/协会口径，未给统计方法。", 24, MUTED, "body")
    p.finish(FIG2, "据新华社 12-22、国家广电智库 12-23 报道 · 2026-12-23")


if __name__ == "__main__":
    data()
    stage()
