"""205｜可灵4.5预览版。生成离线图文预览。"""
from base64 import b64encode
from html import escape
from pathlib import Path
import re

from PIL import Image
from _md2html import convert


ROOT = Path(__file__).resolve().parent
ARTICLE = ROOT.parent / "文章" / "205_发布版.md"
PREVIEW = ROOT / "205_图文预览.html"
FIGS = (
    (ROOT / "205_图1_开放与升级_1080.png", "Kling 4.5 Preview 开到哪一步、变了哪四处", 1660),
    (ROOT / "205_图2_价格对照_1080.png", "每秒多少钱：可灵会员价与两组对照", 1500),
)
DESC = ("可灵12月14日晚开放Kling 4.5 Preview：单次最长45秒直出，新增480p样片模式，"
        "会员价480p低至0.11元/秒、1080p最低0.57元/秒。即梦也已上线这版模型。")

HEAD = """<!doctype html>
<html lang="zh-CN">
<head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<style>
:root{{color-scheme:light}} *{{box-sizing:border-box}}body{{margin:0;color:#232e2e;background:#f2efe7;font:17px/1.94 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft Yahei",sans-serif}}
main{{max-width:688px;margin:auto;padding:32px clamp(19px,5vw,46px) 58px;background:#fffefa;border-top:6px solid #113f41}}
header{{margin-bottom:30px}}header small{{color:#93402e;font-weight:600;letter-spacing:.12em;font-size:13px}}
h1,h2{{line-height:1.44;color:#103e41;font-family:"Songti SC","STSong","SimSun",serif;text-wrap:balance}}
h1{{margin:15px 0;font-size:clamp(25px,4.5vw,32px);font-weight:900}}
details{{font-size:14px;color:#566965;padding:0 0 13px;border-bottom:1px solid #d4c7ab}}summary{{cursor:pointer}}details p{{margin:10px 0}}
h2{{font-size:23px;margin:42px 0 16px;font-weight:900}}
h2:before{{content:"";display:block;background:#b53421;width:38px;height:3px;margin-bottom:11px}}
p{{margin:19px 0;overflow-wrap:anywhere}}strong{{color:#103f41}}figure{{margin:28px 0}}img{{width:100%;height:auto;display:block}}
a{{color:#165652;text-decoration:none;border-bottom:1px solid #b5cac0}}
footer{{color:#566765;border-top:1px solid #d4c7ab;margin-top:42px;font-size:14px;line-height:1.85}}footer h2{{font-size:18px;margin:18px 0}}footer h2:before{{display:none}}footer p{{margin:12px 0}}
@media print{{body,main{{background:white}}main{{padding:0}}details{{display:none}}h2{{break-after:avoid}}figure{{break-inside:avoid}}img{{max-width:410px;margin:auto}}}}
</style></head><body><main>
<header><small>一人短剧厂牌　/　2026.12.16</small><h1>{title}</h1>
<details><summary>本地预览　·　查看摘要</summary><p>{desc}</p></details></header>
"""


def preview():
    assert len(DESC) <= 120, len(DESC)
    md = ARTICLE.read_text()
    title = md.splitlines()[0][2:].strip()
    body = convert(md)
    uris = []
    for index, (asset, alt, height) in enumerate(FIGS, 1):
        with Image.open(asset) as im:
            assert im.size == (1080, height), (asset.name, im.size)
        raw = asset.read_bytes()
        uri = "data:image/png;base64," + b64encode(raw).decode("ascii")
        uris.append(raw)
        body, n = re.subn(
            rf"<p>【图 {index}：[^】]+】</p>",
            f'<figure><img alt="{escape(alt)}" width="1080" height="{height}" src="{uri}"></figure>',
            body)
        assert n == 1, (index, n)
    assert "【图" not in body and "**" not in body
    body, n = re.subn(r"<h2>来源与口径</h2>", "<footer><h2>来源与口径</h2>", body)
    assert n == 1
    body = body.rstrip("\n") + "</footer>"
    html = (HEAD.format(title=escape(title), desc=escape(DESC))
            + f"<article>{body}</article></main></body></html>")
    PREVIEW.write_text(html)
    saved = PREVIEW.read_text()
    assert saved == html
    assert saved.count("<h2>") == 6 and saved.count("<strong>") == 4
    assert saved.count("<figure>") == 2 and saved.count("<footer>") == 1
    for raw in uris:
        uri = "data:image/png;base64," + b64encode(raw).decode("ascii")
        assert saved.count(uri) == 1
    print(PREVIEW.name, len(saved), "摘要", len(DESC), "字")


if __name__ == "__main__":
    preview()
