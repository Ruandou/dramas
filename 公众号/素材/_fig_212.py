"""212 | 微短剧侵权赔偿。画三起侵权判例与赔偿额三部分方案。"""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FIG1 = BASE / "212_图1_三起判例_1080.png"
FIG2 = BASE / "212_图2_赔偿怎么算_1080.png"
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
    return ImageFont.truetype(str(FONTS / path), size*S, index=idx)


def points(xy):
    return tuple(round(x*S) for x in xy)


class Poster:
    def __init__(self, height, section, title, label):
        self.h = height
        self.image = Image.new("RGB", (1080*S, height*S), PAPER)
        self.draw = ImageDraw.Draw(self.image)
        self.box(INK, 0, 0, 1080, 103)
        self.text(64, 52, "一人短剧厂牌    /    侵权赔偿", 36, PAPER, at="l")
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
        assert 39*S <= x+l < x+r <= RIGHT*S and 0 < y+t < y+b < self.h*S, (s, (x+r)/S)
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


def case_rows():
    p = Poster(1500, "判例", "三起微短剧侵权判例", "判赔：1.5万 · 2万 · 10万")
    cards = [
        (270, "1.5万元", "南京秦淮 · 融梗案", "4 月 · 南京市秦淮区人民法院", [
            "嘉兴公司取得小说改编权、摄制权拍成微短剧",
            "海南公司以同一小说为参考样片拍摄",
            "情节、画面高度雷同，认定侵害信息网络传播权",
        ]),
        (270, "2万元", "武汉江岸 · AI 短剧案", "10 月 · 武汉市江岸区人民法院", [
            "湖北公司用 AI 制作 47 集短剧，上线仅一天",
            "即被另一家公司改名搬运、插播广告",
            "法院：借助 AI 生成内容不等于没有版权",
        ]),
        (352, "10万元", "抖音《情殇逆旅》案", "2025-02-20 上线 · 次日被完整搬运", [
            "播放量 8436.9 万次，直到 4 月 30 日下架",
            "平台以现金激励、流量支持诱导用户上传",
            "并从侵权内容中插播广告获利",
            "抖音 4 月 8 日发律师函要求 24 小时内删除",
            "对方延迟 21 天处理",
            "法院：该处理时间对微短剧而言难言合理",
        ]),
    ]
    y = 350
    for h, amount, name, sub, facts in cards:
        p.box(PALE, 54, y, 1026, y+h)
        p.box(RED, 54, y, 64, y+h)
        p.text(96, y+58, "判赔", 30, MUTED, "body", at="l")
        p.text(96, y+116, amount, 58, RED, at="l")
        p.text(350, y+52, name, 38, INK, at="l")
        p.text(350, y+96, sub, 27, MUTED, "body", at="l")
        step = 38 if len(facts) <= 3 else 36
        for k, ln in enumerate(facts):
            p.text(350, y+142 + k*step, ln, 29 if len(facts) <= 3 else 28, INK, "body", at="l")
        y += h + 14
    p.box("#F6E7D2", 54, 1284, 1026, 1354)
    p.text(540, 1319, "报道称：判赔额多在 10 万元以下；报道未列案号与判决书原文", 32, RED)
    p.finish(FIG1, "据红星新闻 12-17 报道（首席记者吴阳）整理 · 2026-12-18")


def formula():
    p = Poster(1360, "方案", "赔偿额怎么算", "课题组：制作成本只作次要参考")
    p.box(INK, 54, 348, 1026, 424)
    p.text(540, 386, "赔偿额 = 合理开支成本 + 作品市场价值 + 惩罚性赔偿", 33, PALE)
    cards = [
        ("1", TEAL, "合理开支成本", "制作成本 + 投流成本 + 维权成本",
         "报告：宣发等环节投入，部分项目可达总成本七八成"),
        ("2", TEAL, "作品市场价值", "可参考侵权播放量计算",
         "对照正版分账明细、付费转化、前后流量对比"),
        ("3", RED, "惩罚性赔偿", "结合侵权人主观过错、情节",
         "上线一周内的微短剧被侵权，应重点考量适用"),
    ]
    y = 444
    for num, color, head, detail, note in cards:
        p.box(PALE, 54, y, 1026, y+176)
        p.box(color, 86, y+28, 128, y+64)
        p.text(107, y+46, num, 30, PALE)
        p.text(148, y+46, head, 36, INK, at="l")
        p.text(86, y+92, detail, 31, INK, at="l")
        p.text(86, y+138, note, 27, MUTED, "body", at="l")
        y += 176 + 14
    p.box(PALE, 54, 1014, 1026, 1160)
    p.text(86, 1048, "惩罚性赔偿的三个前提", 31, INK, at="l")
    chips = ["基数可计算", "故意", "情节严重"]
    x = 86
    for label in chips:
        w = int(p.draw.textlength(label, font=face("bold", 29)) / S) + 30
        p.box(MINT, x, 1070, x+w, 1122)
        p.text(x+w/2, 1096, label, 29, TEAL)
        x += w + 14
    p.text(540, 1140, "由原告主动主张 · 法院不能主动适用 · 法定赔偿不能作基数", 27, MUTED, "body")
    p.box("#F6E7D2", 54, 1174, 1026, 1234)
    p.text(540, 1204, "课题组建议：从“按成本定价”转向“按价值定价”；不是生效规则", 30, RED)
    p.finish(FIG2, "据红星新闻 12-17 报道 · 课题组研究要点整理 · 2026-12-18")


if __name__ == "__main__":
    case_rows()
    formula()
