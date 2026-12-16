"""205 手绘图解。依据可灵AI 2026-12-14 晚发布信息与 IT之家、界面新闻、上海证券报、时代财经报道。"""
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FIG1 = BASE / "205_图1_开放与升级_1080.png"
FIG2 = BASE / "205_图2_价格对照_1080.png"
PAPER, INK, RED, DARK = "#F8F2E3", "#113F41", "#B53421", "#082F34"
GOLD, GREY, PINK, LINE = "#BD934E", "#476361", "#F1DDCB", "#DCCFB4"
TEAL, SAGE, SAND, CREAM = "#2F6260", "#7E9F88", "#E3D7BD", "#FFF9EC"
G = 3


def scale(coords):
    return tuple(round(z * G) for z in coords)


@lru_cache(None)
def face(kind, size):
    font, index = {"song": ("Supplemental/Songti.ttc", 0),
                   "hei": ("Hiragino Sans GB.ttc", 2),
                   "regular": ("Hiragino Sans GB.ttc", 0),
                   "number": ("Supplemental/Baskerville.ttc", 1)}[kind]
    return ImageFont.truetype("/System/Library/Fonts/" + font, G * size, index=index)


class Sheet:
    def __init__(self, height, tag, title, head, head_size=35):
        self.h = height
        self.im = Image.new("RGB", scale([1080, height]), PAPER)
        self.d = ImageDraw.Draw(self.im)
        self.box(INK, 0, 0, 1080, 16)
        self.line(GOLD, 3, 0, 25, 1080, 25)
        self.text(62, 94, head, head_size, INK, "hei", "l")
        self.text(1011, 94, tag, 35, RED, "hei", "r")
        self.line(INK, 3, 64, 148, 1016, 148)
        self.line(INK, 1, 64, 155, 1016, 155)
        self.text(540, 253, title, 81, INK)

    def text(self, x, y, msg, size, color, kind="song", anchor="m"):
        f = face(kind, size)
        l, t, r, b = f.getbbox(msg)
        x0 = round(G*x - {"l": l, "r": r, "m": (l+r)/2}[anchor])
        y0 = round(G*y - (t+b)/2)
        assert 40*G <= x0+l < x0+r <= 1040*G and 0 < y0+t < y0+b < self.im.height, (msg, x0+l, x0+r)
        self.d.text((x0, y0), msg, color, font=f)

    def box(self, col, *xy):
        self.d.rectangle(scale(xy), col)

    def poly(self, col, *xy):
        self.d.polygon(scale(xy), col)

    def line(self, col, w, *xy):
        self.d.line(scale(xy), col, width=round(w*G), joint="curve")

    def round(self, col, radius, *xy, outline=None, width=1):
        self.d.rounded_rectangle(scale(xy), round(G*radius), col,
                                 outline=outline, width=round(G*width))

    def finish(self, path, note1, note2, note_size=33):
        y = self.h-151
        self.line(GOLD, 2, 62, y, 1018, y)
        self.poly(RED, 540, y-10, 550, y, 540, y+10, 530, y)
        for i, msg in enumerate((note1, note2)):
            self.text(64, y+51+48*i, msg, note_size, GREY, "regular", "l")
        out = self.im.resize((1080, self.h), Image.Resampling.LANCZOS)
        out.save(path, optimize=True)
        with Image.open(path) as check:
            assert check.size == out.size and check.tobytes() == out.tobytes()
        print(path.name, out.size, path.stat().st_size)


