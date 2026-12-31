"""Reconcile planned evidence with slide objects and surface visual review questions."""
from io import BytesIO
from pathlib import Path
import json
import re
import unicodedata
from PIL import Image, ImageOps, ImageChops, ImageStat
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE as K
from rhythm_check import walk
from evidence import notes


def norm(value):
    return re.sub(r'\s+|(?<=\d),(?=\d{3}(?:\D|$))','',unicodedata.normalize('NFKC',value)).casefold()


def contains(token,value):
    key=norm(token)
    before=r'(?<![\d.])' if key[0].isdigit() else ''
    after=r'(?!\d|\.\d)' if key[-1].isdigit() else ''
    return bool(re.search(before+re.escape(key)+after,norm(value)))


def plan_check(row):
    where=f"第{row['page']}页"
    items=row.get('proof')
    if not items:
        if items is None:return
        raise ValueError(where+' proof 为空')
    if not isinstance(items,list):raise ValueError(where+' proof 应为数组')
    for item in items:
        notes(item,'purpose',where)
        if item.get('source') not in row['sources']:raise ValueError(where+' proof.source 未关联本页来源')
        key=item.get('text')
        if not isinstance(key,str) or len(norm(key))<2 or norm(key)==norm(row['anchor']):
            raise ValueError(where+' proof.text 要写正文中可核对的短语或数值，不能只重复标题锚点')


def thumbnail(blob):
    try:
        with Image.open(BytesIO(blob)) as pic:
            if min(pic.size)<100:return None
            return ImageOps.exif_transpose(pic).convert('RGB').resize((40,30),Image.Resampling.BILINEAR)
    except OSError:return None


def similar(a,b):
    if a is None or b is None:return False
    for box in [(0,0,40,30),(15,4,38,27),(2,4,25,27)]:
        part=a.crop(box)
        if max(ImageStat.Stat(part).stddev)<20:continue
        if max(ImageStat.Stat(ImageChops.difference(part,b.crop(box))).mean)<7:return True
    return False


def body_text(shapes,deck,transform=(1,1,0,0)):
    sx,sy,tx,ty=transform
    for o in shapes:
        if o.name.startswith(('主标题','页脚','封面标题','来源','资料来源')):continue
        if o._element.xpath('./*/p:cNvPr[@hidden="1" or @hidden="true"]'):continue
        if o._element.xpath('./p:nvSpPr/p:nvPr/p:ph[@type="title" or @type="ctrTitle" or @type="ftr"]'):continue
        x,y,w,h=o.left,o.top,o.width,o.height
        if None in (x,y,w,h):continue
        left,top=tx+sx*x,ty+sy*y
        if left>=deck.slide_width or top>=deck.slide_height or left+sx*w<=0 or top+sy*h<=0:continue
        if o.shape_type==K.GROUP:
            tr=o._element.grpSpPr.xfrm
            if tr is None or not tr.chExt.cx or not tr.chExt.cy:continue
            mx,my=sx*w/tr.chExt.cx,sy*h/tr.chExt.cy
            yield from body_text(o.shapes,deck,(mx,my,left-mx*tr.chOff.x,top-my*tr.chOff.y))
        elif o.has_table:
            for cell in o.table.iter_cells():yield cell.text
        elif o.has_text_frame and o.text.strip():yield o.text


def inspect(deck,plan):
    prior=[];pages=[];review=[];errors=[];trials=[]
    if len(plan)!=len(deck.slides):raise ValueError('图文复核页数不一致')
    for n,(sl,row) in enumerate(zip(deck.slides,plan),1):
        obs=list(walk(sl.shapes));texts=list(body_text(sl.shapes,deck));seen=[];hits=[];issues=[]
        for item in row.get('proof',[]):
            matches=[t for t in texts if contains(item['text'],t)]
            if not matches:errors.append(f"第{n}页正文缺少 {item['source']} 的计划证据 {item['text']}，核对口径或返回 plan 修订")
            else:hits.append(dict(item,actual=matches[0][:120]))
        if not row.get('proof'):
            issues.append('未登记正文证据，核对原文及图中实际落点，记录可在本页核实的材料')
        pictures=[o for o in obs if o.shape_type==K.PICTURE]
        for o in pictures:
            if o.width*o.height<deck.slide_width*deck.slide_height*.055:continue
            thumb=thumbnail(o.image.blob)
            for old,img in prior:
                if old!=n and similar(img,thumb):seen.append(old)
            prior.append((n,thumb))
        if seen:
            issues.append(f'疑似复用第{min(seen)}页现场图。对照实渲，说明新增信息、标注或比较价值')
        if row.get('relation')=='空间' and pictures:
            marks=[o for o in obs if o.shape_type in (K.LINE,K.FREEFORM) or o._element.xpath('.//a:custGeom')]
            if not marks:
                issues.append('空间页未发现原生引线或轮廓。查原图能否辨认所述对象，说明不可定位部分或用同证据试排关系示意')
                if seen:trials.append(n)
        if len(pictures)>1 and len(texts)<=len(pictures)+1:
            issues.append('照片为主且说明较少，逐图核对是否各自提供了不同证据')
        review.extend(f'第{n}页 {msg}' for msg in issues)
        pages.append(dict(page=n,matched=hits,images=len(pictures),reuse=sorted(set(seen)),issues=issues))
    return dict(pages=pages,review=review,errors=errors,trial=trials)


def document(path,plan):
    return inspect(Presentation(path),plan)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project',type=Path)
    root=parser.parse_args().project
    plan=json.loads((root/'plan.json').read_text(encoding='utf-8-sig'))
    for row in plan:plan_check(row)
    report=document(root/'final.pptx',plan)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    raise SystemExit(1 if report['errors'] else 0)
