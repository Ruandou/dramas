---
name: wechat-mp-publish
description: 微信公众号「一人短剧厂牌」的文章与贴图发布全流程：正文导入、按锚点插图、文中广告按长稿规则插入、标题摘要、原创声明、封面、存草稿、定时发表、群发通知、管理员扫码验证、线上核验，以及已发表文章修改（含封面 1:1 裁切）、登录过期、二维码过期、上传重复、定时时间错位等故障恢复。当需要把 Markdown 稿导入公众号后台、设置定时/群发、核验发布结果，或处理上述异常时使用。
---

# 公众号发布流程与故障处理

## 适用边界

- 只操作公众号「一人短剧厂牌」（`mp.weixin.qq.com`）。视频号、抖音等其他账号一律不读、不回、不发。
- 发布/群发/修改/删除的微信验证二维码，必须由管理员本人扫；助手只负责把二维码截图交出去。
- 不调用任何付费生成 API；配图用本地 Pillow。发布环节不产生 API 费用。
- 仓库是 public：登录 token、密码、邮箱不写入仓库文件。

## 前置检查

1. 确认浏览器当前页是已登录的公众号后台，且账号名为「一人短剧厂牌」。登录过期（页面出现「请重新登录」「登录超时」）立即停止，走「登录过期」流程。
2. 只用一个标签页操作；填写表单中途不导航离开。浏览器里其它标签（抖音、视频号等）不碰。
3. 记录当前 URL 里的 `token`；每次登录后 token 会变，后续所有后台 URL 都要用新 token。
4. 本地图片先起静态服务：`python3 公众号/榜单/serve_assets.py 公众号/素材 8791`，页面内用 `fetch` 取图。
5. 稿件三件套齐了再进后台：`文章/0NN_发布版.md`、`素材/0NN_增量卡.md`、`素材/_gen_0NN.py`（图与封面）。
6. **正文配图是硬门槛（2026-12-04 173 事故）**：每篇正文至少 1 张真实配图（本地 Pillow 生成的图表/示意图，或真实截图），且在进后台前已生成、目检过。**表格不是插图，封面、广告图、图注也不算**——原生 `<table>` 是排版元素，不能拿来顶配图名额。零正文图的稿件不得进入发表流程：已发表文章的修改页只能替换/删除已有图、不能新增，没图就只能删文重发，所以必须在这里拦住。插图操作见 §4。
7. **动手前先确认窗口在前台**：CDP 受信任点击在窗口最小化/页面隐藏时**静默失效**（无报错、事件不送达）。先区分两种情况：
   - **窗口最小化/切后台**：`Page.bringToFront` 后 `visibilityState` 变 `visible`、`outerWidth > 0`，点击恢复。2026-11-11 事故：最小化导致图片库「确定」「取消」连点无效。
   - **整机锁屏**（`ioreg -n Root -d1 -a | grep -A1 ScreenIsLocked` 为 true）：`outerWidth=0`，bringToFront / setWindowBounds / open -a / System Events 全部无效，受信任点击一律不投递。此时走「纯 JS 路径」（见 §4 补充），不必等解锁；保存、原创、封面、发表等按钮的 JS 点击仍然有效，只有正文图片库的「确定」不行。
8. **每日主稿 ≤3 篇**（2026-12-02 管理员决定，账号主要靠推荐）：进后台前先核对当天已发表的主稿数；同日第 2、3 篇须各自过差异化门（材料锚点不同、组织方式不同、各有本号增量、不共用小标题骨架），超过 3 篇须用户当日明确同意。短项（≤600 字/贴图）另计，不用于凑数。依据见 `公众号/整改计划_2026-10-20.md`「排期」2026-12-02 条。

## 一、文章发布

### 1. 生成正文 HTML

```bash
python3 公众号/素材/_md2html.py 公众号/文章/0NN_发布版.md 公众号/素材/_tmp_body_0NN.html
```

