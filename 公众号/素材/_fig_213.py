"""213 | 安徽微短剧储备名单。画 41→16 名单结构与三部剧本急诊单。"""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FIG1 = BASE / "213_图1_名单结构_1080.png"
FIG2 = BASE / "213_图2_剧本急诊单_1080.png"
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
        self.text(64, 52, "一人短剧厂牌    /    安徽微短剧", 36, PAPER, at="l")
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

    def width(self, s, size, style="bold"):
        return int(self.draw.textlength(s, font=face(style, size)) / S)

    def chip(self, x, y, label, size=29, fill=MINT, color=TEAL, pad=30):
        w = int(self.draw.textlength(label, font=face("bold", size)) / S) + pad
        self.box(fill, x, y, x+w, y+size+22)
        self.text(x+w/2, y+(size+22)/2, label, size, color)
        return x + w

    def finish(self, path, note):
        for x in range(64, 1016, 28):
            self.line(TAN, 3, x, self.h-104, x+15, self.h-104)
        self.text(540, self.h-52, note, 30, MUTED, "body")
        result = self.image.resize((1080, self.h), Image.Resampling.LANCZOS)
        result.save(path, optimize=True)
        with Image.open(path) as saved:
            assert saved.size == result.size and saved.tobytes() == result.tobytes()
        print(path.name, result.size, path.stat().st_size)


def roster():
    p = Poster(1500, "名单", "41 个项目报送，16 个入选储备",
               "皖美视听精品微短剧扶持计划 · 首批储备名单")
    # 漏斗：41 报送 → 16 入选
    p.box(PALE, 54, 350, 1026, 514)
    p.box(RED, 54, 350, 64, 514)
    p.text(96, 432, "41", 84, RED, at="l")
    p.text(240, 406, "个项目报送", 34, INK, at="l")
    p.text(240, 452, "16 个地市 · 36 家机构", 27, MUTED, "body", at="l")
    p.line(RED, 5, 474, 432, 542, 432)
    p.draw.polygon([points((540, 414)), points((540, 450)), points((564, 432))], fill=RED)
    p.text(594, 432, "16", 84, TEAL, at="l")
    tx = 594 + p.width("16", 84) + 10
    p.text(tx, 406, "个入选储备名单", 34, INK, at="l")
    p.text(tx, 452, "约四成（本号计算）", 27, MUTED, "body", at="l")

    # 入库项目题材 + 报道点名作品
    p.box(PALE, 54, 536, 1026, 764)
    p.text(86, 570, "入库项目题材（16 部）", 30, INK, at="l")
    p.text(996, 570, "完整 16 部名单未公布", 26, MUTED, "body", at="r")
    x = 86
    for label in ("乡村振兴", "硬核科幻", "历史革命", "非遗传承", "科创题材"):
        x = p.chip(x, 596, label) + 14
    p.text(86, 688, "点名作品：《风起庐州》《向长江》《我爱我村》", 29, INK, "body", at="l")
    p.text(86, 730, "《合岛计划2088—种子方舟》《月上逐日》", 29, INK, "body", at="l")

    # 创享会六大板块
    p.box(PALE, 54, 782, 1026, 1008)
    p.text(86, 816, "同场创享会 · 六大板块", 30, INK, at="l")
    cells = [
        ("成果回顾", "2026 年安徽成绩"),
        ("名单发布", "41 报送 → 16 入选"),
        ("路演招商", "6 个项目登台"),
        ("剧本急诊", "3 部剧本 · 3 位专家"),
        ("网文IP速配", "4 位作家 · 4 部作品"),
        ("圆桌对话", "4 位嘉宾发言"),
    ]
    w, h = 302, 70
    for i, (head, sub) in enumerate(cells):
        cx = 86 + (i % 3) * (w + 16)
        cy = 838 + (i // 3) * (h + 12)
        p.box(MINT, cx, cy, cx+w, cy+h)
        p.text(cx+w/2, cy+24, head, 28, INK)
        p.text(cx+w/2, cy+51, sub, 21, MUTED, "body")

    # 已公布 / 未公布
    p.box(PALE, 54, 1030, 520, 1286)
    p.box(TEAL, 54, 1030, 520, 1036)
    p.text(86, 1068, "已公布", 32, TEAL, at="l")
    for k, ln in enumerate(["16 个入选项目题材方向", "报道点名的 5 部作品",
                            "6 个路演项目与《李白》账本", "3 部急诊剧本与专家意见",
                            "4 位作家与 4 部网文 IP"]):
        p.text(86, 1114 + k*35, "· " + ln, 27, INK, "body", at="l")
    p.box(PALE, 560, 1030, 1026, 1286)
    p.box(RED, 560, 1030, 1026, 1036)
    p.text(592, 1068, "未公布", 32, RED, at="l")
    for k, ln in enumerate(["扶持金额", "申报条件", "遴选口径", "16 部完整名单"]):
        p.text(592, 1114 + k*35, "· " + ln, 27, INK, "body", at="l")
    p.text(592, 1252, "三篇报道均未公布", 25, MUTED, "body", at="l")

    p.box("#F6E7D2", 54, 1308, 1026, 1374)
    p.text(540, 1341, "入选储备不等于获资助，也不等于成片已经上线", 32, RED)
    p.finish(FIG1, "据人民网安徽频道、合肥发布、中安在线报道整理 · 2026-12-19")


def clinic():
    p = Poster(1340, "急诊", "三部剧本的急诊单", "裴指海 · 齐子淇 · 林袁凤 现场开方")
    cards = [
        (350, 230, "剧本 01", "《宝岛开疆》", ["真人 + AI", "刘铭传建设台湾"], [
            "“像推土机一样，由战到治、由武到文",
            "一路推过来，大框架立得住”",
            "最动人：结尾从甲午悲歌拉到福建舰下水",
        ]),
        (594, 230, "剧本 02", "《木上春秋》", ["徽派木雕 · 旌德"], [
            "“人物真相”：看一个人，要看他",
            "压力之下做出什么选择",
            "过于完美难共情；政府介入不能“神兵天降”",
        ]),
        (838, 176, "剧本 03", "《向长江》", ["渡江战役 · 少年叙事"], [
            "“渡江战役少年叙事”选题价值获肯定",
            "专家现场从人物、矛盾等角度提出建议",
        ]),
    ]
    for y, h, tag, name, tags, facts in cards:
        p.box(PALE, 54, y, 1026, y+h)
        p.box(RED, 54, y, 64, y+h)
        p.text(96, y+46, tag, 28, MUTED, "body", at="l")
        p.text(96, y+100, name, 40, INK, at="l")
        for k, t in enumerate(tags):
            p.text(96, y+150 + k*36, t, 27, TEAL, "body", at="l")
        step = 44 if len(facts) <= 3 else 42
        top = y + (h - (len(facts)-1)*step)/2
        for k, ln in enumerate(facts):
            p.text(380, top + k*step, ln, 30, INK, "body", at="l")
    p.box(PALE, 54, 1028, 1026, 1212)
    p.text(86, 1064, "合肥发布记录的共性意见", 30, INK, at="l")
    x = 86
    for label in ("避免人物“圣人化”", "强化内在冲突", "增强高频反转特质"):
        x = p.chip(x, 1088, label) + 14
    p.text(86, 1172, "剧本急诊为创享会板块之一；更细的专家意见见中安在线现场记录", 25, MUTED, "body", at="l")
    p.finish(FIG2, "据合肥发布、中安在线整理 · 专家意见为现场记录 · 2026-12-19")


if __name__ == "__main__":
    roster()
    clinic()
