"""224 | AIPPI 2026 版权典型案件：四件涉短剧与 AI 案 & 三组裁判分界线。"""
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FIG1 = BASE / "224_图1_四件涉短剧AI典型案_1080.png"
FIG2 = BASE / "224_图2_三组裁判分界线_1080.png"
INK, PAPER, RED, GOLD = "#1B1D1A", "#F5EFE0", "#B53421", "#B9AE96"
MUTED, TAN, PALE = "#5C5649", "#C8BEAA", "#FCF8EE"
TEAL = "#103E40"
FONTS = Path("/System/Library/Fonts")
S = 3
RIGHT = 1026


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
    def __init__(self, height, section, title, label, title_size=60):
        self.h = height
        self.image = Image.new("RGB", (1080 * S, height * S), PAPER)
        self.draw = ImageDraw.Draw(self.image)
        self.box(INK, 0, 0, 1080, 96)
        self.text(56, 48, "一人短剧厂牌    /    版权判例", 34, PAPER, at="l")
        self.text(1024, 48, section, 34, PAPER, at="r")
        self.box(RED, 0, 102, 1080, 106)
        self.text(540, 200, title, title_size, INK, "title")
        self.text(540, 286, label, 30, RED)

    def text(self, x, y, s, size, color=INK, style="bold", at="m"):
        font = face(style, size)
        sw = 2 if style == "title" else 0
        l, t, r, b = self.draw.textbbox((0, 0), s, font=font, stroke_width=sw)
        x = round(x * S - {"l": l, "m": (l + r) / 2, "r": r}[at])
        y = round(y * S - (t + b) / 2)
        assert 36 * S <= x + l < x + r <= RIGHT * S and 0 < y + t < y + b < self.h * S, (
            s, (x + l) / S, (x + r) / S, (y + b) / S
        )
        self.draw.text((x, y), s, color, font=font, stroke_width=sw)

    def box(self, fill, x, y, x1, y1):
        self.draw.rectangle(points((x, y, x1, y1)), fill=fill)

    def frame(self, color, w, x, y, x1, y1):
        self.line(color, w, x, y, x1, y)
        self.line(color, w, x, y1, x1, y1)
        self.line(color, w, x, y, x, y1)
        self.line(color, w, x1, y, x1, y1)

    def line(self, fill, width, *xy):
        self.draw.line(points(xy), fill, width=round(S * width), joint="curve")

    def finish(self, path, note):
        self.line(INK, 2, 54, self.h - 100, 1026, self.h - 100)
        self.line(TAN, 1, 54, self.h - 94, 1026, self.h - 94)
        self.text(540, self.h - 50, note, 26, MUTED, "body")
        result = self.image.resize((1080, self.h), Image.Resampling.LANCZOS)
        result.save(path, optimize=True)
        with Image.open(path) as saved:
            assert saved.size == result.size and saved.tobytes() == result.tobytes()
        print(path.name, result.size, path.stat().st_size)


def cases():
    p = Poster(1400, "案件", "AIPPI 2026 四件涉短剧与 AI 案",
               "12月22日年度典型案件发布 · 裁判/通报落在 2025-11 至 2026-11", title_size=56)
    p.text(540, 332, "共入选 12 件，以下 4 件与微短剧制作、AI 二创和分发渠道直接相关", 24, MUTED, "body")

    items = [
        (
            "案件 10 · 广州互联网法院一审 / 广州知产法院二审维持（已履行）",
            "付费短剧《不再说从前》改网文《阮阮》，判赔 30 万元",
            "换主角名+加原创支线仍构成实质性相似；主导、承制、发行三方共同侵权",
            "原告诉请 200 万、称播放量过亿；被告拒交收益数据；不构成复制权侵权",
        ),
        (
            "案件 8 · 广州互联网法院一审（2026-05-08，附判决报道）",
            "AI 二创《甄嬛传》推游戏，委托方与 MCN 判赔 36 万元",
            "抖音 6 达人 104 个视频；接手 5 名达人未审查的新 MCN 连带赔 10.3 万",
            "35 万经济损失 + 1 万开支；二创片单仅限非商用；话题并列另构成混淆",
        ),
        (
            "案件 3 · 上海金山法院一审 / 上海知产法院二审维持（2026-04-29）",
            "截动漫角色图炼 LoRA 并生图售卖，二审划清复制权边界",
            "截原图做图包侵复制权；训练不当然构成复制，生成相似才侵复制权",
            "模型与 AI 生成图不构成作品，不侵改编权；平台免责；摘要未公布判赔额",
        ),
        (
            "案件 2 · 国家广电总局 2026-11-28 通报（行政监管，非民事判决）",
            "视听盗版专项治理延至网盘、浏览器、搜索入口，6 平台处置",
            "覆盖网络剧、微短剧、网综；重点整治侵权盗版、暴恐、低俗与 AI 魔改",
            "点名百度网盘、迅雷云盘、微博、360、夸克搜索、悟空浏览器处置账号和链接",
        ),
    ]
    for i, (meta, headline, line2, note) in enumerate(items):
        top = 368 + i * 228
        bot = top + 210
        p.box(PALE, 54, top, 1026, bot)
        p.frame(TAN, 1.2, 54, top, 1026, bot)
        p.box(RED if i < 3 else TEAL, 54, top, 66, bot)
        p.text(94, top + 34, meta, 22, MUTED, "body", at="l")
        p.text(94, top + 84, headline, 28, INK, at="l")
        p.text(94, top + 132, line2, 23, TEAL, "body", at="l")
        p.text(94, top + 174, note, 22, MUTED, "body", at="l")

    p.finish(FIG1, "据知产财经网 12 月 22 日两篇报道整理（未核对判决书原件）· 2026-12-24")


