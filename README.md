# zizippt-skill V2.0 公开版

这是供助手手动调用的个人规划汇报技能，不是双击即可把文件转成PPT的程序。默认独立构图，原生路径无需版式库、历史项目或外部PPT插件。

## 使用

在技能选择器选中 `zizippt-skill`，附材料并说明听众。也可直接点名，例如：

- 用 zizippt-skill，将附件第四章做成向市政府汇报的可编辑PPT，保留图件和近远期口径。
- 用 zizippt-skill，整理这份工作进展给厅领导汇报；只用现有材料，不生图。
- 用 zizippt-skill，只修订第3页，另存副本并给我前后PNG。

若客户端不自动载入手动技能，请在输入框明确选择。默认交付PPTX、总览和逐页PNG；电子表格、对照图按需要提供。正式工作须检查正文、初稿实渲、独立精排、成稿复渲。专业示意图不是法定图件，图形组合不会自动随数据联动。

## 安装与换机

1. 完整解压正式 ZIP，保留 `zizippt-skill/SKILL.md`、`scripts/`、`references/` 与依赖文件的相对关系。将含 SKILL.md 的目录作为本地技能导入 God Agent；不要只传入口文档，也不要把 ZIP 当文件夹。已有同名版本时先备份并核对版本，勿并存两个同名副本。
2. 在新会话中手动选择。确认入口标记 V2.0 公开版。包中不含 Office、字体、模板库、项目素材或其他技能。
3. 本机验收环境为 Windows、Python 3.13、微软雅黑与桌面 PowerPoint。原生制作需要 `requirements.txt`。使用与助手相同的解释器，在解压后的技能目录运行 `python -m pip install -r requirements.txt`。如环境已有对应版本无需重复安装。按实际材料另备 PDF、Word、Excel 解析工具；例如 PyMuPDF、python-docx、openpyxl，普通组件不要求这些包。
4. 先用一页试稿验证字体、原生段落、图片比例、图形编辑与PNG。`scripts/render_preview.py` 需要 Windows PowerShell 和本地 PowerPoint COM；其他系统不能直接使用这个导出器。部分量宽及图库脚本使用 Windows 微软雅黑字体文件。没有相应环境时先说明限制，不能将其他渲染冒称为 PowerPoint 实渲。

## 项目验收命令

在技能目录执行；PPTX、报告和预览用项目路径，含空格的路径加引号。每次采用新的报告名和空预览目录。

```text
python scripts/check_pptx.py "项目/成稿.pptx"
python scripts/rhythm_check.py "项目/成稿.pptx" --out "项目/读序.json"
python scripts/render_preview.py "项目/成稿.pptx" --out "项目/预览"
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
