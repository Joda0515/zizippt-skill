# zizippt-skill V3.0 RC3

这是供助手手动调用的个人规划汇报技能，不是双击即可把文件转成PPT的程序。默认独立构图，原生路径无需版式库、历史项目或外部PPT插件。

## V3.0 候选版：先看图，再判断是否完成

RC3 增加[实际备选页检查](references/second-look.md)。当整套缺原图、改动集中在文字等风险同时出现时，核查会暂停，要求对代表页实际运行另一次设计比较。不会仅凭作者填了“通过”就结束。

直接点名后让助手执行[项目流程](references/studio.md)。助手准备记录，用户不必写 JSON。新增素材逐页核对、原生工艺组件、匿名质量标尺、分阶段实渲、结构对比和复审回执。只看图片像素不能证明精排；工具也不能代替审美判断。候选版不会修改其他客户端设置或自动拦截未调用它的任务。

公开版只带虚构标尺，不带项目原图。换机请勿遗漏 `references/benchmarks/`。在新版验证完成前保留旧版本备份。

- 材料缺少关键证据或真实图件时，默认主动查公开来源并核对原文。指定“只用原稿”“不联网”、保密或只改格式时不查；不对外发送非公开材料。公开检索不等于授权付费生成图片。
- 先定读序，再定视觉主体。适合承载信息的实景可全幅；普通页根据数据、政策和图件的关系做第二轮精排，不依赖旧项目。
- 初稿和成稿分别实渲，逐页复核。`polish_check.py` 核对记录与实际变化，不给审美打分。无实渲条件时明确交付待核稿。

## 使用

在技能选择器选中 `zizippt-skill`，附材料并说明听众。也可直接点名，例如：

- 用 zizippt-skill，将附件第四章做成向市政府汇报的可编辑PPT，保留图件和近远期口径。
- 用 zizippt-skill，整理这份工作进展给厅领导汇报；只用现有材料，不生图。
- 用 zizippt-skill，只修订第3页，另存副本并给我前后PNG。

若客户端不自动载入手动技能，请在输入框明确选择。默认交付PPTX、总览和逐页PNG；电子表格、对照图按需要提供。正式工作须检查正文、初稿实渲、独立精排、成稿复渲。专业示意图不是法定图件，图形组合不会自动随数据联动。

## 安装与换机

1. 完整解压正式 ZIP，保留 `zizippt-skill/SKILL.md`、`scripts/`、`references/` 与依赖文件的相对关系。将含 SKILL.md 的目录作为本地技能导入 God Agent；不要只传入口文档，也不要把 ZIP 当文件夹。已有同名版本时先备份并核对版本，勿并存两个同名副本。
2. 在新会话中手动选择。确认入口标记 V3.0 RC3。包中不含 Office、字体、模板库、项目素材或其他技能。
3. 本机验收环境为 Windows、Python 3.13、微软雅黑与桌面 PowerPoint。原生制作需要 `requirements.txt`。使用与助手相同的解释器，在解压后的技能目录运行 `python -m pip install -r requirements.txt`。如环境已有对应版本无需重复安装。按实际材料另备 PDF、Word、Excel 解析工具；例如 PyMuPDF、python-docx、openpyxl，普通组件不要求这些包。
4. 先用一页试稿验证字体、原生段落、图片比例、图形编辑与PNG。`scripts/render_preview.py` 需要 Windows PowerShell 和本地 PowerPoint COM；其他系统不能直接使用这个导出器。部分量宽及图库脚本使用 Windows 微软雅黑字体文件。没有相应环境时先说明限制，不能将其他渲染冒称为 PowerPoint 实渲。

## 单项排查命令（不等于完成项目验收）

在技能目录执行；PPTX、报告和预览用项目路径，含空格的路径加引号。每次采用新的报告名和空预览目录。

```text
python scripts/check_pptx.py "项目/成稿.pptx"
python scripts/rhythm_check.py "项目/成稿.pptx" --out "项目/读序.json"
python scripts/render_preview.py "项目/初稿.pptx" --out "项目/初稿预览"
python scripts/render_preview.py "项目/成稿.pptx" --out "项目/预览"
python scripts/polish_check.py "项目/初稿预览" "项目/预览" --review "项目/复审.json" --out "项目/精排核对.json"
```

返回值及人工复审要求见 `SKILL.md`。素材计划见 `references/asset-plan.md`，原生绘图接口见 `references/component-lab.md`。

## 可选图库

外部图库需保留 `已分类来源清单.json` 和对应预览目录；离线网页不能代替清单，编辑原页还需要对应分类PPTX。示例：

```text
python scripts/layout_search.py --library "图库目录" --task 空间 --out "项目/空间候选.png"
python scripts/layout_search.py --library "图库目录" --type 三段内容页 --batch 2 --out "项目/分组候选.png"
# DEMO-A 和 DEMO-B 为占位符，按实际图库清单替换。
python scripts/layout_search.py --library "图库目录" --pick DEMO-A:1 DEMO-B:2 --out "项目/入围.png"
```

按原始类型、跨来源取样，每批最多24页。只看按内容类型分类或页面类型分类目录，不读完整版。用户指定盲测时不启用。图库不可用仍可自主设计。