检查输出：`h2` 数、`table` 数、`strong` 数、图锚点数（≥1，与稿件一致；0 个即零正文图，按前置检查 6 停发补图）、无 `**` 残留。图锚点形如 `【图 1：…】`，必须独立成段。**表格不顶图**：有 `table` 不等于有配图。

### 2. 打开编辑器

```
https://mp.weixin.qq.com/cgi-bin/appmsg?t=media/appmsg_edit_v2&action=edit&isNew=1&type=10&token=<TOKEN>&lang=zh_CN&timestamp=<毫秒>
```

等到页面出现两个 `.ProseMirror`。`[0]` 是标题，`[1]` 是正文。

### 3. 粘贴正文并即时校验

对 `.ProseMirror[1]` 派发 `ClipboardEvent('paste')`，`text/html` 放 HTML、`text/plain` 放去标签文本。粘贴后立刻核对：h2、p、table、strong、图锚点数量与 HTML 一致。

### 4. 按锚点插图（图片库上传 + 受信任点击）

**不要**用 paste 带图片 File，也不要用 `execCommand('insertHTML')` 塞 `<img>`——ProseMirror 会报「内容插入失败」。可行路径是走工具栏图片库：

1. 定位包含「【图 N」的 `<p>`，`Range.selectNodeContents(p)` 选中锚点文字。
2. 点工具栏「图片」→「从图片库选择」，等弹窗出现。
3. 页面内 `fetch('http://127.0.0.1:8791/'+encodeURIComponent(name))` 取 blob，构造 `File`，用 `DataTransfer` 写入弹窗里 `input[type=file][accept*=bmp]` 的 `files`，派发 `change`。
4. 等弹窗显示「1 / N 项」（N 是本次上限，不是库内总数；图库会**自动选中**刚上传的新图，旧选中项会被替换）。
5. 用**受信任点击**（CDP/Playwright 的 click，不是 `el.click()` 或回车）点弹窗「确定」；JS 点击在此处不生效。按钮只认 `getBoundingClientRect().width > 0` 的那个——同名弹窗可能有隐藏副本，坐标会读出 0,0。
6. 每张等 5—6 秒，确认 `img.naturalWidth > 10` 且锚点文字消失。三张插完锚点应为 0。

**上传是否成功别看计数**：计数不随库容量变化。取弹窗首项缩略图 `background-image` 的 URL，把 `/300?` 换成 `/0?` 载入 `Image()` 读 `naturalWidth/Height`，与本地图尺寸比对（如 1080×960 vs 1080×990），一致即上传成功且已选中。

若第 5 步后锚点仍在或图片数不变，重开图片库重试，不要退回 paste。

### 4b. 纯 JS 插图（锁屏/无受信任点击时）

2026-11-12 实测：锁屏下整套发布只有「正文图片库确定」必须受信任点击；其余按钮（保存草稿、原创确定、封面下一步/确认、发表、继续发表）都可 `el.click()`。正文图用下面这条路径绕过：

1. 打开图片库 → `input[accept*=bmp]` 逐张上传（`change` 事件即可，上传走微信自己的管线）。每张上传后读首项缩略图 `background-image`，`/300?` 换 `/0?` 得原图 URL，并核对尺寸。**同一 input 连续上传第二张前先 `inp.value = ""`**，否则第二次 `change` 不触发、两张拿到同一个 URL。
2. 取编辑器内部视图：页面全局 `window.__mpBodyChecktextView` 就是正文的 ProseMirror EditorView（`v.dom === .ProseMirror[1]`，`v.state.schema.nodes.image` 有 src/data-src/data-w/data-ratio 等 attrs）。
3. 用事务把锚点段落整个替换为「para 包一个 image」：

```js
const v = window.__mpBodyChecktextView;
const state = v.state;                     // 每次替换前重新取，别复用旧 state
const z7 = state.schema.nodes.image, paraT = state.schema.nodes.para;
let pos = null, size = null;
state.doc.descendants((n, p) => { if (n.isTextblock && n.textContent.includes('【图 1')) { pos = p; size = n.nodeSize; return false; } });
const img = z7.create({src: url, 'data-src': url, _src: url, 'data-w': '1080', 'data-ratio': '0.8888888888888888', style: 'width: 100%;'});
v.dispatch(v.state.tr.replaceWith(pos, pos + size, paraT.create(null, img)));
```

