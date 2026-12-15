"""202 手绘图解。依据文汇报 2016-03-28、2018-05-27 和上海文联 2026-01-27 的文字记录。"""
from functools import lru_cache
from math import cos, sin, radians
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FIG1 = BASE / "202_图1_长衫口诀_1080.png"
FIG2 = BASE / "202_图2_进门戏_1080.png"
PAPER, INK, RED, DARK = "#F8F2E3", "#113F41", "#B53421", "#082F34"
GOLD, GREY, SKY, PINK = "#BD934E", "#476361", "#D9E3D8", "#F1DDCB"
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
    def __init__(self, height, tag, title):
        self.h = height
        self.im = Image.new("RGB", scale([1080, height]), PAPER)
        self.d = ImageDraw.Draw(self.im)
        self.box(INK, 0, 0, 1080, 16)
        self.line(GOLD, 3, 0, 25, 1080, 25)
        self.text(62, 94, "《51号兵站》  /  老片往事", 35, INK, "hei", "l")
        self.text(1011, 94, tag, 35, RED, "hei", "r")
        self.line(INK, 3, 64, 148, 1016, 148)
        self.line(INK, 1, 64, 155, 1016, 155)
        self.text(540, 253, title, 81, INK)

    def text(self, x, y, msg, size, color, kind="song", anchor="m"):
        f = face(kind, size)
        l, t, r, b = f.getbbox(msg)
        x0 = round(G*x - {"l":l, "r":r, "m":(l+r)/2}[anchor])
        y0 = round(G*y - (t+b)/2)
        assert 40*G <= x0+l < x0+r <= 1040*G and 0 < y0+t < y0+b < self.im.height, msg
        self.d.text((x0, y0), msg, color, font=f)

    def box(self, col, *xy):
        self.d.rectangle(scale(xy), col)

    def poly(self, col, *xy):
        self.d.polygon(scale(xy), col)

    def line(self, col, w, *xy):
        self.d.line(scale(xy), col, width=round(w*G), joint="curve")

    def circle(self, col, x, y, r):
        self.d.ellipse(scale((x-r, y-r, x+r, y+r)), col)

    def finish(self, path, note1, note2):
        y = self.h-151
        self.line(GOLD, 2, 62, y, 1018, y)
        self.poly(RED, 540,y-10,550,y,540,y+10,530,y)
        for i, msg in enumerate((note1, note2)):
            self.text(64, y+51+48*i, msg, 33, GREY, "regular", "l")
        out = self.im.resize((1080, self.h), Image.Resampling.LANCZOS)
        out.save(path, optimize=True)
        with Image.open(path) as check:
            assert check.size == out.size and check.tobytes()==out.tobytes()
        print(path.name, out.size, path.stat().st_size)


def gown(s):
    # 平铺的长衫。造型与色彩仅作图解，未参照电影服装。
    s.d.ellipse(scale([60,350,550,840]), "#EDE1C7")
    for y in range(565,780,15):
        dx = (245**2 - (y-595)**2)**.5
        s.line(PAPER,2,305-dx,y,305+dx,y)
    # 衣身和袖子
    s.poly(INK,245,437,181,453,141,470,64,806,143,827,204,610,198,710,
           155,1100,448,1100,408,710,401,610,464,827,543,806,466,470,421,451,360,437)
    s.poly("#2F6260",245,437,181,453,141,470,64,806,82,810,161,487,294,460)
    s.poly(DARK,158,488,205,609,143,827,122,821,184,613)
    s.poly("#295955",457,475,509,780,479,796,410,591,414,499)
    s.poly(DARK,403,553,408,706,448,1100,401,1100,386,741)
    s.poly("#32605D",247,709,212,1098,176,1098,211,762,230,596)
    s.poly(DARK,287,806,274,1099,255,1099)
    s.poly("#2B5755",316,548,343,1100,374,1100,333,808)
    for i in range(11):
        s.line("#47736B",1.45,245+14*i,635,200+21*i,1085)
    for x,y,a,b in [(66,792,146,813),(461,813,540,792),(158,1086,446,1086)]:
        for dy in (0,5):
            s.line("#DABF82",1.6,x,y+dy,a,b+dy)
    # 立领、斜襟、盘扣
    s.poly(DARK,241,443,239,389,249,379,275,374,332,374,357,381,365,390,362,446)
    s.d.ellipse(scale([246,380,358,405]), "#678679")
    s.poly(INK,239,388,302,407,365,388,363,443,352,461,302,475,251,462,242,445)
    s.line("#DCC591",2.7,240,389,298,406,301,410,307,405,364,389)
    s.line("#7E9F88",2,241,442,257,458,300,470,347,458,363,443)
    for w,c in ((9,DARK),(2,"#C2B485")):
        s.line(c,w,303,409,303,462,299,490,284,517,237,575,230,697,185,1099)
    for x,y,a in [(303,433,0),(302,488,14),(265,541,40),(236,584,13),(232,660,6)]:
        def point(dx, dy):
            t = radians(a)
            return x+dx*cos(t)-dy*sin(t), y+dx*sin(t)+dy*cos(t)
        for side in [-1,1]:
            loop=[n for u,v in [(0,0),(9,0),(14,-4),(21,-4),(25,0),(21,4),(14,4),(9,0)]
                  for n in point(side*u,v)]
            s.line(DARK,6,*loop)
            s.line("#DCC591",2,*loop)
        s.circle(DARK,x,y,7)
        s.circle("#DCC591",x,y,4)
    s.line(DARK,3,158,1100,448,1100)
    s.line(GOLD,2,159,1129,446,1129)
    s.poly(RED,294,1129,303,1120,312,1129,303,1138)


