"""217 | 巨日禄杰夫称远离Seedance。画杰夫的理由、巨日禄的打算、火山引擎回应，以及 Seedance 相关数字口径。"""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FIG1 = BASE / "217_图1_杰夫理由_1080.png"
FIG2 = BASE / "217_图2_Seedance数字_1080.png"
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
        self.text(64, 52, "一人短剧厂牌    /    巨日禄", 36, PAPER, at="l")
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


def reasons():
    p = Poster(1400, "理由", "杰夫为什么想远离Seedance", "时代财经 / 凤凰网科技 · 12-18 发文")
    p.text(540, 344, "巨日禄创始人杰夫 12-18 发文（时代财经称朋友圈）· 原帖未见全文", 24, MUTED, "body")
    p.text(540, 378, "两家报道：凤凰网科技（21:02）与时代财经（20:46），转述口径有差别", 24, MUTED, "body")

    # 理由①
    p.box(PALE, 54, 396, 1026, 552)
    p.box(RED, 54, 396, 64, 552)
    p.text(96, 424, "理由 ① 多重挤压 · 时代财经转述", 26, MUTED, "body", at="l")
    p.text(96, 462, "深度绑定 Seedance 会陷入平台、模型、流量的多重挤压", 30, INK, at="l")
    p.text(96, 498, "凤凰网科技版：第三方 AI 视频工具如与 Seedance 深度绑定，", 25, INK, "body", at="l")
    p.text(96, 532, "可能面临来自模型、平台和流量等多方面的竞争压力", 25, INK, "body", at="l")

    # 理由②
    p.box(PALE, 54, 564, 1026, 724)
    p.box(RED, 54, 564, 64, 724)
    p.text(96, 594, "理由 ② 全链条多个环节都要向字节付费", 26, MUTED, "body", at="l")
    p.text(96, 640, "番茄小说版权 → Seedance 模型调用 → 广告投流", 32, INK, at="l")
    p.text(96, 684, "从版权、模型调用再到投流，全链条多个环节都要向字节付费", 25, INK, "body", at="l")

    # 理由③
    p.box(PALE, 54, 736, 1026, 844)
    p.box(RED, 54, 736, 64, 844)
    p.text(96, 764, "理由 ③ 定价与平台能力 · 时代财经转述", 26, MUTED, "body", at="l")
    p.text(96, 808, "「Seedance 定价偏高；平台有能力脱离该模型」", 32, INK, at="l")

    # 巨日禄的打算
    p.box(PALE, 54, 856, 1026, 1040)
    p.box(RED, 54, 856, 64, 1040)
    p.text(96, 884, "巨日禄的打算 · 两家写法有差别", 26, MUTED, "body", at="l")
    p.text(96, 920, "时代财经：计划降低对 Seedance 的依赖，转向多模型接入", 26, INK, "body", at="l")
    p.text(96, 954, "时代财经：将核心壁垒放在自有工作流与服务体系上", 25, INK, "body", at="l")
    p.text(96, 986, "凤凰网科技：将退出与 Seedance 的合作，转向接入多个模型", 25, INK, "body", at="l")
    p.text(96, 1018, "「退出到哪一步」两家都没给细节；原帖未见全文", 24, MUTED, "body", at="l")

    # 火山引擎回应
    p.box(PALE, 54, 1052, 1026, 1280)
    p.box(RED, 54, 1052, 64, 1280)
    p.text(96, 1082, "火山引擎回应 · 相关负责人（非官方公告）", 26, MUTED, "body", at="l")
    p.text(96, 1126, "「视频生成和大模型行业属于充分竞争的市场」", 30, INK, at="l")
    p.text(96, 1168, "「客户可以自由比较、自由切换模型，模型和工具的选择权始终在客户手中」", 26, INK, at="l")
    p.text(96, 1206, "抖音、红果等平台未限制客户使用其他模型和工具；Seedance 保持开放合作", 25, INK, "body", at="l")
    p.text(96, 1244, "Seedance 客户覆盖影视、广告、电商、游戏等；未单独回应定价与「脱离」说法", 24, MUTED, "body", at="l")

    p.finish(FIG1, "据时代财经、凤凰网科技报道整理 · 2026-12-21")


def numbers():
    p = Poster(1400, "口径", "Seedance 的几组数字和说法", "凤凰网科技 / 时代财经 · 12-18")
    p.text(540, 346, "同一事件里的客户、收入、算力与回应，逐项标明出处和边界", 27, MUTED, "body")
    rows = [
        ("腾讯·B站", "凤凰「了解到」，未确认",
         [("凤凰网科技：客户包括多家头部互联网公司", 26, INK),
          ("腾讯位列 Seedance 中国区客户前三", 25, INK),
          ("哔哩哔哩进入中国区客户前十；未获公司确认", 25, MUTED)]),
        ("50%+", "海外收入占比（转述）",
         [("凤凰网科技：火山引擎总裁谭待此前披露", 26, INK),
          ("Seedance 一半以上的收入来自海外", 25, INK),
          ("国内短剧业务占比较小；未回原文", 25, MUTED)]),
        ("1.4%", "视频生成 Token 占比",
         [("时代财经：字节 CEO 梁汝波 12-16 介绍", 26, INK),
          ("Seedance 视频算力使用淘汰下来的旧算力芯片", 25, INK),
          ("视频生成 Token 只占字节全部推理 Token 的 1.4%", 24, MUTED)]),
        ("原帖", "未见全文（两家转述）",
         [("凤凰网科技 12-18 21:02（作者/董雨晴）", 26, INK),
          ("时代财经 12-18 20:46（网易号转载）", 25, INK),
          ("两家写法不同：退出合作 vs 降低依赖转向多模型", 25, MUTED)]),
        ("火山引擎", "相关负责人回应",
         [("「客户可以自由比较、自由切换模型」", 24, INK),
          ("「抖音、红果未限制客户使用其他模型和工具」", 25, INK),
          ("非官方公告；未回应定价偏高与平台脱离该模型", 25, MUTED)]),
    ]
    for i, (big, desc, lines) in enumerate(rows):
        top = 372 + i * 184
        p.box(PALE, 54, top, 1026, top + 172)
        p.box(RED, 54, top, 64, top + 172)
        p.text(96, top + 52, big, 40 if i == 4 else 44, RED, at="l")
        p.text(96, top + 98, desc, 24, INK, "body", at="l")
        for k, (s, size, color) in enumerate(lines):
            p.text(440, top + (42, 84, 126)[k], s, size, color, "body", at="l")
    p.finish(FIG2, "据凤凰网科技、时代财经报道整理 · 2026-12-21")


if __name__ == "__main__":
    reasons()
    numbers()
