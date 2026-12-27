"""从本目录运行 python3 -B reader.py，标准输出为可离线分发的完整 HTML。"""
import json
import re

from compare import DIMENSIONS, versions


def unpack(shot):
    (sid, seg, _, _, _, seconds, _), text = shot
    match = re.fullmatch(r"(.+?)｜(.+) ([^ ]+\[.+?\]：)(「.+」)", text)
    if not match:
        raise ValueError(f"{sid} 无法分离说话人和台词")
    return [sid[-3:], seg, seconds, *match.groups()]


def render():
    data = [[unpack(shot) for shot in version] for version in versions(1)]
    payload = json.dumps([DIMENSIONS, data], ensure_ascii=False, indent=1)
    return PAGE.replace("__SCRIPT_DATA__", payload.replace("<", r"\u003c"))


PAGE = r"""<!doctype html>
<html lang="zh-CN">
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; form-action 'none'">
<title>EP01 · 双稿盲读</title>
<style>
*{box-sizing:border-box}
body{margin:auto;padding:24px 4vw 80px;max-width:1260px;color:#223732;background:#f5f3ed;font:16px/1.7 system-ui,sans-serif}
h1,h2,.line{font-family:Georgia,"Songti SC",serif}
h1{font-size:32px;margin:4px 0 10px}h2{font-size:22px;margin:0}
small,.meta{font-size:14px;color:#556864}small{letter-spacing:1px}
header{max-width:820px}p{margin:6px 0}
nav,.tools,.choices,.row{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
nav{position:sticky;top:0;z-index:1;padding:12px 0;background:#f5f3ed;border-bottom:1px solid #bdc9c0}
button,select,textarea,input{font:inherit;color:inherit;accent-color:#156255}
button,select,textarea,input[type=number],.choices label{background:#fffefa;border:1px solid #c4cec6;border-radius:8px;padding:7px 13px}
button,select,label{cursor:pointer}button:hover:enabled,.choices label:hover{border-color:#156255}
button:disabled{opacity:.48;cursor:default}
.primary,.choices label:has(:checked){background:#15584f;color:white;border-color:#15584f}
a{color:#15584f;margin-left:auto;text-underline-offset:4px}
.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin:16px 0}
.single{grid-template-columns:1fr;max-width:800px;margin:16px auto}
article,#ballot{background:#fffefa;border:1px solid #d9dfd7;padding:18px 22px;border-radius:12px;overflow-wrap:anywhere}
article h2{display:flex;align-items:center;justify-content:space-between;color:#15584f}
.shot{border-top:1px solid #e1e5db;padding-top:12px;margin-top:12px}
.line{font-size:19px;font-weight:bold;color:#164f46}
#ballot{max-width:800px;margin:36px auto;scroll-margin-top:150px}
.row{justify-content:space-between;padding:12px 0;border-bottom:1px solid #e1e5db}
.choices label{padding:6px 12px}.choices input{margin:0 6px 0 0}
textarea{display:block;width:100%;margin:6px 0 16px;resize:vertical}
input[type=number]{width:110px}.tools{margin:16px 0}
@media(max-width:720px){.pair{grid-template-columns:1fr}article,#ballot{padding:14px}
nav{gap:6px;font-size:14px}button,select{padding:7px 9px}.row{align-items:flex-start;flex-direction:column}}
</style>
<header>
<small>EP01　/　9:16 竖屏　·　36 镜　·　120 秒</small>
<h1>《还烫嘴！》双稿盲读</h1>
<p>阿芥跟师傅鲁七跑腿十年，试开双门铺。田酥送饼给茶客；石榴挑茶，另有收茶人。西棚在西、炉在东，铁钩在北柱。</p>
<p class="meta">请通读两稿，再独立投票。只看台词时，试着猜谁在说话。判断画面时，想想几秒内观众实际能看到什么。</p>
<p class="meta">顺序随机，同一页内全程不变。仅本地使用，刷新会清空答卷，请先导出。</p>
</header>
<nav>
<button id="prev">上一段</button>
<select id="view" aria-label="阅读范围">
<option value="both">整集对照</option><option value="A">整集 A</option><option value="B">整集 B</option>
</select>
<button id="next">下一段</button>
<label><input type="checkbox" id="mask">只看台词 · 遮名</label>
<a href="#ballot">投票 ↓</a>
</nav>
<main id="pages"></main>
<section id="ballot">
<h2>盲评投票</h2>
<p class="meta">选择表现更好的一版，难分高下选「平」。五项都选后可解盲，解盲即锁票。</p>
<div id="votes"></div>
<p><label>实际改稿用时（分钟，可空） <input id="minutes" type="number" min="0" step="any" placeholder="未记录"></label></p>
<label>备注（可空）<textarea id="note" rows="3" placeholder="可记下镜号、偏好原因或难拍之处。"></textarea></label>
<div class="tools"><button class="primary" id="reveal" disabled>锁票并解盲</button><span id="progress" aria-live="polite"></span><a href="#view">返回阅读 ↑</a></div>
<div id="result" hidden>
<h2>本次评阅</h2>
<textarea readonly id="report" rows="10" aria-label="解盲结果"></textarea>
<div class="tools"><button id="copy">复制结果</button><button id="save">导出文本</button><span id="status" role="status"></span></div>
</div>
</section>
<script>
"use strict";
const [dimensions, scripts] = __SCRIPT_DATA__;
const el = id => document.getElementById(id);
const view = el("view"), mask = el("mask"), minutes = el("minutes");
let flip = crypto.getRandomValues(new Uint8Array(1))[0] % 2;
try {
  const key = "ep01-blind-v2:" + location.pathname;
  const prior = sessionStorage.getItem(key);
  if (prior === "0" || prior === "1") flip = Number(prior);
  else sessionStorage.setItem(key, String(flip));
} catch { /* 某些浏览器禁止 file: 页面存储；本页内仍保持同一顺序。 */ }
const order = {A:flip, B:1-flip};
const segments = [...new Set(scripts[0].map(shot => shot[1]))];
segments.forEach((seg, i) => view.add(new Option("第 " + (i+1) + " / " + segments.length + " 段", seg), i));
view.selectedIndex = 0;
function add(parent, tag, text, cls="") {
  const child = document.createElement(tag);
  child.className = cls;
  child.textContent = text;
  parent.append(child);
  return child;
}
function draw() {
  const pages = el("pages"), range = view.value;
  const index = segments.indexOf(range);
  el("prev").disabled = index < 1;
  el("next").disabled = index < 0 || index === segments.length - 1;
  pages.replaceChildren();
  const single = range === "A" || range === "B";
  for (const seg of index < 0 ? segments : [range]) {
    const pair = add(pages,"div","","pair" + (single ? " single" : ""));
    for (const tag of single ? [range] : ["A","B"]) {
      const article = add(pair,"article","");
      const heading = add(article,"h2","版本 " + tag);
      add(heading,"small",seg);
      for (const [sid, group, seconds, camera, visual, speaker, speech] of scripts[order[tag]]) {
        if (group !== seg) continue;
        const shot = add(article,"div","","shot");
        add(shot,"div",sid+"　"+seconds+" 秒"+(mask.checked ? "" : "　"+camera),"meta");
        if (!mask.checked) {
          add(shot,"p",visual);
          add(shot,"div",speaker,"meta");
        }
        add(shot,"p",speech,"line");
      }
    }
  }
}
function change(step) {
  view.selectedIndex += step;
  draw();
  document.querySelector("nav").scrollIntoView();
}
view.onchange = () => change(0);
mask.onchange = draw;
el("prev").onclick = () => change(-1);
el("next").onclick = () => change(1);
draw();

const answers = Array(dimensions.length).fill("");
function validate() {
  const n = answers.filter(Boolean).length;
  el("progress").textContent = minutes.validity.valid ? n+" / "+dimensions.length+" 已选" : "用时请填非负数字或留空";
  el("reveal").disabled = n !== answers.length || !minutes.validity.valid;
}
dimensions.forEach((dim,i) => {
  const row = add(el("votes"),"div","","row");
  add(row,"strong",dim);
  const group = add(row,"div","","choices");
  group.setAttribute("role","radiogroup");
  group.setAttribute("aria-label",dim);
  for (const value of ["A","平","B"]) {
    const label = add(group,"label","");
    const radio = add(label,"input","");
    radio.type = "radio";
    radio.name = "vote"+i;
    radio.value = value;
    radio.onchange = () => { answers[i] = value; validate(); };
    label.append(value);
  }
});
minutes.oninput = validate;
validate();
el("reveal").onclick = () => {
  if (answers.includes("") || !minutes.validity.valid || !el("result").hidden) return;
  const names = ["原稿","试稿"];
  const identify = tag => names[order[tag]];
  const report = ["EP01 · 还烫嘴！ / 单次盲评", "A："+identify("A")+"　B："+identify("B")];
  answers.forEach((v,i) => report.push(dimensions[i]+"："+(v === "平" ? v : v+"（"+identify(v)+"）")));
  report.push("实际改稿用时："+(minutes.value ? minutes.value+" 分钟" : "未记录"),"备注："+(el("note").value.trim() || "无"));
  el("report").value = report.join("\n");
  document.querySelectorAll("#ballot input,#note,#reveal").forEach(control => control.disabled = true);
  el("result").hidden = false;
  el("result").scrollIntoView({block:"center"});
};
el("copy").onclick = async () => {
  try {
    await navigator.clipboard.writeText(el("report").value);
    el("status").textContent = "已复制";
  } catch {
    el("report").select();
    el("status").textContent = "已选中，请手动复制";
  }
};
el("save").onclick = () => {
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([el("report").value],{type:"text/plain;charset=utf-8"}));
  link.download = "EP01-盲评结果.txt";
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
};
</script>
</html>"""


if __name__ == "__main__":
    print(render())
