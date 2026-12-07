from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


WIDTH, HEIGHT = 1080, 1350
PAPER = "#F3EFE6"
INK = "#1E2A30"
DEEP = "#18262D"
ACCENT = "#A84730"
TEAL = "#2F6F6A"
MUTED = "#59676A"
RULE = "#D5CABC"
LABEL = "#D8C5AF"
SOFT = "#E7A78F"
HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
OUTPUT = Path(__file__).with_name("179_图1_扶持申报判断_1080.png")
COVER = Path(__file__).with_name("封面_179_谁能申请_900x383.png")


def font(size, *, title=False, bold=False):
    if title and SONGTI.is_file():
        return ImageFont.truetype(str(SONGTI), size, index=0)
    return ImageFont.truetype(str(HIRAGINO), size, index=2 if bold else 0)


def text(draw, xy, value, size, color, *, bounds, title=False, bold=False, anchor="lt"):
    face = font(size, title=title, bold=bold)
    box = draw.textbbox(xy, value, font=face, anchor=anchor)
    left, top, right, bottom = bounds
    assert left <= box[0] <= box[2] <= right, (value, box, bounds)
    assert top <= box[1] <= box[3] <= bottom, (value, box, bounds)
    draw.text(xy, value, font=face, fill=color, anchor=anchor)


def arrow(draw, start, end, color, width=3):
    x1, y = start
    x2, y2 = end
    assert y == y2 and x2 > x1
    draw.line((x1, y, x2 - 6, y), fill=color, width=width)
    draw.polygon(((x2, y), (x2 - 10, y - 6), (x2 - 10, y + 6)), fill=color)


