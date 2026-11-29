"""Render the asynchronous-memory diagram for article 153."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


WIDTH, HEIGHT = 1080, 1240
PAPER = "#F2F4F3"
INK = "#1E2B2A"
DEEP = "#1F3B3A"
CARD = "#FFFFFF"
MUTED = "#5F6F6D"
ACCENT = "#C98A3E"
SOFT = "#E6DED0"

HIRAGINO = Path("/System/Library/Fonts/Hiragino Sans GB.ttc")
SONGTI = Path("/System/Library/Fonts/Supplemental/Songti.ttc")
NOTO = Path("/usr/share/fonts/opentype/noto")
OUTPUT = Path(__file__).with_name("153_图1_异步记忆_1080.png")


def font(size, *, title=False, bold=False):
    if title and SONGTI.is_file():
        return ImageFont.truetype(str(SONGTI), size, index=0)
    if HIRAGINO.is_file():
        return ImageFont.truetype(str(HIRAGINO), size, index=2 if bold else 0)
    family = "Serif" if title else "Sans"
    weight = "Bold" if title or bold else "Regular"
    return ImageFont.truetype(str(NOTO / f"Noto{family}CJK-{weight}.ttc"), size, index=2)


def arrow(draw, y):
    draw.line((540, y, 540, y + 22), fill=ACCENT, width=5)
    draw.polygon(((540, y + 32), (528, y + 16), (552, y + 16)), fill=ACCENT)


def main():
    image = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(image)

    draw.rectangle((0, 0, WIDTH, 200), fill=DEEP)
    draw.text((58, 46), "异步记忆怎么进生成器", font=font(70, title=True), fill=PAPER, anchor="lt")
    draw.text((62, 138), "Agentic LongLive 的做法", font=font(33), fill="#D9C7A9", anchor="lt")

    boxes = [
        (228, 112, "① 已揭示的 prompt", ["只读到这里，后面的镜头还不知道"]),
        (368, 192, "② 记忆 agent（另一组 GPU）", ["人物 · 物件 · 场景", "各存文字状态 + 最新图"]),
        (588, 192, "③ 拼记忆图、写实体卡", ["全局图 G + 单镜记忆图 M", "实体卡只给 prompt 点名的实体"]),
        (808, 122, "④ 辅助 GPU 预填 attention sink", ["视频不用停下来等记忆"]),
    ]
    for top, height, title, lines in boxes:
        draw.rounded_rectangle((58, top, 1022, top + height), radius=20, fill=CARD, outline=SOFT, width=2)
        draw.rectangle((58, top, 70, top + height), fill=ACCENT)
        draw.text((96, top + 20), title, font=font(37, bold=True), fill=INK, anchor="lt")
        for index, line in enumerate(lines):
            draw.text((96, top + 76 + 38 * index), line, font=font(29), fill=MUTED, anchor="lt")

    for y in (340, 560, 780):
        arrow(draw, y)

    panels = [
        ("38.2 → 64.5", "持久状态"),
        ("44.1 → 89.0", "主角身份"),
        ("15.0 → 55.4", "回访一致性"),
    ]
    draw.rectangle((58, 962, 1022, 1084), fill="#E3E9E7")
    for index, (value, label) in enumerate(panels):
        x = 88 + index * 316
        draw.text((x, 982), value, font=font(43, bold=True), fill=DEEP, anchor="lt")
        draw.text((x, 1040), label, font=font(27), fill=MUTED, anchor="lt")

    draw.text((60, 1112), "测试：LongStory-Online，25 个故事、857 镜", font=font(27), fill=MUTED, anchor="lt")
    draw.text((60, 1150), "数值为准确率（节选三项），LongLive-2.0 上的结果", font=font(27), fill=MUTED, anchor="lt")
    draw.text((60, 1192), "论文 arXiv:2611.34907v1 ｜ 一人短剧厂牌整理", font=font(25), fill=MUTED, anchor="lt")

    image.save(OUTPUT, optimize=True)


if __name__ == "__main__":
    main()
