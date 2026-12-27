import argparse, json
from pathlib import Path
from itertools import zip_longest
from PIL import Image, ImageDraw, ImageFont, ImageOps

TASKS = {'空间':['地图排版页','图文排版页','图文排版','逻辑关系图'], '比较':['两段内容页','两段内容','表格排版页','表格排版','表格页'], '流程':['时间轴&流程图','流程&时间轴','进度图&甘特图','递进流程页'], '数据':['数据图表页','图表排版页','数据展示页','数据图表'], '关系':['逻辑关系图','逻辑关系页','逻辑图表页','结构&组织架构图','组织结构&架构图','层次结构图'], '分组':['两段内容页','三段内容页','四段内容页','多段内容页','两段内容','三段内容','四段内容','多段内容'], '展示':['图文排版页','图文排版','一段内容页','产品介绍页']}
parser=argparse.ArgumentParser(description='按原分类跨来源轮取真实版式，不按旧正文搜索')
parser.add_argument('--library',type=Path,default=Path('构图草图库'))
mode=parser.add_mutually_exclusive_group(required=True)
mode.add_argument('--task',choices=TASKS)
mode.add_argument('--type',action='append')
mode.add_argument('--pick',nargs='+')
parser.add_argument('--batch',type=int,default=1)
parser.add_argument('--out',type=Path,required=True)
a=parser.parse_args()
lib=a.library.resolve(); sources=json.loads((lib/'已分类来源清单.json').read_text(encoding='utf-8-sig'))
sources={s['id']:s for s in sources if Path(s['source_path']).parent.name in ('按内容类型分类','页面类型分类') and '完整版' not in Path(s['source_path']).parts}
if a.pick:
    selected=[]
    for pick in a.pick:
        sid,page=pick.rsplit(':',1); n=int(page)
        if sid not in sources or not 1<=n<=sources[sid]['page_count']: parser.error('来源或页码不在清单内：'+pick)
        selected.append((sid,n))
else:
    if a.batch<1: parser.error('批次从 1 开始')
    names=TASKS[a.task] if a.task else a.type
    sets=[[(sid,i) for i in range(1,s['page_count']+1)] for sid,s in sources.items() if s['category'].strip() in names]
    pool=[item for row in zip_longest(*sets) for item in row if item]
    selected=pool[(a.batch-1)*24:a.batch*24]
    print('available:',len(pool),'batches:',(len(pool)+23)//24)
if not selected: parser.error('该批无候选，请检查分类或批次')
cols=min(len(selected),2 if a.pick else 4); width=660 if a.pick else 330; height=int((width-12)*9/16)+48
board=Image.new('RGB',(width*cols,height*((len(selected)+cols-1)//cols)),'#EBF2F8'); draw=ImageDraw.Draw(board)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',17 if a.pick else 14)
records=[]
for j,(sid,n) in enumerate(selected):
    s=sources[sid]; path=(lib/s['preview_dir']/f'{n:04}.jpg').resolve()
    if not path.is_relative_to(lib): parser.error('预览超出库目录')
    x=j%cols*width; y=j//cols*height
    with Image.open(path) as orig: im=ImageOps.contain(orig.convert('RGB'),(width-12,height-48))
    board.paste(im,(x+6,y+38));draw.text((x+7,y+7),f"{sid}:{n}  {s['year']} · {s['category'].strip()}",font=font,fill='#123B68')
    records.append({'pick':f'{sid}:{n}','source':s['source_path'],'page':n,'preview':str(path.relative_to(lib)),'available':Path(s['source_path']).is_file()})
a.out.parent.mkdir(parents=True,exist_ok=True);board.save(a.out,format='PNG');a.out.with_suffix('.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8');print('selected:',len(records))
