"""218 | 本地绘图、离线预览及交稿检查。已进入后台的编辑记录不覆盖。"""
import json
import re
from base64 import b64encode
from hashlib import sha256
from html import escape
from pathlib import Path

from PIL import Image

from _cover_218 import DEST as COVER, print_cover
from _fig_218 import FIG1, FIG2, firms, xia
from _md2html import convert

BASE = Path(__file__).resolve().parent
ARTICLE = BASE.parent / "文章/218_发布版.md"
PREVIEW = BASE / "218_图文预览.html"
INFO = BASE / "218_编辑信息.json"
CARD = BASE / "218_增量卡.md"
DESC = ("12月18日华夏基金30集AI武侠投教短剧《投资江湖之秘籍风云录》上线红果；"
        "易方达、天弘、永赢、南方等基金公司也在做AI投教短剧。"
        "红果热度值为站内读数非播放量；合规审核与风险提示怎么嵌进流程，基金公司与学者各有说法。")
STATUS = "本地备稿（未上传、未定时、未发表）"
STYLE = """
:root{color-scheme:light}
*{box-sizing:border-box}
body{margin:0;background:#f2efe7;color:#1d302e;font:17px/1.88 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}
main{max-width:678px;margin:0 auto;padding:29px clamp(18px,5vw,42px) 56px;background:#fffefa;border-top:6px solid #113f41}
header{border-bottom:1px solid #d4c7ab;padding-bottom:14px;margin-bottom:24px}
small{color:#973725;font-size:13px;font-weight:600;letter-spacing:.06em}
h1,h2{font-family:"Songti SC",STSong,"Songti TC",serif;color:#103e41;line-height:1.42;font-weight:900;text-wrap:balance}
h1{font-size:clamp(23px,7vw,34px);margin:14px 0}
h1 span{display:block}
h2{font-size:clamp(22px,4vw,25px);margin:41px 0 16px}
h2:before{display:block;content:"";height:3px;width:39px;background:#b53421;margin-bottom:11px}
details,footer{color:#50635f;font-size:14px;line-height:1.8}
summary{cursor:pointer}
details p,footer p{margin:12px 0}
p{margin:18px 0;overflow-wrap:anywhere}
strong{color:#0e514c}
figure{margin:26px 0}
img{display:block;width:100%;height:auto}
footer{border-top:1px solid #d4c7ab;margin-top:40px}
footer h2{font-size:18px;margin:20px 0 14px}
footer h2:before{display:none}
a{display:inline-block;color:#125950;text-decoration:none;border-bottom:1px solid #b5cac0}
@media print{body,main{background:white}details{display:none}figure{break-inside:avoid}img{max-width:404px;margin:auto}h2{break-after:avoid}}
"""


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def preview():
    md = ARTICLE.read_text()
    title = md.splitlines()[0].removeprefix("# ")
    heading = escape(title)
    main, sources = md.split("## 来源与口径\n\n")
    boundary = sources.splitlines()[0]
    anchors = re.findall(r"^【图 [0-9]：[^】]+】$", main, re.M)
    plain = re.sub(r"^# .*?$|^【图 .*?$", "", main, flags=re.M)
    urls = re.findall(r"\]\((https?://[^)]+)\)", sources)
    assert all(url in CARD.read_text() for url in urls) and len(urls) == 3
    assert len(title) <= 24 and len(DESC) <= 120 and len(boundary) <= 120
    assert md.count("内容由AI生成") == 1 and len(anchors) == 2
    assert "12月18日" in plain[:120] and "华夏基金" in plain[:120]
    body = convert(md)
    assert body.count("<h2>") == 6 and body.count("<strong>") == 3
    images = []
    assets = [
        (FIG1, 1400, "据北京商报、中国证券报、中国基金报报道整理。红果热度值为站内读数，非播放量、也不是收入；1696 万为北京商报截至 12-20 18 时读数，超 1800 万为中国证券报 12-20 19:29 表述。"),
        (FIG2, 1400, "据北京商报（经中国网转载）、中国证券报、中国基金报（均经新浪财经转载）报道整理。各公司做法为其自述或媒体转述；「每分钟 1000 元以上」为某短剧制作团队口径，非市场均价。"),
    ]
    for i, (file, h, caption) in enumerate(assets, 1):
        with Image.open(file) as im:
            assert im.size == (1080, h)
            im.verify()
        anchor = anchors[i-1]
        token = f"<p>{anchor}</p>"
        assert anchor.startswith(f"【图 {i}：") and body.count(token) == 1
        uri = "data:image/png;base64," + b64encode(file.read_bytes()).decode("ascii")
        body = body.replace(token, f'<figure><img alt="{escape(caption)}" width="1080" height="{h}" src="{uri}"></figure>')
        images.append(dict(order=i, anchor=anchor, file=file.name, size=[1080, h], credit=caption, sha256=digest(file)))
    assert "【图" not in body and "**" not in body
    body = body.replace("<h2>来源与口径</h2>", "<footer><h2>来源与口径</h2>") + "</footer>"
    html = f"""<!doctype html>
<html lang="zh-CN">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title><style>{STYLE}</style></head><body>
<main><header><small>一人短剧厂牌　/　2026.12.21</small>
<h1>{heading}</h1><details><summary>本地预览　·　查看摘要</summary><p>{escape(DESC)}</p></details></header>
<article>{body}</article></main></body></html>
"""
    PREVIEW.write_text(html)
    assert PREVIEW.read_text() == html and html.count("<figure>") == 2
    stats = dict(han_characters=len(re.findall(r"[\u4e00-\u9fff]", plain)),
                 count_method="不计主标题、图锚点和来源节，含正文小标题",
                 h2_including_sources=md.count("## "), bold=md.count("**")//2,
                 title_characters=len(title), description_characters=len(DESC),
                 image_count=len(images), boundary_chars=len(boundary))
    assert 600 < stats["han_characters"] < 1500
    print(PREVIEW.name, stats)
    record = dict(number=218, title=title, description=DESC, prepared_date="2026-12-21",
                  status=STATUS, article_path="公众号/文章/"+ARTICLE.name,
                  article_sha256=digest(ARTICLE), preview_path="公众号/素材/"+PREVIEW.name,
                  body_stats=stats, images=images,
                  cover=dict(file=COVER.name, size=[900, 383], square_crop=[259, 0, 642, 383],
                             note="左侧三条（华夏：30集武侠投教剧、易方达/天弘/永赢也做、红果热度值超1800万）；右侧徽章「30 集 / 约30分钟」（合规 · 12-20：10 个误区单元 · 30 个剧情切片、热度值 1696 万 → 超 1800 万、每分钟 1000 元以上（某团队口径）、脚本经合规审核 · 剧中有风险提示）；居中裁切保留 tag「公募 · 投教」、主题「公募基金拍AI短剧」「30集投教剧上线红果」与下方两行「华夏 · 易方达 · 天弘 · 永赢」「红果热度值超 1800 万 · 非播放量」。",
                             sha256=digest(COVER)), sources=urls, increment_card="公众号/素材/"+CARD.name,
                  source_notes="北京商报（经中国网 12-21 09:13 转载，作者/李海媛；原链 bbtnews.com.cn/2026/1220/614679.shtml 未单独打开）：12 月 18 日华夏基金独家原创 AI 武侠投教短剧《投资江湖之秘籍风云录》上线红果短剧 App；共 30 集、总时长约 30 分钟，以「净值山庄」为舞台，由 10 个常见投资误区单元、30 个短小精悍的剧情切片构成；截至 12 月 20 日 18 时红果 1696 万热度、超 260 次收藏、106 次点赞；把追涨杀跌、看短期排名、频繁折腾、信玄学、迷信暴富秘籍、满仓押注、盲目听信评论区摆上台面，回归《闲钱入场》《长期持有》《分散配置》《理性看波动》；华夏基金表态（探索 AI 赋能内容生产、拓展投资者教育传播场景的一次新尝试，用老百姓听得懂、看得进去的烟火气表达，让专业投教真正走出圈层；投资者教育基地继续围绕普通人的真实需求）；田利辉（南开大学金融发展研究院院长）：选择红果短剧 App 意味着投教进入投资者原本就在的注意力场景；把合规约束嵌入生产流程的前端而非后端（选题阶段合规审查、脚本阶段固化风险提示语言、生成阶段保留人工核验权）；南方基金 3 月、4 月《你是否在雪山救过一只白狐》借网络热梗科普如何用「南方基金服务+小程序」查询基金赎回费；广发基金、兴证全球基金用 AI 设计虚拟投教 IP 形象；兴证全球基金 AI 播客节目《研究员请回答》两位 AI 数字人主播全欣、全毅；2024 年博时基金、东方红资管真人短剧；有公募品牌部人士称 AI 投教内容所有脚本和成品均经公司合规审核、相关短剧中也有投资风险提示；柏文喜（中国企业资本联盟副理事长）三条（不承诺暗示收益、不用「正当时」类话术；防 AI 幻觉与侵权；投教不越界为产品推荐）。中国证券报（经新浪财经 12-20 19:29 转载，来源标注中国证券报-中证网，作者未显示）：华夏基金、易方达基金、天弘基金、永赢基金等多家机构；华夏 30 集、约 30 分钟、10 个投资误区单元、30 个剧情切片，「目前红果热度值已经超过 1800 万」；易方达《这辈子投资我只做一件事》《穿越回古代搞事业》在小红书等平台走红，把红利指数投资等融入剧情；天弘基金拟人化小猫主角 大喵今、妙脆角猫、喵德赛、喵娜，从近期热门话题切入科普主动 ETF、算力、红利等热词；永赢基金依托黄金股 ETF 领域经验推出《穿越之觉醒理财系统》，首期即聚焦黄金股投资，科普黄金股为何比黄金弹性高；「930 新规」落地后重视「KOS」（关键意见销售）、加大机构账号矩阵运营投入；AI 绘图、视频生成、配音和智能剪辑降低门槛；某大型基金公司金融科技负责人：「过去员工主要依靠自己完成工作，如今逐渐转向一个人带着 Agent 团队协同工作」；万家基金翻拍《无间道》《繁花》。中国基金报（经新浪财经 12-18 21:19 转载，来源东方财富网，文章来源中国基金报；原标题《果然，AI短剧火到公募圈！基金巨头试水AI投教短剧，业内直言：AI永远替代不了创作者的判断与责任》）：全剧角色 风哥、傍一姐（同段亦写榜一姐）、老稳、玄玄子，是几种典型交易行为的浓缩；2024 年做投教短剧的基金公司已有十余家，主要布局抖音和微信视频号，B 站、小红书少量试水；《重生之我在基金公司当保洁》《重生之我在霸总短剧当投资助理》《穿书后帮老公夺回集团》《我在短剧里搞投资》每集 2—3 分钟；万家基金翻拍《无间道》《繁花》《英雄本色》；某短剧制作团队：质量较好的 AI 短剧制作成本每分钟 1000 元以上，相对真人实拍已大为降低；有基金公司称剧本多次打磨修改、「与合规反复拉扯」；鹏华基金「投资者本位」与提醒警惕非专业化或娱乐化内容陷阱；广发基金虚拟投教 IP + 数字人复刻；兴全基金双人 AI 播客《研究员请回答》全欣全毅；国投瑞银代码式创作（《从存折到养老金》《共读经典》《价值投资简史》）「形式可以交给技术，方向盘仍要握在自己手里」「AI 永远替代不了创作者的判断与责任」；南方基金「AI 可以提高效率，但人的价值依然不可忽视」。独立来源 3 个（北京商报、中国证券报、中国基金报），同一事件；三篇均为转载页（中国网 / 新浪财经 / 新浪财经）；三篇引述对象不同；红果热度为站内热度值，1696 万为北京商报 12-20 18 时读数，超 1800 万为中国证券报 12-20 19:29 表述；「930 新规」「KOS」仅中国证券报一句带过、未展开，本稿不解释具体条款；角色名本稿从中国基金报描述段用「榜一姐」；「每分钟 1000 元以上」为某短剧制作团队口径；合规做法是基金公司说法与专家建议，不是监管新规；30 集、约 30 分钟、10 个误区单元、30 个切片为三家一致口径，未到红果 App 逐集核对；本号 207（红果免广告付费与分账）与 208（学 AI 短剧致富课）只作区分引用。",
                  planned_settings=dict(creation_source="含AI生成内容", original=False,
                                        mid_article_ad_count=0, mid_article_ad_position=None,
                                        group_notification=False, scheduled=False),
                  draft_id=None, scheduled_at=None, published_at=None, url=None)
    INFO.write_text(json.dumps(record, ensure_ascii=False, indent=2)+"\n")
    assert json.loads(INFO.read_text()) == record
    print(INFO.name, "已回读")


if __name__ == "__main__":
    if INFO.exists():
        previous = json.loads(INFO.read_text())
        if previous.get("status") != STATUS or any(previous.get(k) for k in ("draft_id", "scheduled_at", "published_at", "url")):
            raise SystemExit("已进入后续编辑阶段，停止重建。")
    xia()
    firms()
    art = print_cover()
    art.save(COVER, optimize=True)
    with Image.open(COVER) as saved:
        assert saved.size == (900, 383) and saved.tobytes() == art.tobytes()
    preview()
