"""202 转发封面。用几何图形画长衫、礼帽和街景，排字保留居中方裁。"""
from math import cos, sin, radians
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw, ImageFont


DEST = Path(__file__).resolve().with_name("封面_202_梁波罗_900x383.png")
S = 4
INK, PAPER, RED = "#113F41", "#F8F2E3", "#B53421"
DEEP, GOLD, MIST = "#082F34", "#BD934E", "#92AAA0"
FONTS = Path("/System/Library/Fonts")


def pts(*coords):
    return tuple(round(v*S) for v in coords)


def print_cover():
    im = Image.new("RGB", pts(900, 383), PAPER)
    d = ImageDraw.Draw(im)

    def box(c, k):
        d.rectangle(pts(*c), k)

    def shape(k, *p):
        d.polygon(pts(*p), k)

    def stroke(k, w, *p):
        d.line(pts(*p), k, width=round(S*w), joint="curve")

    def circle(x, y, radius, k, border=None, w=1):
        d.ellipse(pts(x-radius, y-radius, x+radius, y+radius), k,
                  outline=border, width=round(w*S))

    # 远景为虚构的装饰天际线，仅作年代提示。
    rng = Random(202)
    for start in [-85, 660]:
        for cx in range(start, start+350, 7):
            for cy in range(0, 290, 7):
                radius = (cy/290)**1.6
                if radius > .15:
                    circle(cx, cy, radius, "#CECCB8")
    circle(818, 87, 101, RED)
    for i in range(10):
        box((689, 64+14*i, 907, 65+14*i+i*.37), PAPER)
    for x, y, w in [(637, 169, 50), (676, 126, 32), (713, 137, 32),
                    (740, 113, 68), (812, 142, 57), (864, 93, 54)]:
        box((x, y, x+w, 298), MIST)
        box((x+5, y-6, x+w-5, y), MIST)
        for col in range(x+3, x+w-4, 7):
            for row in range(y+5, 246, 9):
                if rng.random() > .28:
                    box((col, row, col+2.6, row+5), PAPER)
    # 阶梯式装饰建筑。
    for x, y, w in [(658, 199, 53), (696, 98, 46), (733, 165, 55),
                    (789, 207, 58), (831, 157, 68), (883, 131, 48)]:
        for frac, h in ((.28, 29), (.63, 14), (1, 0)):
            span = w*frac/2
            box((x+w/2-span, y-h, x+w/2+span, 307), INK)
        for win in range(x+4, x+w-3, 7):
            stroke(MIST, 1.5, win, y+4, win, 231)
        stroke(INK, 2, x+w/2, y-26, x+w/2, y-49)
    shape(INK, 635, 201, 900, 248, 900, 383, 635, 383)
    for y in range(280, 383, 9):
        stroke("#2D5A59", .75, 640, y-22, 900, y)

    # 长衫立领与斜襟。衣襟压线不同于衣料的细暗纹。
    shape(INK, 0, 0, 151, 0, 160, 48, 249, 77, 256, 390, 0, 390)
    for x in range(-42, 257, 10):
        stroke("#2B5655", .8, x, 104, x+31, 384)
    shape("#2D615D", 144, 0, 151, 0, 160, 48, 246, 76,
          175, 63, 146, 70, 130, 57)
    shape(PAPER, 0, 0, 144, 0, 124, 27, 71, 44, 11, 26)
    shape(INK, 0, 7, 15, 18, 59, 31, 72, 41, 77, 82, 0, 55)
    shape(INK, 77, 41, 98, 27, 124, 18, 146, 0, 157, 46, 139, 61, 106, 76, 78, 87)
    stroke("#739184", 1.7, 0, 13, 15, 23, 57, 35, 68, 43, 72, 79)
    stroke("#739184", 1.7, 143, 9, 125, 22, 98, 32, 82, 43, 86, 80)
    stroke(DEEP, 6, 0, 54, 19, 66, 59, 79, 79, 84, 114, 74, 143, 60, 157, 47)
    stroke("#5D827A", 1.4, 0, 56, 19, 68, 59, 81, 79, 86, 114, 76, 143, 62, 157, 49)
    seam = (75, 40, 79, 88, 77, 105, 72, 120, 65, 133, 48, 149, 14, 178, -10, 203)
    stroke(DEEP, 9, *seam)
    stroke("#749287", 1.8, *seam)
    shape("#214D4D", 245, 86, 212, 121, 181, 271, 211, 216, 217, 360, 245, 386)
    stroke(DEEP, 2, 229, 170, 211, 216, 224, 360)
    # 小口袋与折叠绢帕
    shape("#DCCEA9", 124, 204, 138, 187, 160, 193, 179, 179, 188, 198)
    shape(PAPER, 136, 201, 157, 181, 175, 201)
    shape(DEEP, 108, 202, 198, 195, 199, 209, 110, 216)
    stroke("#87A599", 1.5, 110, 202, 198, 195)
    def button(x,y,a):
        def coord(dx,dy):
            return x+dx*cos(a)-dy*sin(a), y+dx*sin(a)+dy*cos(a)
        for sign in [-1,1]:
            for end in [-1,1]:
                loop = [v for i,j in ((1,0),(17,0),(22,end*4),(28,end*4),
                        (31,0),(26,-end*4),(20,-end*4),(16,0)) for v in coord(sign*i,j)]
                stroke(DEEP, 6.4, *loop)
                stroke("#849C87", 2.6, *loop)
        circle(x+1,y+1,8,DEEP)
        circle(x,y,6,"#A7B39D",DEEP,1)
        stroke(INK, 2, x-4,y-1,x+1,y+3,x+4,y-1)
    button(77,57,0)
    button(74,116,.33)
    button(15,176,.92)

    # 右侧礼帽，用加宽帽檐、缎带及帽冠凹槽提示材质。
    def hat(*points, color, edge=None, width=1):
        a = radians(-12)
        path = [pts(780+x*cos(a)-y*sin(a),254+x*sin(a)+y*cos(a)) for x,y in points]
        d.polygon(path, color)
        if edge:
            d.line(path+[path[0]],edge,width=round(width*S),joint="curve")
    def ellipse(rx,ry,cy):
        return [(rx*cos(radians(i)),cy+ry*sin(radians(i))) for i in range(0,360,4)]
    hat(*ellipse(144,39,36), color=DEEP)
    hat(*ellipse(145,41,27), color="#33615C",edge="#F0D29B",width=2)
    hat(*ellipse(132,35,27), color=DEEP)
    hat((-96,19),(-82,-74),(-77,-85),(-60,-92),(-22,-92),(4,-87),(36,-93),
        (65,-91),(77,-86),(82,-74),(96,19),(81,28),(61,33),(0,39),(-58,34),(-78,29),
        color=DEEP,edge="#F0D29B",width=2)
    hat((-87,-14),(-78,-73),(-74,-81),(-62,-86),(-32,-87),(0,-80),(30,-87),
        (62,-87),(70,-83),(57,-72),(0,-68),(-36,-71),(-58,-63),(-68,-49),(-72,-14),
        color="#37655F")
    hat((-64,-75),(-38,-84),(0,-77),(47,-85),(63,-82),(49,-77),(0,-72),(-41,-78),
        color=DEEP)
    hat((-55,-57),(-43,-60),(-13,-44),(45,-57),(56,-56),(25,-51),(-18,-37),
        color="#1E5351")
    hat((-92,-11),(-67,-3),(-19,1),(23,1),(68,-4),(92,-12),(95,16),(73,23),
        (30,30),(-19,31),(-70,25),(-95,17), color=RED)
    hat((29,4),(46,9),(44,23),(27,27),color="#76231E")
    hat((55,7),(72,-2),(75,19),(56,22),color="#76231E")
    hat((42,6),(54,5),(55,25),(44,26),color="#D47B4E")
    hat((-119,40),(-71,54),(-20,59),(47,57),(89,51),(48,62),(-24,63),(-77,57),
        color="#799084")

    # 中央票签和题字，四角与边线完整收在方形转发图内。
    box((245, 0, 655, 383), PAPER)
    for left, right, y0, y1, weight in [(268,632,12,370,1.9),(273,627,17,365,.7)]:
        c=15
        stroke(INK,weight,left+c,y0,right-c,y0,right,y0+c,right,y1-c,
               right-c,y1,left+c,y1,left,y1-c,left,y0+c,left+c,y0)
    for x in (280,620):
        for y in (24,358):
            shape(RED,x-4,y,x,y-4,x+4,y,x,y+4)

    def title(txt, x, y, size, color, stroke_px=0, sans=False):
        name = "Hiragino Sans GB.ttc" if sans else "Supplemental/Songti.ttc"
        f = ImageFont.truetype(str(FONTS/name), size*S, index=2 if sans else 0)
        sw = round(stroke_px*S)
        l,t,r,b = d.textbbox((0,0), txt, font=f, stroke_width=sw)
        xy = (round(x*S-(l+r)/2), round(y*S-(t+b)/2))
        assert 274*S < xy[0]+l and xy[0]+r < 627*S
        d.text(xy, txt, fill=color, font=f, stroke_width=sw)

    box((320,45,580,88), RED)
    title("梁波罗的 AI 授权",450,66,28,PAPER,sans=True)
    title("剧中服饰",450,155,80,INK,.65)
    title("也要他点头？",455,242,57,RED,.5)
    for i in [-1,1]:
        stroke(GOLD,1.6,450+149*i,315,450+103*i,315)
        stroke(GOLD,.8,450+139*i,319,450+109*i,319)
    title("《新51号兵站》",450,315,27,INK,.3)
    return im.resize((900,383), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    art = print_cover()
    art.save(DEST, optimize=True)
    with Image.open(DEST) as check:
        assert check.size == (900,383) and check.tobytes() == art.tobytes()
    print(DEST.name, DEST.stat().st_size)
