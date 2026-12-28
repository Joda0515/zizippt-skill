# 普通页工艺接口与实渲标尺

先按 `style.md`、`design-craft.md` 确认读序与证据，再选用局部工艺。下列案例仅示范阅读任务，不是可套用的政策、统计资料或固定模板。所有地名、条件、数据和空间均虚构。JPEG 是 PowerPoint 实渲的查阅缩图，不得用于铺底、代替可编辑对象或充当规划资料。

## 选取相近任务看细节

| 标尺 | 首先读什么 | 复核点 |
|---|---|---|
| [01](benchmarks/01.jpg) | 数字先读：规划、已开放与未开放 | 单位同基线，口径就近；下方按里程等比，不把总量再计一次。 |
| [02](benchmarks/02.jpg) | 政策先读：条款中的生效条件 | 引文只强调关键条件；图题、门洞、虚线说明共同跨界。 |
| [03](benchmarks/03.jpg) | 剖切轴测：雨水从哪里走 | 步道、绿带、车道的引线端点要穿过遮挡检查，形态图不代替施工图。 |
| [04](benchmarks/04.jpg) | 总分：哪些点可先做 | 分类互斥，处数加总为总数；弧段按值生成，间隔只为辨识。 |
| [05](benchmarks/05.jpg) | 表格：逐段核账 | 原生表格保留单位与零值，表下注明计列边界。 |
| [06](benchmarks/06.jpg) | 季度分布：哪季增量集中 | 原生图表可编辑数据，单季与全年不是同一口径。 |
| [07](benchmarks/07.jpg) | 路径：哪里不能再走 | 主图编号对应右侧解释，线型与颜色同时区分状态。 |
| [08](benchmarks/08.jpg) | 固定总宽：哪一带让出空间 | 同一尺度、同一顺序，逐项宽度之和不变。 |
| [09](benchmarks/09.jpg) | 顺序：每步凭什么进入下一步 | 区分当前进度与未来条件，等距不编码时长。 |
| [10](benchmarks/10.jpg) | 反馈：何时退回、何时退出 | 仅复核不合格时循环，合格另列出口。 |
| [11](benchmarks/11.jpg) | 前后对照：挪动哪个对象 | 同方向、同范围、同建筑轮廓，只改变相关要素。 |
| [12](benchmarks/12.jpg) | 审议：批哪部分、哪些保留 | 主次由决策范围决定，不用区域面积表示数量。 |

## 接口

将技能 `scripts` 目录放入 Python 模块搜索路径。依赖现有 Pillow、python-pptx 与 `visual_components.py`。`sl` 为幻灯片，`box=(左,上,宽,高)`，单位 pt；颜色为六位 RGB 字符串，不带 `#`。示例画幅 960 × 540 pt。每段均应按实际字数重排，函数不负责自动换版或核对数据。

- `local_color(source, region)`：传路径或 Pillow 图像；按 EXIF 方向校正后，在归一化 `(左,上,右,下)` 内取 alpha ≥ 128 像素的通道中位数。空取样报错。只在文字预留区邻近的连续环境色取样，不自动拿它作文字色，不覆盖图例或改变专业色义。
- `fade(source, edge='left', start=0, end=.35)`：从 `left/right/top/bottom` 指定边向内按宽或高比例计算。起点前透明，终点后保持原始透明度，中间平滑过渡。返回独立 RGBA 图，不改原文件。只对可柔化的实景边缘使用，主体、红线与标注不可被消隐；换图后重取色、重做渐隐。Alpha 烘焙在 PNG 中，并非 PPT 原生渐隐控件。
- `gradient_number(sl, box, label, value, unit, scope, size=44, unit_size=21, colors=('287ABA','123B68'))`：返回原生组；名称、数值和口径各为单行框，数字与单位在同段不同 run，只有数字使用两色渐变。高度至少 `49 + 1.35 * size`；长单位、限定词和统计期必须实渲检查宽度。并列组保持字级和纵坐标一致。
- `with plate(sl, box, title, caption, pad=12, opacity=.13) as inner:` 返回可放图的内框。先画背景，再让白底容器跨过分界。上下单行图题和图注随本段新增形状整体组合；图例在 `inner` 内排。仅在块内向当前页追加同一图件的图元，不插入其他组，不嵌入不支持组合的图表或表格。`opacity=0` 关闭阴影。
- `image_set(sl, boxes, files, border=3, opacity=.13)`：传等长的图框列表与本地图片路径列表。图片按原始像素宽高比居中完整放入，按列表顺序由后向前叠放，白边和投影在独立衬纸上。返回可解组、可换图的原生组；输入先校正方向，不能把透明渐隐图叠在白衬纸上期待透出背景。图间互挡与跨界位置由调用者决定。
- `texture(sl, box, paths, color='E5F0FA', width=.65)`：每条路径含至少两个归一化 `(u,v)` 点。返回可编辑开放折线组。根据主题另给路径，在空白边角使用；与真实线位易混时取消。

## 最小验证：不需要照片

在空测试目录运行，`PYTHONPATH` 指向技能的 `scripts`。以下仅以合成色块检验局部取色、透明通道、可替换图组和原生文字，不代表实景效果。

```python
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.util import Pt
from visual_components import field, foreground
from craft import local_color, fade, gradient_number, plate, image_set, texture

im = Image.new('RGBA',(400,200),'#E5F0FA')
ImageDraw.Draw(im).rectangle((200,0,399,199),fill=(30,80,130,180))
assert local_color(im,(0,0,.45,1)) == 'E5F0FA'
masked = fade(im,'left',0,.4)
assert masked.getpixel((0,20))[3] == 0 and masked.getpixel((399,20))[3] == 180
im.save('blocks.png'); masked.save('edge.png')
p = Presentation(); p.slide_width = Pt(960); p.slide_height = Pt(540)
s = p.slides.add_slide(p.slide_layouts[6])
field(s,(0,0,960,250),('E5F0FA','FFFFFF'))
foreground(s,(540,10,360,180),'edge.png')
gradient_number(s,(40,40,360,155),'模拟开放长度','2.8','公里','示例年度末，虚构数据')
texture(s,(430,35,80,60),[[(0,1),(.4,.2),(1,.7)],[(0,.8),(.4,0),(1,.5)]])
with plate(s,(40,215,400,275),'图组验证','合成色块，非实景') as (x,y,w,h):
    image_set(s,[(x,y,w*.68,h),(x+w*.63,y+h*.35,w*.37,h*.6)],['blocks.png']*2)
p.save('craft-test.pptx')
```

在装有桌面 PowerPoint 的 Windows 上运行 `python <技能目录>/scripts/render_preview.py craft-test.pptx --out preview-new`，输出目录须为空。核对数值与单位是否共基线、透明边是否透底、阴影是否仅托图、原生组能否独立移动。`render.json` 只检查外层文字，不能代替检查组内口径、遮挡、图例和引线端点。真实项目需在实际背景上重新判断对比度与信息完整性。
