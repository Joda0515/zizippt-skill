# 项目执行单｜由助手准备，不让用户逐页填表

从项目外使用 `python -B "技能目录/scripts/studio.py" 阶段名 "项目目录"`。一个项目一个新目录，输入文件均为 UTF-8，所有页码从 1 连续编号，不按印刷页脚。每个阶段检查前序文件与留存签名；改动从对应步骤重跑。不要把多个未审阶段串成一个无人看图的命令。

## V3.2 逐页证据

新建时在 brief.json 加 `"page_review":true`，plan 每页写 `proof`，详见 [落页说明](page-review.md)。旧项目不必补写虚假记录，缺少 proof 时进入人工复核。改过计划或从旧版升级时，先另存历史记录，再从 brief 开始运行。

## V3.1 新增字段（下方旧例仅展示基础字段，需合并）

1. `brief.json` 增加 `gaps` 数组，按页一行。示例 `{"page":1,"fact":"缺同口径开放时间","content":"核对绕行实例","expression":"同轴对比连续距离","visual":"寻找岸线断点原图"}`。无缺口时分别写出支撑判断的理由。纯虚构仅用于明确的模拟任务。实际网络中断可按 offline 记录失败过程并告知未核内容。公开检索无有效来源时先更换关键词或来源，仍不可核实只交待核稿。
2. public 要有实际打开的 web 来源。每条除下方基础字段另加 `query`（公开检索词）、`locator`（原文小标题或页段）、`excerpt`（至少8字符连续短摘）、`record`（项目内 UTF-8 阅读笔记相对路径）、`use`（采纳/舍弃及理由）、`rights`（使用边界，非商用汇报的公开图片可填“非商用汇报，转载许可未核”，同样适用于 assets 记录，无需等待授权确认）。笔记含该 URL、定位和短摘。保存少量必要引文，不抓取整站。笔记变动会使阶段签名失效。被舍弃的视觉来源也登记。不能伪造摘录或拿检索摘要代替原文。
3. public 的每条 assets 另写 `visual_query`（真实使用的视觉检索词）、`candidate`（对应已读的 web 来源 id，原图未能打开时在 assessment 如实区分正文、图注和已看图片）、`assessment`（素材内容、构图价值和采用或舍弃原因）。同一图源可支持多页。local 仍需在原稿中寻找图件。所有模式的 search 和 choice 说明具体对象与决策。
4. 每页 plan 再加 `{"relation":"比较","diagram":"table","why":"需要逐项核对里程","followup":"covered","recheck":"原表两年分母一致，无需补数","trial":false}`。选15种组件还须 `encoding` 描述尺度、单位或连接依据。followup 为 covered（证据已够）、researched（已二查，将新增来源写入 research，字段 `round` 为数字 2，关联 plan.sources，从 research 重新签验）、fallback（查不到，另加 limit 说明取消何种推断）。涉及真实图则同步更新 assets。关键机制或效果差的页设 `trial:true`，与高风险类型一起触发代表页试排。
5. draft、final 和 alternative 查几何。看 `.studio/*-geometry.json`，修复后移走旧渲染目录并重跑。自定义表达可用 custom，需说明结构与依据。成稿 verdict.pages 每行增加 `accuracy`（对照原文核对方向、数量、比例和状态）、`benefit`（画面哪一处节省了什么查找或比较）。

迁移旧项目时复制到新目录，补齐实际证据后从 brief 开始。旧稿单项诊断仍可单独运行原检查脚本。

## 制作前

按下列顺序写一份文件、运行对应阶段，再进行下一步。例子仅示字段。