def main():
    image = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(image)
    full = (0, 0, WIDTH, HEIGHT)

    draw.rectangle((0, 0, WIDTH, 224), fill=DEEP)
    draw.rectangle((0, 0, WIDTH, 7), fill=ACCENT)
    text(draw, (64, 30), "一人短剧厂牌 · 条款拆解", 24, LABEL, bounds=full)
    text(draw, (1016, 32), "2026.12.07", 24, LABEL, bounds=full, anchor="rt")
    text(draw, (64, 86), "这笔扶持，对应哪一步？", 57, PAPER, bounds=full, title=True)
    text(draw, (64, 168), "先核主体与作品阶段，再看付款条件", 28, LABEL, bounds=full)

    lanes = (
        (254, ACCENT, "个人剧本合作", "红果个人编剧 · 记者采访中的收款案例",
         ("评估 / 签约", "完稿交付", "合同结算"), "收到稿酬，不代表整部剧一定拍成"),
        (500, TEAL, "单位项目申报", "上海精品、深圳优秀剧本 · 官方条款",
         ("主体 / 版权", "上线播出", "评审奖补"), "这两项不是拿未拍剧本申请开拍资金"),
        (746, INK, "发行收益激励", "微信联合发行 · 媒体刊载的活动规则",
         ("合作 / 推广", "广告收入", "条件分成"), "最高档有额外门槛，不是参与就拿满"),
    )
    for y, color, heading, source, steps, note in lanes:
        draw.line((64, y + 230, 1016, y + 230), fill=RULE, width=2)
        draw.ellipse((64, y + 40, 210, y + 186), fill=color)
        text(draw, (244, y + 12), heading, 38, color, bounds=(244, y, 1016, y + 64), bold=True)
        text(draw, (244, y + 68), source, 23, MUTED, bounds=(244, y + 62, 1016, y + 104))
        for index, step in enumerate(steps):
            x = 244 + index * 270
            text(draw, (x, y + 121), step, 29, INK,
                 bounds=(x, y + 116, x + 208, y + 160), bold=True)
            if index < 2:
                arrow(draw, (x + 188, y + 138), (x + 245, y + 138), color)
        text(draw, (244, y + 178), note, 23, MUTED, bounds=(244, y + 172, 1016, y + 218))

    draw.rectangle((107, 326, 162, 402), outline=PAPER, width=3)
    draw.line((118, 342, 151, 342), fill=PAPER, width=3)
    draw.line((118, 355, 148, 355), fill=PAPER, width=3)
    draw.line((118, 368, 144, 368), fill=PAPER, width=3)
    draw.line((153, 393, 175, 359), fill=SOFT, width=6)
    draw.polygon(((153, 393), (148, 402), (158, 398)), fill=PAPER)

    draw.rectangle((93, 580, 181, 636), outline=PAPER, width=3)
    draw.polygon(((94, 564), (180, 552), (183, 568), (96, 580)), outline=PAPER, width=3)
    for x in (108, 130, 152):
        draw.line((x, 563, x + 8, 573), fill=PAPER, width=3)
    draw.polygon(((126, 591), (126, 623), (153, 607)), fill=PAPER)

    draw.line((96, 893, 96, 824), fill=PAPER, width=3)
    draw.line((96, 893, 181, 893), fill=PAPER, width=3)
    draw.rectangle((108, 865, 120, 886), fill=LABEL)
    draw.rectangle((135, 848, 147, 886), fill=PAPER)
    draw.rectangle((162, 827, 174, 886), fill=SOFT)

    draw.rounded_rectangle((64, 1014, 1016, 1204), radius=16, fill=DEEP)
    draw.rectangle((64, 1014, 74, 1204), fill=ACCENT)
    text(draw, (100, 1038), "开拍之前，先查前置要求", 34, PAPER, bounds=(100, 1032, 980, 1085), bold=True)
    text(draw, (100, 1095), "横琴剧本、取景、住宿等相关项目", 26, LABEL, bounds=(100, 1088, 980, 1132))
    text(draw, (100, 1142), "开机或举办前至少 3 个工作日，提交事前备案材料", 26, SOFT,
         bounds=(100, 1136, 980, 1184))
    text(draw, (64, 1232), "案例对照，不是全部政策共用的流程；不是当前开放入口清单。", 22, MUTED, bounds=full)
    text(draw, (64, 1272), "依据：上海、深圳、横琴官方文件；蓝鲸新闻、流媒体网报道。", 21, MUTED, bounds=full)
    text(draw, (64, 1308), "主体资质、具体条件和结算以当期通知及合同为准，详见正文。", 20, MUTED, bounds=full)

    cover = Image.new("RGB", (900, 383), DEEP)
    cd = ImageDraw.Draw(cover)
    cd.rectangle((0, 0, 900, 6), fill=ACCENT)
    cd.rounded_rectangle((60, 103, 186, 275), radius=8, outline=MUTED, width=2)
    cd.line((84, 139, 159, 139), fill=LABEL, width=3)
    for y, end in ((162, 151), (184, 162), (206, 138)):
        cd.line((84, y, end, y), fill=MUTED, width=3)
    cd.ellipse((149, 236, 202, 289), fill=ACCENT)
    cd.line((163, 263, 172, 272, 188, 251), fill=PAPER, width=3)
    cd.line((680, 188, 707, 188, 707, 127, 745, 127), fill=TEAL, width=3)
    cd.line((707, 188, 707, 251, 745, 251), fill=ACCENT, width=3)
    for y, color in ((99, TEAL), (223, ACCENT)):
        cd.rounded_rectangle((749, y, 827, y + 56), radius=6, outline=color, width=3)
        cd.line((765, y + 18, 810, y + 18), fill=LABEL, width=2)
        cd.line((765, y + 34, 800, y + 34), fill=MUTED, width=2)

    safe = (259, 0, 641, 383)
    text(cd, (450, 34), "一人短剧厂牌 · 条款拆解", 19, LABEL, bounds=safe, anchor="mt")
    text(cd, (450, 88), "短剧扶持", 60, PAPER, bounds=safe, title=True, anchor="mt")
    text(cd, (450, 170), "先看谁能申请", 49, SOFT, bounds=safe, title=True, anchor="mt")
    cd.line((340, 248, 560, 248), fill=ACCENT, width=2)
    text(cd, (450, 272), "主体 · 作品阶段 · 付款条件", 23, PAPER, bounds=safe, anchor="mt")
    text(cd, (450, 340), "2026.12.07", 18, LABEL, bounds=safe, anchor="mt")

    image.save(OUTPUT, optimize=True)
    cover.save(COVER, optimize=True)
    assert Image.open(OUTPUT).size == (1080, 1350)
    assert Image.open(COVER).size == (900, 383)
    print(f"saved {OUTPUT.name} {image.size}; all text bounds passed")
    print(f"saved {COVER.name} {cover.size}; all cover text inside central 382px")


if __name__ == "__main__":
    main()
