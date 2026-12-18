"""211 | 广州光影花城。画 AIGC 创新中心三层机制与《焚香记》信息卡。"""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FIG1 = BASE / "211_图1_三层机制_1080.png"
FIG2 = BASE / "211_图2_焚香记信息卡_1080.png"
INK, PAPER, RED, GOLD = "#103E40", "#F9F2E1", "#B53421", "#DAB275"
TEAL, MUTED, TAN, PALE, MINT = "#126052", "#476360", "#D8C9A8", "#FFFDF5", "#DFEDE0"
FONTS = Path("/System/Library/Fonts")
S = 3


@lru_cache(None)
def face(style, size):
    path, idx = {
        "title": ("Supplemental/Songti.ttc", 0),
        "bold": ("Hiragino Sans GB.ttc", 2),
        "body": ("Hiragino Sans GB.ttc", 0),
    }[style]
    return ImageFont.truetype(str(FONTS / path), size*S, index=idx)


def points(xy):
    return tuple(round(x*S) for x in xy)


class Poster:
    def __init__(self, height, section, title, label):
        self.h = height
        self.image = Image.new("RGB", (1080*S, height*S), PAPER)
        self.draw = ImageDraw.Draw(self.image)
        self.box(INK, 0, 0, 1080, 103)
        self.text(64, 52, "一人短剧厂牌    /    光影花城", 36, PAPER, at="l")
        self.text(1016, 52, section, 36, PAPER, at="r")
        self.box(GOLD, 0, 110, 1080, 114)
        self.text(540, 212, title, 68, INK, "title")
        self.text(540, 302, label, 38, RED)

    def text(self, x, y, s, size, color=INK, style="bold", at="m"):
        font = face(style, size)
        sw = 2 if style == "title" else 0
        l, t, r, b = self.draw.textbbox((0, 0), s, font=font, stroke_width=sw)
        x = round(x*S - {"l": l, "m": (l+r)/2, "r": r}[at])
        y = round(y*S - (t+b)/2)
        assert 39*S <= x+l < x+r <= 1041*S and 0 < y+t < y+b < self.h*S, s
        self.draw.text((x, y), s, color, font=font, stroke_width=sw)

    def box(self, fill, *xy):
        self.draw.rectangle(points(xy), fill)

    def line(self, fill, width, *xy):
        self.draw.line(points(xy), fill, width=round(S*width), joint="curve")

    def finish(self, path, note):
        for x in range(64, 1016, 28):
            self.line(TAN, 3, x, self.h-104, x+15, self.h-104)
        self.text(540, self.h-52, note, 32, MUTED, "body")
        result = self.image.resize((1080, self.h), Image.Resampling.LANCZOS)
        result.save(path, optimize=True)
        with Image.open(path) as saved:
            assert saved.size == result.size and saved.tobytes() == result.tobytes()
        print(path.name, result.size, path.stat().st_size)


def platform():
    p = Poster(1400, "机制", "广州的AIGC微短剧平台", "一平台牵引 · 多平台入驻")
    p.box(INK, 54, 356, 1026, 432)
    p.text(540, 394, "AIGC视听内容与技术应用创新中心（市文广旅局指导）", 32, PALE)
    rows = (
        ("向上", RED, ("OPC（一人公司）生态社区", "集聚个体创意主体")),
        ("中间", TEAL, ("接入工具：七猫 IP 改编与剧本采买 · 爱奇艺纳逗Pro", "　　　　　咪咕悦创 · 明略科技爆米花", "接单平台：需求对接与交付验收")),
        ("向外", TEAL, ("依托国家对外文化贸易基地（广州）", "多语种本地化改编 + 海外渠道分发", "直达全球 136 个国家和地区")),
    )
    y = 452
    for tag, color, lines in rows:
        h = 96 + len(lines)*46
        p.box(PALE, 54, y, 1026, y+h)
        p.box(color, 54, y, 64, y+h)
        p.text(96, y+h/2, tag, 42, color, at="l")
        for k, ln in enumerate(lines):
            p.text(238, y+48 + k*46, ln, 32, INK if k == 0 else MUTED, "bold" if k == 0 else "body", at="l")
        y += h + 18
    p.box("#F6E7D2", 54, 1210, 1026, 1288)
    p.text(540, 1249, "报道未写：OPC 社区、接单平台的申请入口与条件", 36, RED)
    p.finish(FIG1, "据广州日报大洋网、南方都市报 12-17 报道整理 · 2026-12-18")


def card():
    p = Poster(1280, "信息卡", "《焚香记》信息卡", "真人实拍 + AI 延展 · 20 集")
    rows = (
        ("出品", "广州粤剧院"),
        ("承制", "汕头市自劳地文化创意有限公司"),
        ("主创", "导演 郑一见 ／ 领衔主演 李嘉宜、李伟骢"),
        ("方式", "真人实拍 + AI 延展（由同名粤剧舞台版衍生）"),
        ("规格", "20 集 × 每集 5—8 分钟，总时长约两小时"),
        ("首播", "2026-12-25 ／ 爱奇艺、红果短剧、七猫、咪咕视频"),
        ("节点", "适逢粤剧宗师红线女诞辰 101 周年"),
    )
    for i, (k, v) in enumerate(rows):
        y = 360 + i*96
        p.box(PALE, 54, y, 1026, y+86)
        p.box(MINT, 54, y, 164, y+86)
        p.text(109, y+43, k, 36, TEAL)
        p.text(190, y+43, v, 31, INK, "bold", at="l")
    p.box("#F6E7D2", 54, 1060, 1026, 1146)
    p.text(540, 1103, "「全球首个/首部」为两篇报道口径；AI 占比、成本与周期未披露", 32, RED)
    p.finish(FIG2, "据南方都市报 12-17 报道（记者许晓蕾）整理 · 2026-12-18")


if __name__ == "__main__":
    platform()
    card()