def first():
    s = Sheet(1350, "梁波罗  /  试装", "一件长衫，十二个字")
    gown(s)
    lines = ["胸微欠", "手横甩", "行八字", "忌挺直"]
    assert sum(map(len,lines))==12
    for j, group in enumerate(lines):
        y = 456 + 187*j
        for i,ch in enumerate(group):
            x = 643 + 149*i
            s.line("#C9B798",1.8,x-67,y-69,x+67,y-69,x+67,y+69,x-67,y+69,x-67,y-69)
            for u in range(-60,61,12):
                s.line("#D9CBB1",1.1,x+u,y,x+u+6,y)
                s.line("#D9CBB1",1.1,x,y+u,x,y+u+6)
            s.text(x,y,ch,98,INK if j!=3 else RED)
    s.finish(FIG1, "据梁波罗回忆绘制，长衫款式和颜色为示意。",
             "口诀见《文汇报》2016 年 3 月 28 日许旸报道。")


def step(s, x, y, angle, side, col):
    """鞋印箭头表示动作的方向，不表示真实步数。"""
    def place(dx,dy):
        a=radians(angle)
        return x+side*dx*cos(a)-dy*sin(a), y+side*dx*sin(a)+dy*cos(a)
    for part in [((-10,3),(-13,-13),(-12,-23),(-7,-29),(0,-31),(8,-28),
                  (11,-20),(10,-11),(6,-2),(7,5)),
                 ((-10,10),(8,11),(9,23),(4,28),(-5,28),(-10,24))]:
        s.poly(col,*[z for p in part for z in place(*p)])


def floorplan(s,x,second):
    # 大娘在左、门向屋内开。文字记录只给动作，不推断场景布局。
    color = RED if second else INK
    fill = PINK if second else SKY
    a,b=x-227,x+227
    s.box(fill,a,345,b,901)
    s.box(color,a,345,b,436)
    s.text(x,390,"重拍" if second else "初拍",51,PAPER)
    # 门框、门扇及其开启弧
    y = 721
    s.box(DARK,a,y-12,x-89,y+12)
    s.box(DARK,x+89,y-12,b,y+12)
    s.box(DARK,x+78,y-166,x+90,y+8)
    s.circle(DARK,x+83,y,12)
    s.circle(GOLD,x+83,y,6)
    s.circle(GOLD,x+75,y-137,8)
    for t in range(183,269,5):
        s.line("#AA956E",2.4,*[v for theta in (t,t+2.7)
                for v in (x+84+170*cos(radians(theta)),y+170*sin(radians(theta)))])
    s.text(x+163,501,"屋内",33,GREY,"regular")
    s.text(x+163,852,"门外",33,GREY,"regular")
    s.circle(DARK,x-151,621,17)
    s.circle(PAPER,x-151,621,10)
    s.text(x-151,564,"大娘",38,INK,"hei")
    for i, yy in enumerate((848,785,720)):
        side=(-1)**i
        step(s,x+side*20,yy,side*9,side,color)
    if second:
        step(s,x-30,659,-54,-1,color)
        step(s,x-7,604,-82,1,color)
        for dy in (-18,0,18):
            s.line(RED,4,x-81,622+dy*.55,x-106,622+dy)
    else:
        for i, yy in enumerate((654,587,520)):
            side=(-1)**(i+1)
            step(s,x+side*20,yy,side*9,side,color)
    s.text(x,978,"大娘开门" if not second else "他问候了大娘",47,color)
    s.text(x,1048,"他径直走了过去" if not second else "还轻抚她的肩头",47,color)


def second():
    s = Sheet(1280, "梁波罗  /  重拍", "同一扇门，两种演法")
    floorplan(s,290,False)
    floorplan(s,790,True)
    s.finish(FIG2,"据《文汇报》2018 年 5 月 27 日、上海文联",
             "2026 年 1 月 27 日记录绘制。脚步和站位为示意。")


if __name__ == "__main__":
    first()
    second()