4. 锚点消失后保存草稿并**重载核验**：`img.naturalWidth` 必须是原图宽（1080），且保存后重载仍在。
5. 报错 `RangeError: Applying a mismatched transaction` = 复用了 dispatch 前的旧 `state`；每张图重新读 `v.state` 与重新定位锚点即可。
6. **上传会顺带插图**：纯 JS 上传时，图片库在 `change` 后可能把图自动插进正文当前选区（2026-11-13 实测：锚点处堆了 4 张，含误插的封面）。保存前必须用 `v.state.doc` 清点 `nodeleaf`/`image` 节点，按偏移删掉多余项，只留锚点位置的图；保存重载后再核对 `img` 数量与尺寸。

若 `window.__mpBodyChecktextView` 不存在（换版/换页），先跑一遍全局扫描找 view：`for (k in window) if (window[k]?.state?.doc && window[k]?.dispatch) ...`。

### 4c. 文中广告（仅长稿，2026-11-26 起）

- 后台「文章中部广告」保持**手动插入**，不切智能插入；不改底部、留言区、关键词广告设置。
- 仅 `body_stats.han_characters ≥ 1500` 且 H2 ≥ 3 的长稿，在第二节最后一段之后插入 1 个；每篇最多 1 个，短稿不插。
- 不把广告插在引语、来源、图注、表格或操作步骤中间；插入后确认前后段落仍连续。
- 保存草稿后重载，核对正文只有 1 个广告块；发布后把「中部广告：1 个/位置」记入 `0NN_编辑信息.json`。
- 观察两周；若阅读或推荐占比连续两篇低于插入前同量级稿，暂停。

### 5. 标题与摘要

- 标题：`.ProseMirror[0]` 聚焦 → `selectAll` → `execCommand('insertText', …, title)`。校验 `textarea#title` 的值。
- 摘要：`#js_description` 用原生 setter 赋值，再派发 `input`/`change`；目标 ≤120 字，后台计数以实际为准。

### 6. 原创声明

1. 点 `#js_original .js_original_apply` 打开弹窗；「文字原创」默认选中。
2. 作者框：可见的 `input.js_author[placeholder="请输入作者"]`。
3. **只赋值不会更新计数**：赋值后依次派发 `keydown`、`keypress`、`input`、`keyup`、`change`，看到计数变成 `6/8` 且「作者不能为空」消失，再点「确定」。
4. 成功后校验 `span.js_type_explicit` 为「文字原创」、`span.js_author_explicit` 含作者名。

### 7. 封面

点 `#js_cover_null .js_imagedialog`（`.select-cover__btn` 有时点不动）→ 找到 `input[type=file][accept*=bmp]`，塞 File 并派发 `change` → 等图片库首项出现且 `selected`（异步，稍等再读）→ 「下一步」→「确认」→ 校验 `.js_cover_preview_new` 的 background-image 是 `https://mmbiz.qpic.cn/…`。

「编辑封面」弹窗比视口高时，「确认」的 y 会超出 `innerHeight`（点不到）。先 `Emulation.setDeviceMetricsOverride {width:1280, height:900}`，点击后再 `Emulation.clearDeviceMetricsOverride`。

**封面这条路不需要受信任点击**：图片库里的「下一步」和编辑封面的「确认」都认 `el.click()`（2026-11-12 锁屏实测）。注意两点：① 封面弹窗的第一步按钮是「下一步」不是「确定」，找不到「确定」别硬找；② 误点「上一步」会把选中清空并退回图片库，需要重新点选图片再「下一步」。

### 8. 存草稿与重载复核

点「保存为草稿」，URL 会变成 `type=77&appmsgid=<DRAFT_ID>`。重载后逐项核对：标题、摘要、h2、表格、加粗、三张图尺寸、图锚点 0、原创、封面。任何一项不符，先修再往下。

### 9. 定时与群发