def first():
    s = Sheet(1660, "开放  /  预览版", "开到哪一步，变了哪四处", "快手可灵 Kling 4.5 Preview", head_size=33)
    s.text(64, 326, "2026-12-14 晚发布 · 预览版，正式版仍在迭代优化中", 30, GREY, "regular", "l")
    s.text(64, 382, "谁能用", 28, INK, "hei", "l")
    s.text(1004, 384, "可灵AI发布信息 · 多家媒体报道", 23, GREY, "regular", "r")
    cards = (("会员", "抢先体验 · 非会员暂未开放"),
             ("部分企业客户与开发者", "定向开放 API 接入"),
             ("开发调用", "支持 MCP 和 CLI"))
    for i, (name, desc) in enumerate(cards):
        x0 = 62 + i * 328
        s.round("#FBF5E7", 12, x0, 410, x0 + 300, 546, outline=LINE, width=1.6)
        s.d.ellipse(scale((x0 + 30 - 7, 410 - 7, x0 + 30 + 7, 410 + 7)), RED)
        s.text(x0 + 150, 462, name, 30 if len(name) < 8 else 24, INK, "hei")
        s.text(x0 + 150, 510, desc, 20, GREY, "regular")
    s.line(GOLD, 2, 62, 580, 1018, 580)
    s.text(64, 616, "官方列的四处升级", 28, INK, "hei", "l")
    s.text(1004, 618, "可灵AI微信公众号 · 上证报转引", 23, GREY, "regular", "r")
    rows = (
        ("45 秒直出，16,000 token 提示词", INK,
         ("镜头顺序、画面特征、人物动作、叙事节奏一并安排",
          "有脚本或分镜的企业用户，可用 API「精准模式」")),
        ("大场面稳得住，细微情绪演得出", TEAL,
         ("跟拍、环绕、穿行等复杂运镜保持稳定",
          "对手戏里的倾听、停顿与回应自然衔接")),
        ("对白、音乐和音效升级", INK,
         ("多语种对白口型贴合；语种扩至法语、泰语等数十种",
          "新增国内外多种方言口音；配乐、环境声与动作音效分层")),
        ("新增「样片模式」", RED,
         ("先用 480p 样片低成本试不同拍法、验证创意",
          "确认方向后，再生成 1080p 正片")),
    )
    y0, step, bh = 650, 166, 150
    for i, (name, col, descs) in enumerate(rows):
        y = y0 + step * i
        last = i == len(rows) - 1
        s.round(PINK if last else "#FBF5E7", 12, 62, y, 1018, y + bh,
                outline=RED if last else LINE, width=2.2 if last else 1.6)
        s.d.ellipse(scale((116 - 34, y + 75 - 34, 116 + 34, y + 75 + 34)), col)
        s.text(116, y + 75, f"{i+1:02d}", 40, PAPER, "number")
        s.text(172, y + 47, name, 31, INK if not last else RED, "hei", "l")
        for j, msg in enumerate(descs):
            s.text(172, y + 96 + j * 36, msg, 25, DARK if j == 0 else GREY, "regular", "l")
    yb = 1322
    s.round(CREAM, 12, 62, yb, 1018, yb + 138, outline=INK, width=1.8)
    s.text(94, yb + 42, "报道没写", 28, INK, "hei", "l")
    s.text(94, yb + 92, "会员档位与入口 · API 接入条件 · 正式版时间 · 样片计费与时长上限", 25, DARK, "regular", "l")
    s.finish(FIG1, "据可灵AI 12-14 晚发布信息及 IT之家、界面新闻、上海证券报报道整理。",
             "四处升级为可灵官方口径；本号未实测。", note_size=27)


