# 短剧创作知识库 v2｜118 张

[真人盲读（先读后投）](evaluation/v2/盲读.html) · [第二轮报告：12 对新题与首集试读](evaluation/v2/REPORT.md) · [四视图制作](../docs/四视图制作.md)

[首轮效果报告](evaluation/REPORT.md) · [20 组逐镜对读](evaluation/PAIRS.md) · [评测与复现](evaluation/PROTOCOL.md)

目标是帮作者在一场具体的戏里选一个做法、验证一次效果。不是剧本语料库、提示词拼接器或新门控。默认按需启用；对总导演说「本轮不查知识卡」即可回到原流程。无需训练、联网、向量数据库或制作素材。

## 快速使用

在仓库根执行，Python 3 + PyYAML 6（已列入 [依赖](../script/requirements.txt)）：

```sh
python3 script/knowledge.py --check
python3 script/knowledge.py --role story-architect --query '两难 选择 代价'
python3 script/knowledge.py --role scene-writer --ratio 9:16 --cast-size 2 --query '亲情 话里有话 认亲 发现 信物'
python3 script/knowledge.py --role scene-writer --ratio 9:16 --cast-size 3 --query '人物口吻 句式偏好 三人调度 站队'
python3 script/knowledge.py --role script-reviewer --query '判词腔 生硬 双短句'
python3 script/knowledge.py --id E01 --json
```

第二个创作查询可拿到 **L22** 和 **D27**。比如父亲说「你搬走，我可不管送饭了」，却把女儿用了十年的凹盖饭盒拉到自己这边。若此场没有认信物的动作，就只用 L22，不为 D27 补戏。写完问：静音后能否看出他在意？只听对白能否听懂两人正在分家？仍须通过原流程自检。

## 只读路径（Read / Grep，无需 Bash）

1. 先确认是否启用。有导演派发的对应候选则直接看卡。否则在 [基础索引](index.yaml) 与 [v2 增量索引](index-v2.yaml) 确认角色槽位和同义词；从当前戏提取 2–4 个具体触发词，如「对峙、逼问、反打」，不要只写剧种、身份或景别。
2. 仅在对应分类的 `cards.yaml` 对 `^  tags:.*(对峙|逼问|反打)` 做 Grep（前 2、后 8 行即可读一张）。先排除不匹配的画幅，未知画幅只用 `any`。每槽选最贴近行动及信息差的一张；匹配不等于适用。不要通读全库、抓取外部素材或读取 evaluation。
3. 依次看 `when`、`avoid`。角色人数、谁看得到、叙事功能或制片硬约束不符就弃用；不必凑满。只迁移 `do` 的方法，不抄 `example`；写后用 `check` 定位台词、动作或切点。缺库、故障或无匹配时退回原流程；异常向导演报告。

| 槽 | 内容 | 触发词示例 |
|---|---|---|
| [S01–20](storytelling/cards.yaml) | 剧情人物 20 | 两难、反转、情感债、钩子 |
| [L01–25](dialogue/cards.yaml) | 对白潜台词 25 | 言行反差、答非所问、称谓 |
| [D01–30](directing/cards.yaml) | 导演分镜 30 | 视线、调度、对峙、发现 |
| [E01–15](editing/cards.yaml) | 剪辑连续性 15 | 追逐、交接、动作拆分、服装 |
| [F01–10](failures/cards.yaml) | 事故与误判 10 | 判词腔、穿帮、加秒、误报 |
| [V01–06](vertical/cards.yaml) | 竖屏调度 6 | 遮挡关系、纵深走位、三人调度 |
| [P01–06](profiles/cards.yaml) | 语言画像 6 | 遮名换人、句式偏好、承压变调 |
| [M01–06](ensemble/cards.yaml) | 多人对白博弈 6 | 诱导确认、利益冲突、打圆场 |

## 谁在什么时候用

- [总导演](../.qoder/agents/drama-director.md) B1.1：B2 和 B4 派发前用 CLI，就当前大纲或本集场戏发候选。不把创作卡和采纳理由交给审核师。只读路径是无命令权限时的语义筛选，未必与 CLI 同序。
- [故事架构师](../.qoder/agents/story-architect.md) 检验最弱的一处结构，最多 1 张 S。[分镜编剧](../.qoder/agents/scene-writer.md) 每场最多 1 张 S/L/P/M 和 1 张 D/E/V，在粗预算通过后选择，写 SEG 正文前仍须做细预算。
- [审核师](../.qoder/agents/script-reviewer.md) R1/R2 先独立初评，之后针对疑点查至多 1 张 F 和 1 张创作卡作反证。以原文与原量表为准，不因命中、未命中或未采纳加减分或开 notes。不改维度 6 补审。
- [分镜构建师](../.qoder/agents/segment-builder.md) 只转译。卡片不是资产，不入剧本格式、制片规范、YAML 或生成提示词。原有双轨、逐集、预算、G1–G6、R1/R2 与 notes 清零不变。

## 追溯与复查

[检索器](../script/knowledge.py) 只读索引、[19 条来源登记](sources.yaml)与分类文件。v2 默认启用。--cast-size 数的是在场参与者（含沉默者），不传则不猜第三人。先按画幅、最低人数、必备意图和冲突词过滤；弱题材词不独立触发，显式口吻问题优先 P。其余，每个命中标签贡献 2 + 词长，近义词贡献 2，同标签只计一次。同分优先对应画幅专卡，再按编号。结果显示命中依据（≈ 表示扩展），`--json` 返回结构化卡片或空列表。仅做中文片段匹配，仅识别邻近否定，无法从自由文本可靠推断人数和真实意图；先核对条件，再决定用不用。按 ID 查阅不经过角色或画幅筛选。 旧实验使用 `--version 1`（100 张 / 18 来源，不能传 `--cast-size`）。

每张卡是「触发条件 → 方法 → 反例边界 → 原创例子 → 可核验问题」。来源用 `source` + `locator` 定位，来源支撑的是方法或观察，不代表作者推荐本仓的具体改写。20 张导演卡从 [creDreams/PROSE](https://github.com/creDreams/PROSE) 的三组首集剧本与导演分镜对照提炼（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，已改写，原作及许可详见登记）。其余结合 Scriptnotes、John August、Russell Sharman 的剪辑教材及仓内教程、规范与事故。未导入 SEAM-Bench、付费剧本、整段转录、视频、原始数据集或评测稿。规范冲突服从仓库与项目权威文件；不在卡内维护门控数值。

修改卡片需保持 ID、字段、分类配额与出处可查；调整版本、配额时同步索引和校验。提交前验证：

```sh
python3 -B script/knowledge.py --check
python3 -B -m unittest script.test_knowledge knowledge.evaluation.test_compare
bash script/check_zcode_agents.sh
python3 -B knowledge/evaluation/context.py --check
python3 -B knowledge/evaluation/compare.py report
```

首轮 [固定题面](evaluation/scenes.yaml)、[候选卡快照](evaluation/retrieved.yaml) 和输出独立存放。`context.py --check` 验证与首轮题面和检索正文的一致性，`compare.py report` 复算两位评委的原始票。升级检索后请另开评测版本，不用旧票证明新版本效果。

第二轮按 [新竖屏题面](evaluation/v2/vertical.yaml) 独立取样两次。`python3 -B knowledge/evaluation/v2/paired.py report` 复算新题，`python3 -B knowledge/evaluation/v2/compare.py report` 复算整集。两者均不代表真人票或成片验证。