1. 点「发表」，等弹窗出现（class 可能是 `.new_mass_send_dialog`，也可能只是 `.weui-desktop-dialog`；按「定时发表」文字找）。页面加载后可能先弹「话题卡片」「路线指南」等新功能提示，会吞掉第一次点击——先点「我知道了」再点「发表」。
2. 定时开关：取最后一个 `.weui-desktop-switch`。**只点一次** `.weui-desktop-switch__box`（JS 单点即可）；同一脚本里再点 label 会二次切换、把开关关掉。出现 `.mass-send__timer` 才算成功。受信任点击有时报 did not become interactive，改用 JS 单点。
3. 日期：点 `.mass-send__timer .weui-desktop-form__dropdown__dt`，在可见的 `.weui-desktop-dropdown__list-ele` 里选「今天」或「明天」。切到明天后，若有额度，群发开关会自动变为开启且可用。
4. 时间：输入框只是显示层。点**可见的 `.weui-desktop-form__input`** 打开选择器（点 `.weui-desktop-picker__time` 有时不展开）；点 `.weui-desktop-picker__time__hour li` 后页面会重渲染，分钟点击可能被吞，需要再点一次 `__minute li`。选中 class 是 `weui-desktop-picker__selected`。核对选中索引与输入框值一致，否则会按旧时间提交。
5. 群发通知：第一个开关。**判定状态别看类名**——label 可能一直带 `weui-desktop-switch_loading`、box 没有 checked/active 类，但实际是开的。看 `getComputedStyle(box).backgroundColor`：`rgb(7,193,96)` 绿=开，`rgb(177,178,179)` 灰=关；文案同步为「已开启/未开启群发通知」。**现发流程默认会开**（2026-11-11 实测：未要求群发时它是绿的），要求不群发就关掉，确认变灰再发表。显示「今天没有通知次数」时不可开。开关、发表、继续发表都可用 JS 点击（锁屏也可）。
6. 出现「该时刻定时消息过多…」属正常提示，可继续。
7. 点弹窗里的「发表」→ 确认框可能只有「发表/取消」，也可能有「继续发表」；按需点「继续发表」→ 等微信验证二维码。二维码弹窗 class 是 `.weui-desktop-dialog`（不是 `.dialog_wrp`），按「微信验证」文字查找。
8. **最后一道状态校验**：确认框文案必须与要求一致——要求不群发时出现「已开启群发通知」→ 立即「取消」，回去关开关重来，不能点「继续发表」。

### 10. 扫码与核验

- 截图二维码交管理员扫；助手绝不代扫。**页面隐藏时 `Page.captureScreenshot` 返回全白**：改在页面内把 `img[src*=safeqrcode]`（同源）`drawImage` 到 canvas → `toDataURL` → 解码写 PNG，再 `open` + 对话附图。
- 扫码成功后页面会跳回首页。核验首页定时卡文字：`定时发表 明天/今天 HH:MM 已开启群发通知/未开启群发通知`，标题一致。
- 已发表后核验发布接口（`/cgi-bin/appmsgpublish?sub=list`，`/cgi-bin/publish_list` 已 404）与线上页；贴图再核 `share_imageinfo` 的图片顺序。发表条 `type=10002` 没有 sent_time/publish_status，看 `msgid`、`appmsg_info[0].is_deleted`、`copyright_status`（先 0 后转 11）。

## 一A、已发表文章修改（含封面 1:1）

> 2026-11-29 实测：已发表文章**可以**修改，每篇 3 次，支持标题、正文文字、图片、视频、封面、摘要。此前“已发表不能改封面”的判断是错的。

### 入口

1. 首页「近期发表」找到目标文章行，右侧有铅笔/编辑图标（`.weui-desktop-mass-media` 内、`.weui-desktop-opr-btn_primary` 的非 disabled 按钮），悬停显示「还可以修改N次」。
2. 点该图标，会开新标签：
   `https://mp.weixin.qq.com/cgi-bin/masssendmodify?action=edit_new&appmsgid=<APPMSGID>&idx=1&msgid=<APPMSGID>&modify_version=1&...&token=<TOKEN>&lang=zh_CN`
