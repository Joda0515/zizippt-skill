![zizippt-skill V3.1 Public｜城市规划与城市设计汇报](assets/showcase/cover.png)

# zizippt-skill · V3.1 Public

V3.1 新增[常规政府汇报案例页设计指南](references/case-page.md)和 [15 种可编辑图解及中文标杆](references/diagram-selection.md)。制作时先核实资料，再根据现场、数据和实施办法安排页面。升级前请备份旧版，使用旧项目时按[执行单](references/studio.md)补齐研究与选材记录。

**把规划文本、专业图件和项目清单，整理成可以在 PowerPoint 里继续修改的汇报稿。**

适用于城市规划、城市设计和政府工作汇报。在 AI 助手中手动选择技能，提供材料并说明听众和任务。默认交付 **可编辑 PPTX、逐页 PNG 和总览图**，无需外部版式库。完整实渲流程需要 Windows 和桌面版 PowerPoint。

[查看案例](#案例展示) · [安装](#安装) · [使用示例](#使用示例) · [设计思路](#设计思路) · [技术架构](#技术架构) · [常见问题](#常见问题)

[下载 V3.1 稳定版](https://github.com/Joda0515/zizippt-skill/releases/download/v3.1/zizippt-skill-V3.1-Public.zip) · [版本说明](https://github.com/Joda0515/zizippt-skill/releases/tag/v3.1)

## V3.1 的工作方式

新建或深度重排时，助手按[八阶段项目流程](references/studio.md)记录材料、制作与复核结果，不需要用户填写 JSON。逐页核对计划与实际嵌入的图片，结合 [12 张虚构标尺与原生组件](references/craft.md)选择表达方式。若出现连续页面图形过于单一等风险，需对代表页做[备选设计比较](references/second-look.md)，看过实际效果后再决定是否采用。

- 公开研究模式先查公开来源并核对原文，单独寻找视觉资料，按页记录取舍。指定“只用原稿”“不联网”、保密或只改格式时不查；不对外发送非公开材料。公开检索不等于授权付费生成图片。
- 先定读序，再定视觉主体。适合承载信息的实景可全幅；普通页根据数据、政策和图件的关系做第二轮精排，不依赖旧项目。
- 初稿和成稿分别实渲，逐页复核。`polish_check.py` 核对记录与实际变化，不给审美打分。无实渲条件时明确交付待核稿。

## 案例展示

### 折汀仓街｜滨水步廊贯通方案

**只新开放 240 米，为什么能多走 700 米？** 西段 460 米和东段 500 米原本就已开放，但中间不通。接通仓前的 240 米后，最长连续步行距离从 500 米变为 1,200 米。增加的 700 米里，有 460 米是原本就开放的西段。

[下载四页可编辑 PPTX](assets/showcase/zheting.pptx?raw=true) · [查看高清总览](assets/showcase/overview.png)

[![四页案例：仓群轴测、岸线断点、仓前横剖与贯通前后对照](assets/showcase/overview.png)](assets/showcase/overview.png)

[01 封面轴测](assets/showcase/01.png) · [02 岸线断点](assets/showcase/02.png) · [03 空间剖切](assets/showcase/03.png) · [04 成效对照](assets/showcase/04.png)

第 3 页的标注直接指向装卸区、绿带和步廊。打开 PPTX，在 PowerPoint 的“选择窗格”中找到“仓库至水岸横剖轴测”，即可选中整组，也可以进一步选取组内构件。

![仓前横剖轴测：保留装卸空间，以绿带分隔人车，沿水岸布置步廊](assets/showcase/03.png)

> 本案例的地名、项目、空间关系和数据均为虚构。图件仅用于说明设计方法，不是测绘成果或工程依据。

## 安装

这是由助手调用的技能，不是 PowerPoint 插件，也不是双击运行的转换程序。以下分别介绍 **Codex** 和 **God Agent** 的安装与调用方式。

1. 下载上方稳定版安装包并完整解压，保留 `references/benchmarks/` 下的 12 张图片。也可在仓库顶部选择 **Code → Download ZIP**。将直接包含 `SKILL.md` 的目录命名为 `zizippt-skill`，保留 `scripts/`、`references/` 和 `requirements.txt` 的相对位置。
2. 在该目录打开终端，用助手实际使用的 Python 解释器安装依赖。

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. 按所用客户端选择一种安装方式。升级时先备份旧目录，不要同时启用两个同名副本。
   - **Codex**：将整个 `zizippt-skill` 文件夹放入项目根目录的 `.agents/skills/` 下，确保入口为 `.agents/skills/zizippt-skill/SKILL.md`。在该项目中打开 Codex，输入 `$zizippt-skill` 并附上任务说明。
   - **God Agent**：将整个 `zizippt-skill` 文件夹作为本地技能导入。新建会话，在技能选择器中手动选择 `zizippt-skill`。
4. 用下方第一条示例试做一页。打开 PPTX，试改一个数字、移动一个图形，再对照 PNG 检查字体、换行和位置。

**验证环境**：Windows、Python 3.13、微软雅黑、桌面版 PowerPoint。原生制作依赖见 [requirements.txt](requirements.txt)。包内不含字体或 Office；读取 PDF、Word、Excel 时，可能还需 PyMuPDF、python-docx 或 openpyxl。

## 使用示例

### 不带附件，试做一页

```text
用 zizippt-skill 给方案评审会做一页可编辑 PPTX。
虚构项目折汀仓街：西段 460 米已开放，中段 240 米未开放，东段 500 米已开放。
按同一比例对照现状和中段贯通后的方案，分别计算开放总长和最长连续步行距离。
用原生图形，标明数据虚构，不调用生图服务。只做这一页，附 PNG。
```

### 从报告组织汇报

```text
用 zizippt-skill 把附件第四章整理成 8 分钟的方案审议稿。
先说明需要比较的方案，再列各自约束。保留原图图例、范围和近期远期口径。
材料没有给出的条件列为待核实，不补造结论。
```

### 核对项目清单

```text
用 zizippt-skill 将附件做成工作进展汇报，分开统计计划、在建和已完成项目。
检查同名项目是否重复，无法判断的单列。附可回查的计算底表。
```

### 只改指定页

```text
用 zizippt-skill 只改第 3 页，保留母版和原图，突出两版方案的差异。
另存副本，其余页面不动，附修改前后的 PNG。
```

## 设计思路

**固定读者找信息的位置，不固定图文展开的方式。** 正式内容页用标题说明判断，导语解释依据，主体按任务选择合适的图表。需要定位时保留范围和索引，需要比较时统一尺度，解释空间层次时再用剖切轴测。

[![Zizippt 设计系统构想：核对材料、策划素材、独立构图、精排验收，发现问题后回到对应环节修订](assets/showcase/thinking.png)](assets/showcase/thinking.png)

**从材料中提炼判断，让判断决定图文的组织方式。** 在折汀仓街案例中，先把“开放总长”和“最长连续距离”分开核算，再选择三种图件回答不同问题：

- [断点在哪里？](assets/showcase/02.png) 把仓库立面与里程轴对齐，标出两段步道之间未开放的 240 米。
- [步行与装卸如何分开？](assets/showcase/03.png) 用横剖轴测把仓门、绿带和步廊放在同一幅图里。
- [为什么能多走 700 米？](assets/showcase/04.png) 在同一尺度上对照现状和方案，让读者看清新增中段与接入西段的区别。

同一个判断可以跨页展开。封面独立构图；正式页默认采用左上角 40 磅微软雅黑主标题、16 磅正文和 1.2 倍行距。项目已有明确模板或专业制图要求时，优先遵循项目要求。

## 技术架构

### 八个执行阶段

[studio.py](scripts/studio.py) 依次执行 `brief → research → assets → plan → draft → critique → final → accept`。先确认任务与研究范围，再核对素材、规划页面、实渲初稿、提出修改、复渲成稿并验收。验收返回 `3` 表示仍待审图，不能据此交付正式稿。

### 设计工作分解：四个阶段，十二个步骤

下图按汇报设计任务展开，不是脚本命令清单。

向助手提供材料，说明向谁汇报、希望讲清什么。助手依次完成材料研判、汇报策划、设计制作与精排交付。点击下图可查看每一步的任务和阶段成果。

[![技术运行流程：理解材料、策划汇报、设计制作、精排交付，共十二步，区分本次改稿和长期迭代](assets/showcase/workflow.png)](assets/showcase/workflow.png)

**本次改稿**只处理当前文件。比如标注错位，就回到制作环节调整，再重新渲染查看。**长期迭代**则需要用户明确确认，才把可复用的经验写入规则。一次改稿不会自动改变后续项目的默认样式。

### 各环节如何实现

- **助手组织内容**：[技能入口](SKILL.md)规定任务范围。根据[内容核对规则](references/planning-content.md)区分现状和方案，按[素材计划](references/asset-plan.md)决定保留原图、补充图解或只用文字。
- **Python 构建对象**：[原生组件](references/component-lab.md)处理文字、数字与图形分组。按需调用[关系图形](scripts/relationship_shapes.py)、[剖切轴测](scripts/section_axon.py)和[地图取景](scripts/map_focus.py)。脚本不会推断真实坐标或工程尺寸。
- **PowerPoint 渲染与人工复核**：检查格式与读序，导出初稿，按[精排规则](references/polish-pass.md)检查图文、标注、遮挡及数据口径。修改后重新渲染并试改关键对象。

<details>
<summary>已有 PPTX，如何做单项检查？（不替代完整验收）</summary>

在技能根目录执行。替换为实际路径，每轮使用新的报告名和空预览目录。

```powershell
python scripts/check_pptx.py "项目/成稿.pptx"
python scripts/rhythm_check.py "项目/成稿.pptx" --out "项目/读序.json"
python scripts/render_preview.py "项目/初稿.pptx" --out "项目/初稿预览"
python scripts/render_preview.py "项目/成稿.pptx" --out "项目/预览"
python scripts/polish_check.py "项目/初稿预览" "项目/预览" --review "项目/复审.json" --out "项目/精排核对.json"
```

`check_pptx.py` 返回 0 只表示检查范围内无提示，1 表示需要修复，2 需阅读输出区分参数问题与人工复核项。查看 `render.json` 和实际页面，核对图例、遮挡及换行。`复审.json` 格式见[逐页核对说明](references/polish-pass.md)。这些命令不会从报告直接生成 PPTX。

</details>

<details>
<summary>可选：如何检索自备图库？</summary>

保留 `已分类来源清单.json` 及对应预览目录；编辑原页还需要对应分类 PPTX。离线网页不能代替清单。

```powershell
python scripts/layout_search.py --library "图库目录" --task 空间 --out "项目/空间候选.png"
python scripts/layout_search.py --library "图库目录" --type 三段内容页 --batch 2 --out "项目/分组候选.png"
python scripts/layout_search.py --library "图库目录" --pick DEMO-A:1 DEMO-B:2 --out "项目/入围.png"
```

将 `DEMO-A` 和 `DEMO-B` 替换为实际清单编号。按原始类型跨来源取样，每批最多 24 页。只查分类目录，不读完整版。盲测不启用图库。

</details>

## 常见问题

**安装后为什么没有自动运行？**

建议显式调用：在 Codex 中输入 `$zizippt-skill`，在 God Agent 中通过技能选择器选中它。若找不到，请检查技能目录下是否直接包含 `SKILL.md`，然后重启客户端再试。

**每个元素都能编辑吗？**

原生文字、线条、形状和分组可以修改。照片、扫描图和已有底图仍是图片。组合图形不是数据绑定图表，修改数字后要同步调整图形比例。

**没有桌面版 PowerPoint 能用吗？**

原生构建和预览导出是两个环节。随包导出器需要 Windows PowerShell 与桌面 PowerPoint COM，部分量宽功能依赖 Windows 字体。没有这些条件时无法完成相同的实渲验收。

**会自动调用生图服务或使用历史项目吗？**

默认独立构图，不需要历史项目或外部图库。调用生图服务前需要明确授权。只使用已有材料时，可在提示里说明“只用原稿、不联网、不生图、不查库”。

**能处理非公开材料吗？**

先确认所用助手、模型服务和运行环境符合所在单位的数据管理要求。本地脚本不代表整个会话离线。对外分享前，检查原图、备注、文件属性、隐藏对象和外部链接。
