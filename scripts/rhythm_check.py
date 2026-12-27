"""Read-only storyboard inventory. Warnings require visual review."""
import argparse,json
from pathlib import Path
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE as K


def walk(items):
    for o in items:
        if o.shape_type==K.GROUP:yield from walk(o.shapes)
        else:yield o


def inspect(file):
    prs=Presentation(file);pages=[];prev=None;origin=None;warnings=[]
    for i,slide in enumerate(prs.slides,1):
        shapes=list(walk(slide.shapes));labels=[o for o in shapes if o.has_text_frame and o.text.strip()]
        cover=any(o.name.startswith('封面标题·') for o in labels)
        titles=[o for o in labels if o.name.startswith(('主标题·','封面标题·'))]
        pictures=[o for o in slide.shapes if o.shape_type==K.PICTURE]
        pics=[o for o in pictures if not o.name.startswith('实景背景·')]
        main=max(pics,key=lambda o:o.width*o.height,default=None)
        area=main.width*main.height/(prs.slide_width*prs.slide_height) if main is not None else 0
        pos='无'
        if main is not None:
            x=(main.left+main.width/2)/prs.slide_width;pos='左' if x<.4 else '右' if x>.6 else '中'
        tables=sum(o.has_table for o in shapes);charts=sum(o.has_chart for o in shapes)
        tablechars=sum(len(c.text.strip()) for o in shapes if o.has_table for r in o.table.rows for c in r.cells)
        row=dict(page=i,title=''.join(o.text for o in titles),lead=''.join(o.text for o in labels if o.name.startswith('导语·')),characters=sum(len(o.text.strip()) for o in labels if not o.name.startswith('页脚·'))+tablechars,tables=tables,charts=charts,main_picture=pos,area_percent=round(100*area,1))
        row['scene_backgrounds']=[o.name for o in pictures if o.name.startswith('实景背景·')]
        if not cover:
            if not row['title'] or not row['lead']:warnings.append(f'{i}：复核标题或导语角色')
            if titles and titles[0].shape_id in [o.shape_id for o in slide.shapes]:
                point=(titles[0].left.pt,titles[0].top.pt)
                if origin is None:origin=point
                elif max(abs(a-b) for a,b in zip(point,origin))>1:warnings.append(f'{i}：标题起点变化')
            if area>4/7:warnings.append(f'{i}：单图超过4/7，区分背景与主图')
            if prev and ((tables and prev['tables']) or (area>.2 and prev['area_percent']>20 and pos==prev['main_picture'])):warnings.append(f'{i-1}—{i}：相邻表格或主图同侧，核对是否用于比较')
        prev=None if cover else row;pages.append(row)
    return {'pages':pages,'review':warnings}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('pptx',type=Path);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    if a.out.suffix.lower()!='.json' or a.out.exists():ap.error('请指定新的 JSON 文件')
    data=inspect(a.pptx);a.out.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8');print(len(data['pages']),data['review'])