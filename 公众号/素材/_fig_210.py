"""210 | Meta Muse Video 2。画六项能力卡片与「三条去向」，不画未核实对比。"""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FIG1 = BASE / "210_图1_Muse能力_1080.png"
FIG2 = BASE / "210_图2_三条去向_1080.png"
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
        self.text(64, 52, "一人短剧厂牌    /    Meta Muse", 36, PAPER, at="l")
        self.text(1016, 52, section, 36, PAPER, at="r")
        self.box(GOLD, 0, 110, 1080, 114)
        self.text(540, 215, title, 70, INK, "title")
        self.text(540, 305, label, 38, RED)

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

    def arrow(self, fill, x0, y0, x1, y1, w=4, head=14):
        self.line(fill, w, x0, y0, x1, y1)
        d = 1 if y1 > y0 else -1
        self.line(fill, w, x1 - head, y1 - d*head, x1, y1, x1 + head, y1 - d*head)

    def finish(self, path, note):
        for x in range(64, 1016, 28):
            self.line(TAN, 3, x, self.h-104, x+15, self.h-104)
        self.text(540, self.h-52, note, 32, MUTED, "body")
        result = self.image.resize((1080, self.h), Image.Resampling.LANCZOS)
        result.save(path, optimize=True)
        with Image.open(path) as saved:
            assert saved.size == result.size and saved.tobytes() == result.tobytes()
        print(path.name, result.size, path.stat().st_size)


def abilities():
    p = Poster(1400, "能力", "Muse Video 2 能做什么", "一次 30 秒 · 音画同步 · 能改能接")
    cards = (
        ("最长 30 秒", "音频与画面同步"),
        ("一句多场景", "一个指令生成多段并自动拼接"),
        ("延长片段", "延续动作、光影、音频"),
        ("参考一致", "用图片或视频保角色风格"),
        ("关键帧编辑", "选中一帧，用文字改画面"),
        ("Content Seal", "生成内容带隐形水印"),
    )
    for i, (name, sub) in enumerate(cards):
        col, row = i % 2, i // 2
        x, y = 54 + col*496, 366 + row*224
        p.box(PALE, x, y, x+476, y+200)
        p.box(RED if i == 4 else TEAL, x, y, x+8, y+200)
        p.text(x+36, y+64, name, 42, INK, at="l")
        p.text(x+36, y+136, sub, 30, MUTED, "body", at="l")
    p.box("#F6E7D2", 54, 1076, 1026, 1150)
    p.text(540, 1113, "报道未提短剧、未提大陆可用性；API 定价与使用限制未公布", 34, RED)
    p.finish(FIG1, "据 IT之家、界面新闻、华尔街见闻 2026-12-16/17 报道整理")


def routes():
    p = Poster(1280, "去向", "一个模型，三条去向", "开发者、广告工具、旗下 App")
    p.box(INK, 54, 366, 1026, 470)
    p.text(540, 406, "Muse Video 2  /  Muse Image 2", 42, PAPER)
    p.text(540, 450, "当地时间 12 月 16 日发布  ·  已上架 Meta Model API", 28, GOLD, "body")
    cols = (
        (54, "开发者", ("Meta Model API", "直接调用两款模型", "生成与编辑视频、图像")),
        (389, "广告", ("Advantage+ 创意工具", "→ 图像生成", "Ads Creative Studio", "→ 视频生成")),
        (724, "旗下 App", ("Instagram：Restyle 特效", "Edits：新视觉特效", "WhatsApp：Meta AI 升级")),
    )
    for x, tag, lines in cols:
        p.arrow(TEAL, x+154, 472, x+154, 548)
        p.box(PALE, x, 552, x+308, 880)
        p.box(TEAL, x, 552, x+308, 566)
        p.text(x+154, 606, tag, 40, INK)
        for k, ln in enumerate(lines):
            p.text(x+22, 660 + k*40, ln, 22, MUTED, "body", at="l")
    p.text(540, 926, "安全机制：安全训练 · 请求审核 · 生成内容检查", 30, TEAL)
    p.text(540, 974, "所有生成内容带 Content Seal 隐形水印", 30, TEAL)
    p.text(540, 1032, "三篇报道均未提短剧、未提大陆可用性、未公布定价与限制", 30, RED)
    p.finish(FIG2, "据 IT之家、界面新闻、华尔街见闻报道整理 · 2026-12-18")


if __name__ == "__main__":
    abilities()
    routes()