3. 页面顶部会写「每篇内容可修改3次，当前还可以修改N次……」，底部按钮是「预览 / 提交修改」。

**不要**用普通编辑页 `appmsg_edit&type=77&appmsgid=...` 改已发表文章：它能打开、也能改封面，但「保存为草稿」不会更新线上；点「发表」返回「参数错误，请注意备份内容后重试」。

### 改封面（重点：2.35:1 与 1:1 是两套裁切）

1. 在修改页点「封面和摘要」里的封面图（`.appmsg_modify_cd__cover`），弹出「裁剪 / 替换」。
2. 点「替换」→「从图片库选择」→ 上传同一张封面（重新上传会让 1:1 裁切重新可选）→「确定」。
3. 进入「编辑封面」后，先点标题为「1:1 (转发卡片)」的 `.cover-preview-card` 里的 `.card-content`，让 jCrop 切到 1:1（`getOptions().aspectRatio === 1`）。
4. 900×383 封面、holder 594×253 时，居中选区应为 `[170.5, 0, 423.5, 253]`：
   `window.jQuery('.crop-img').data('Jcrop').setSelect([170.5,0,423.5,253])`
5. 点「确认」。
6. **必须核对**后台 `coverDialog.articleData.crop_list.crop_list_percent` 里的 `1_1`：
   - 居中：`x1≈0.286`、`x2≈0.712`
   - 左对齐（错误）：`x1=0`、`x2≈0.4256`，线上小图会把文字切在右侧
7. 下载 `cdn_1_1_url` 的 383×383 图，目检文字完整居中；只看 2.35:1 预览不算核验。
8. 点「提交修改」→ 确认框「确定提交修改？」→「确定」→ 管理员扫码验证。
9. 扫码后回首页/发布接口，重新取 `pic_cdn_url_1_1` 并下载 383×383 复核。文章原链接、阅读数不变。

### 修改边界

- 只改用户要求的那一项；提交前看「修改记录」是否只列该项（如「已修改封面 1/1」）。
- 修改次数有限（每篇 3 次），不做试探性提交；先在编辑态核对 crop_list 和预览图，再提交。
- 「修改」页只用于已发表文章；新稿仍走普通编辑器 + 定时/发表流程。

## 二、贴图发布

1. 首页「新的创作 → 贴图」会开新标签；URL 含 `type=77&createType=8`。
2. 标题栏留空（线上标题取描述第一行）。描述写入 `.ProseMirror[1]`，段间用全角空格（U+3000）单独成行。
3. **别把标题计数器当图片数**：标题上限 20，会显示 `0/20`；描述上限 1000，显示 `x/1000`。
4. 上传：用 `input[type=file][accept*=bmp]` 塞 3 个 File 并派发 `change`。**每次 change 会把选中的 3 张全部上传**；重复触发会产生重复图。上传后数可见的 `.image-selector__bottom-list-item`，不是 3 就删多余。
5. 删除：选中末尾缩略图 → 点含 `a.comm_del` 的 `.image-selector__edit-bar-item` → 若有确认弹窗点「确定」。保留第一组 1→2→3，避免顺序错乱。
6. 顺序核验：发布后用 `share_imageinfo` 的 `file_id` 顺序，配合本地图 32×32 灰度签名比对，确认与 1→2→3 一致。
7. 发表：弹窗「发表贴图无需开启群发通知」→「发表」→ 扫码。贴图不占群发额度、无原创入口。

### 周榜：周一 14:00 现发，不定时

周榜（厂牌榜）固定周一 14:00 **现发**，不要用定时。流程在贴图基础上多三步：