def boundaries():
    p = Poster(1400, "划界", "三组裁判分界线：哪步踩线，哪步没一刀切",
               "按案件 10 / 8 / 3 裁判要点拆解 · 附团队开工前核对项", title_size=46)
    p.text(540, 332, "涉案公司按原文匿名口径处理；不把行政通报或一审外推成终审规则", 24, MUTED, "body")

    groups = [
        (
            "小说改短剧",
            "案件 10 · 终审",
            "判赔 30 万元",
            [
                ("踩线", RED, ("换主角名+加原创支线，但主线、人物设定、", "关键情节序列、标志性场景与核心台词重合")),
                ("边界", TEAL, ("侵改编、摄制、信网权，不构成复制权侵权；", "署名权属人身权不可转让，未判赔礼道歉")),
                ("动作", MUTED, ("承制与发行签合同前均验完整授权链和电子存证，", "主导、拍摄、分发三方分工不能免责")),
            ],
        ),
        (
            "AI 二创投流",
            "案件 8 · 一审",
            "判赔 36 万元",
            [
                ("踩线", RED, ("拿平台非商二创片单给游戏做商业推广；", "单条虽短但原剧占主要篇幅；话题并列构成混淆")),
                ("边界", TEAL, ("法院驳回「禁用 AI 编辑」主张：AI 只是工具，", "踩线的是未授权商用而非 AI 编辑本身")),
                ("动作", MUTED, ("商用投流单独拿版权授权；接手转签达人先清", "历史商单旧视频，避开 10.3 万元连带责任")),
            ],
        ),
        (
            "LoRA 炼丹",
            "案件 3 · 终审",
            "摘要未写金额",
            [
                ("踩线", RED, ("未经许可截动漫角色图二十余张建训练图包；", "生成实质性相似图片传播，并售卖模型与图包")),
                ("边界", TEAL, ("输入训练本身不当然构成复制，生成相似才算；", "涉案模型与 AI 图不构成作品，不侵改编权")),
                ("动作", MUTED, ("做 AI 角色一致性先清训练素材版权；", "生成物商用上线前做实质性相似复核")),
            ],
        ),
    ]
    for i, (name, tag, amt, rows) in enumerate(groups):
        top = 370 + i * 288
        bot = top + 266
        p.box(PALE, 54, top, 1026, bot)
        p.frame(TAN, 1.2, 54, top, 1026, bot)
        p.box(RED, 54, top, 66, bot)
        # 左侧竖栏
        p.line(TAN, 1.2, 268, top + 22, 268, bot - 22)
        p.text(166, top + 74, name, 32, INK, "title")
        p.text(166, top + 132, tag, 22, MUTED, "body")
        p.box(INK, 96, top + 166, 236, top + 214)
        p.text(166, top + 190, amt, 21, PAPER)

        for k, (badge, col, (l1, l2)) in enumerate(rows):
            yy = top + 56 + k * 76
            p.box(col, 290, yy - 18, 352, yy + 18)
            p.text(321, yy, badge, 21, PAPER)
            tc = INK if k < 2 else MUTED
            p.text(368, yy - 14, l1, 22, tc, "body", at="l")
            p.text(368, yy + 18, l2, 22, tc, "body", at="l")

    p.text(540, 1258, "注：案件 8 为一审判决，案件 3、10 已二审生效，案件 2 为广电总局行政监管通报。", 23, MUTED, "body")
    p.finish(FIG2, "据知产财经网 12 月 22 日两篇报道整理 · 2026-12-24")


if __name__ == "__main__":
    cases()
    boundaries()