1. `brief` → `brief.json`：`{"audience":"公众","purpose":"说明开放范围","scope":"一页试制","gap":"已给各段长度，缺比较图","mode":"local","local_basis":"input_only","pages":1}`。local_basis 只能按实际限制填写：input_only（用户明确只用原稿）、confidential（保密）、offline（禁网或不可用）、format_only（只改格式）、fiction（纯虚构资料）。在 scope 写真实限制，不能把不查旧项目当成禁网。其他情况用 public 且不发送私人信息。
2. `research` → `research.json`：`{"decision":"按提供的各段长度同尺度对照","sources":[{"id":"S1","kind":"input","title":"用户虚构练习第1段","finding":"两段开放，缺口未开放"}]}`。kind 为 input、derived 或 web。derived 写清公式；外查需逐条给 url、date、publisher，finding 写原文结论、范围与局限。public 即使不用外部内容，仍登记实际阅读的 web 和舍弃原因。查数据与查素材分两次判断：查到数据并不说明已有合适的现场和工程图。网页失效或禁止使用时记下舍弃原因和退路。
3. `assets` → `assets.json`：`[{"page":1,"role":"native","need":"判断断点影响","search":"原稿无地理底图，不需要定位","choice":"两行同尺度原生图","alternative":"虚构数据不借用真实地形","files":[]}]`。role 可为 scene、photo、map、mixed、native、text。前四项必须提供文件，后两项须写 alternative。记录每张**实际嵌入**的图片含重复使用次数：`{"path":"media/detail.png","source":"S1","rights":"用户授权本次内部使用","use":"局部对照，原图出处见备注"}`。使用项目目录内的相对路径，裁切或调色后登记实际嵌入文件。严禁给作为图像的空白背景伪造来源。优先用同份素材比较工艺；若改选素材，更新 assets、plan 并按新素材重建初稿，旧版保留在另一目录。仅支持 Pillow 可读的内嵌位图，带特殊媒体的母版另做人工核对。
4. `plan` → `plan.json`：`[{"page":1,"claim":"缺口影响连续通行","first":"先读连续长度再看总长","layout":"两行同起点，断点垂直对齐","background":"只衬托未贯通段","craft":"单位与数值同框，不同状态区分线型","anchor":"连续通行","benchmark":"已看同尺度对照样例，借用起点对齐而不抄构图","sources":["S1"]}]`。anchor 取两稿页面上同一个可编辑文本框内独有的连续短语，不用页脚。用 sources 关联每条事实及图片。benchmark 写实际看过的标尺编号、要借用的观察和取舍。整套先找过度重复，关键页可做不同读序试排。

## 实渲与独立精排

5. `draft`：制作 `draft.pptx`，程序自动核对素材、锚点，调用 PowerPoint 生成 `draft/`，小图只看节奏，每页再打开原尺寸单图。不可用截图代替原生稿。
6. `critique` → `critique.json`：**看初稿后、动成稿前**记录 `[{"page":1,"location":"图中间断点","observation":"两行起点不同难以比较","request":"对齐左端，保留原比例","decision":"rework"}]`。decision 为 rework 或 keep；保留也要说出位置、功能和依据。初稿缺主要素材时退回步骤3，内容问题退到步骤2。
7. `final`：另存 `final.pptx`，自动核对图片、渲染到 `final/`、格式检查 `.studio/format.txt`、读序及生成 `compare/` 等尺度对照。逐页复看最终实渲；旧渲染与文件不符则把旧渲染目录另存再执行。比较前不改变页序。用副本验证标题、图形和单位能改。重做成稿后旧结论不沿用。
8. `accept`：按 `polish-pass.md` 在 `review.json` 写全套逐页记录，运行一次，查看 `audit.json` 的问题。返回 3 表示等待审图。把实际实渲图片、原始任务和判据交独立评审，不先给制作者的自评；没有第二位评审时，在独立一轮看图并明确标为自审。具体核对每一页第一眼、真实素材有没有落实、关键读数、组内遮挡、可辨性与误读。不能确认则退回。原生图形过于简单的提醒只用于引起注意，不按图形数量验收。纯名单、条款可保留；若需解释空间，用同一事实区分索引与机理，至少看一次原生图解或可用实景的替代效果。若评审无法读取图片，不能署为已独立审图。写 `verdict.json` 后再次执行 accept：`{"revision":"照抄 audit.json 的 revision","reviewer":"独立复审或分轮自审及身份","edit_test":"说明试改对象与重新打开结果","pages":[{"page":1,"location":"上下两条断点","evidence":"左端一致，端点贴合，图注无遮挡","pass":true}],"answers":[]}`。answers 与 attention 逐条同序，解释具体证据；没有提醒才是空数组。false 需要返工而非直接改成 true。返回 1 为矛盾或返工，2 为缺文件、版本不匹配或技术错误，0 才完成该步。项目中保留原始评审意见。最后核实报告中的 revision 对应本次提交，禁止用旧报告交付。

脚本不从网络下载内容，也不验证是否真的读过页面。它核对记录、素材字节、PPTX 和渲染的一致性，不能判断视觉好坏、事实真伪、署名合规或评审者身份。图表数据、母版、主题、外链和动画需另行核对。无 Windows 桌面 PowerPoint 时报告未实渲，不能伪造 render.json 或放行正式稿。