1. **补窗口**：窗口为上周一至周日（7 个采样日）。`python3 fetch.py backfill --board 1` 补齐热播榜；好评榜/预约榜老期次多为 404，只补窗口内缺的日期即可（用 `fetch.ingest` 定向抓）。发前核对 7 天 × 3 榜齐全。
2. **算周指标**：全勤天数、平均名次、平均指数；每日榜首；新面孔（本周之前从未进过前 100）；掉出（窗口首日在榜、末日不在）；预约榜首末对比；题材按本周曾上榜去重计数。口径写进图注，别把「最高名次」写成「排名」。
3. **出图**：`python3 公众号/榜单/_gen_week.py`，三张 1080×1440（周榜热播 / 换血 / 预约与题材）。描述第一行写「厂牌榜 NNN · 起—止」，段间全角空格。
4. **现发**：草稿页直接「发表」→ 弹窗（贴图无需群发）→「发表」→ 扫码。到点手动发，不建定时任务。
5. **误设定时的补救**：首页定时卡点「取消发表」→ 弹「取消后，内容将不会发表…」点「确认」→ 重开草稿（`appmsgid` 不变）→ 按现发流程重发、重新扫码。

核验：首页「已发表」条目 + `appmsgpublish` 的 msgid/时间 + `share_imageinfo` 三图顺序（签名比对）。

## 三、故障处理

| 现象 | 原因 | 处理 |
|---|---|---|
| 页面显示「登录超时/请重新登录」 | 会话过期 | 停手；打开登录页 →「扫码登录」，截图交管理员；登录后 token 会变，重开编辑器 URL |
| 编辑页打不开、提示 not found | token 已失效/换号 | 用新 token 重开；不要复用旧 URL |
| 作者计数一直 0/8、提示不能为空 | 组件只听键盘事件 | 赋值后补发 keydown/keypress/input/keyup/change |
| 时间输入框显示 08:00，但实际按 11:42 提交 | 输入框非模型，选择器才是 | 点开选择器，点选小时/分钟 li，核对选中索引 |
| 定时开关点不动 | 开关是 label + 隐藏 input | 点 `__box`，再点 label，再设 checked + input/change |
| 扫码提示二维码过期 | 二维码有时效 | 关掉验证弹窗（状态会保留）→ 再点「发表」→「继续发表」→ 新码 |
| 扫码后编辑页直接关闭 | 提交成功并跳首页 | 到首页看定时卡；未发表则查 appmsgpublish |
| 周榜误设了定时、要求现发 | 定时卡与现发冲突 | 首页定时卡「取消发表」→ 确认「取消后，内容将不会发表」→ 重开草稿 → 直接发表 → 重新扫码 |
| 贴图里出现 6/9 张重复图 | change 重复触发 | 保留第一组三张，选中末尾逐张删除 |
| 图片上传后页面无变化 | 选错了 file input | 认准 `accept` 含 `bmp` 且位于 webuploader 容器里的那个；优先在页面内 fetch + File |
| 图片顺序不确定 | 列表顺序≠文件顺序 | 下载线上图做 32×32 灰度签名，与本地图比对 |
| 保存后重载内容缺失 | 保存未完成/版本冲突 | 等保存跳转后再重载；冲突时走「查看新草稿 → 最新的草稿」 |
| 受信任点击「确定/取消」全无反应，JS 点击也不动 | 窗口最小化/页面隐藏（`outerWidth=0`、`visibilityState=hidden`） | `Page.bringToFront`，确认 `visibilityState=visible` 后再点；2026-11-11 事故 |
| 弹窗按钮坐标读出 0,0 | 同名弹窗存在隐藏副本 | 只取 `getBoundingClientRect().width > 0` 的按钮 |
| 图片库上传后计数不变 | 计数是「已选/上限」，不是库容量 | 取首项缩略图 `/300?`→`/0?` 比对 `naturalWidth/Height` 与本地图 |
| 点「发表」第一次无反应 | 新功能提示弹窗（话题卡片/路线指南）吞点击 | 先关「我知道了」再点 |
| 群发开关看似 loading、无 checked 类，确认框却说「已开启群发通知」 | 状态类不可靠；现发流程默认开 | 看 box 背景色绿=开灰=关；要求不群发→取消→点 `__box` 关到灰→重新发表 |
| 封面「确认」点不到（y 超出视口） | 编辑封面弹窗高于页面 | `Emulation.setDeviceMetricsOverride` 高 900 → 点击 → 清除 |
| 二维码截图全白 | 页面隐藏时截图空白 | 页面内 canvas 导出 `img[src*=safeqrcode]` → dataURL → 写文件 → open |
| `publish_list` 接口 404 / 空 body | 路径已变更 | 用 `/cgi-bin/appmsgpublish?sub=list&f=json&ajax=1` |
| 受信任点击全部失效且 `outer=0` | 整机锁屏（`CGSSessionScreenIsLocked=true`） | 不等解锁，走 §4b 纯 JS 路径；保存/原创/封面/发表都可用 `el.click()`，只有正文图片库「确定」不行 |
| 正文插图报 `RangeError: Applying a mismatched transaction` | 复用了 dispatch 前的旧 `state` | 每张图重新读 `window.__mpBodyChecktextView.state` 并重新定位锚点 |
| 连续上传两张，第二张拿到的 URL 和第一张一样 | 同一个 file input 再次赋值没触发 `change` | 第二张前先 `inp.value = ""`，再设 `files` 并派发 `change` |
| 锁屏下标题 execCommand 后 `textarea#title` 仍为空 | 隐藏标签页里 title 编辑器未就绪 | 保存草稿后重载，再 `focus + selectAll + insertText`，校验 `textarea#title` |
| 封面弹窗找不到「确定」 | 封面流程按钮是「下一步」/「确认」 | 图片库点「下一步」，编辑封面点「确认」；误点「上一步」要重新选图 |
| 已发表文章编辑页点「发表」报「参数错误，请注意备份内容后重试」 | 普通编辑页不支持已发表文章 | 不要保存/重发；回首页走「修改」铅笔图标 → `masssendmodify?action=edit_new`（§一A） |
| 已发表文章小图/1:1 封面文字被切 | 封面 1:1 裁切默认左对齐（`x1=0`、`x2≈0.4256`），与 2.35:1 是两套裁切 | 走 §一A 修改流程：1:1 卡片 + jCrop 居中 `[170.5,0,423.5,253]`，确认 `crop_list_percent` 的 1_1 为 `x1≈0.286`、`x2≈0.712`，下载 383×383 复核 |
| 已发表文章修改次数用不掉/不确定能否改 | 后台对已发表文章开放 3 次修改，支持标题/正文/图片/视频/封面/摘要 | 首页已发表行会显示「还可以修改N次」；按 §一A 走官方「修改」入口，别用普通编辑页 |