def second():
    s = Sheet(1500, "价格  /  口径", "每秒多少钱：三组对照",
              "Kling 4.5 Preview 国内会员价与两组对照", head_size=31)
    s.text(64, 330, "横向标尺：每秒价格（元/秒）", 26, GREY, "regular", "l")
    ax0, unit = 280, 155
    axis_y = 980
    for r0, r1 in ((436, 562), (626, 776), (846, 962)):
        for v in range(5):
            x = ax0 + unit * v
            yy = r0
            while yy < r1:
                s.line(LINE, 1, x, yy, x, min(yy + 10, r1))
                yy += 20
    for v in range(5):
        s.text(ax0 + unit * v, axis_y + 30, str(v), 28, GREY, "number")
    s.text(1014, axis_y + 30, "元/秒", 24, GREY, "hei", "r")
    s.line(INK, 2.4, ax0, axis_y, ax0 + unit * 4, axis_y)

    def bar(y, value, col, tag):
        end = ax0 + unit * value
        s.box(col, ax0 + 1, y - 11, max(end, ax0 + 6), y + 11)
        s.text(1014, y, f"{value:.2f}".rstrip("0").rstrip("."), 31, col, "number", "r")
        if tag:
            s.text(ax0 - 16, y, tag, 25, INK, "hei", "r")

    # 组一：可灵 4.5 Preview 国内会员价
    s.text(64, 406, "可灵 4.5 Preview · 国内会员优惠价", 29, RED, "hei", "l")
    s.text(1014, 406, "上海证券报 · 时代财经", 22, GREY, "regular", "r")
    bar(462, 0.11, RED, "480p")
    bar(516, 0.57, RED, "1080p")
    s.line(GOLD, 2, 62, 562, 1018, 562)

    # 组二：HappyWan（时代财经所列）
    s.text(64, 606, "HappyWan · 三档", 29, TEAL, "hei", "l")
    s.text(1014, 606, "时代财经所列对照，未注明档位", 22, GREY, "regular", "r")
    s.text(ax0 - 16, 668, "三档", 25, INK, "hei", "r")
    bar(650, 0.3, TEAL, None)
    bar(692, 0.6, TEAL, None)
    bar(734, 1.2, TEAL, None)
    s.line(GOLD, 2, 62, 782, 1018, 782)

    # 组三：Seedance 2.5 标准版（时代财经所列）
    s.text(64, 826, "Seedance 2.5 标准版 · 三档", 29, INK, "hei", "l")
    s.text(1014, 826, "时代财经所列对照，未注明档位", 22, GREY, "regular", "r")
    s.text(ax0 - 16, 888, "三档", 25, INK, "hei", "r")
    bar(870, 0.67, INK, None)
    bar(912, 1.51, INK, None)
    bar(954, 3.74, INK, None)

    # 45 秒账单
    yb = 1040
    s.round(PINK, 14, 62, yb, 1018, yb + 196, outline=RED, width=2.4)
    s.text(94, yb + 40, "按最低价直算一条 45 秒", 28, DARK, "hei", "l")
    s.text(1014, yb + 42, "时代财经给出同样两个数", 22, GREY, "regular", "r")
    s.line(LINE, 1.5, 540, yb + 78, 540, yb + 176)
    for cx, tag, value, formula, col in ((300, "480p 样片", "4.95", "0.11 × 45 = 4.95 元", RED),
                                         (780, "1080p 正片", "25.65", "0.57 × 45 = 25.65 元", INK)):
        s.text(cx, yb + 86, tag, 24, GREY, "hei")
        fnum, fyuan = face("number", 52), face("song", 34)
        l, t, r, b = fnum.getbbox(value)
        l2, t2, r2, b2 = fyuan.getbbox("元")
        total = (r - l) + 12 * G + (r2 - l2)
        x0 = round(cx * G - total / 2)
        assert 60 * G < x0 and x0 + total < 1020 * G, value
        s.d.text((x0 - l, round((yb + 130) * G - (t + b) / 2)), value, col, font=fnum)
        s.d.text((x0 + (r - l) + 12 * G - l2, round((yb + 130) * G - (t2 + b2) / 2) + 4 * G),
                 "元", col, font=fyuan)
        s.text(cx, yb + 172, formula, 21, GREY, "regular")
    s.finish(FIG2, "可灵为国内会员优惠价；另两组为时代财经所列对照口径，未注明档位。",
             "档位对应关系报道未写明，不能直接同条件比较；45 秒金额按最低价直算。", note_size=27)


if __name__ == "__main__":
    first()
    second()