## 四、发布后记账

- 写 `素材/0NN_编辑信息.json`：状态、draft_id、定时/发表时间、URL、群发与否、标题摘要、图、证据分级、验收结果。
- 更新 `整改计划_2026-10-20.md` 的候选池与期号（榜单日更会占用周报期号，需顺延）。
- 若插入文中广告，记录数量、位置与广告位设置状态。
- 账号检测记录按 `公众号/账号检测记录.md` 规则补 D+1/D+2；token 不落库。
- 提交/推送必须获得当次明确授权；提交前扫描 token、密码、邮箱等敏感串。

## 五、红线

- 不代扫二维码；不操作其它账号；不用付费 API。
- **零正文配图的稿件不发表**：每篇至少 1 张真实插图；表格、封面、广告图、图注都不算配图（见前置检查 6，2026-12-04 173 事故）。
- 已发表内容只在用户明确要求时走官方「修改」流程（§一A，每篇最多 3 次）；不得用普通编辑页重发、不得删除重发来“覆盖”，提交前核对「修改记录」。
- 不擅自改广告位设置；中部广告只按 §4c 手动插，每篇最多 1 个，不切智能插入。
- 表单填写中途不导航离开；每次保存/提交后必须重载或读接口复核，不凭“看起来对”。
- 任何“最高/上限”类数字，正文必须带口径与来源分级，不写成到手价。

## 资源

- `references/mp-selectors.md`：粘贴、插图、原创、封面、定时、上传、发布核验的可复制 JS 片段与接口字段。
