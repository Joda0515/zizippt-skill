"""Inspect named PowerPoint diagram shapes in slide coordinates (points)."""
import argparse
from collections import defaultdict
from itertools import combinations
import json
from math import hypot
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE as K
from evidence import KINDS


def objects(shapes,transform=(1,1,0,0)):
    sx,sy,tx,ty=transform
    for shape in shapes:
        x,y,w,h=shape.left,shape.top,shape.width,shape.height
        if None in (x,y,w,h):continue
        if shape.shape_type==K.GROUP:
            tr=shape._element.grpSpPr.xfrm
            if tr is None or not tr.chExt.cx or not tr.chExt.cy:continue
            mx,my=sx*w/tr.chExt.cx,sy*h/tr.chExt.cy
            yield from objects(shape.shapes,(mx,my,tx+sx*x-mx*tr.chOff.x,ty+sy*y-my*tr.chOff.y))
        elif shape.name.startswith('DG|'):
            yield shape,tuple(v/12700 for v in (tx+sx*x,ty+sy*y,tx+sx*(x+w),ty+sy*(y+h)))


def distance(point,box):
    x,y=point;l,t,r,b=box
    return hypot(max(0,l-x,x-r),max(0,t-y,y-b))


def crosses(a,b,box):
    lo,hi=0.,1.
    for i in range(2):
        delta=b[i]-a[i];start,end=box[i]+1,box[i+2]-1
        if not delta:
            if not start<a[i]<end:return False
        else:
            left,right=sorted(((start-a[i])/delta,(end-a[i])/delta))
            lo=max(lo,left);hi=min(hi,right)
    return lo<hi


def geometry(group,where,warn):
    nodes=group['node'];labels=group['label']
    for role in ('node','label'):
        for (o,a),(p,b) in combinations(group[role],2):
            dx,dy=[min(a[i+2],b[i+2])-max(a[i],b[i]) for i in (0,1)]
            if min(dx,dy)>(2 if role=='label' else 1):
                warn(f'{where} {o.name} 与 {p.name} 框相交 {dx:.1f}×{dy:.1f}pt，沿短边错开或核实有意叠放')
    for axis in (0,1):
        bands=defaultdict(list)
        for o,box in nodes:bands[round(box[1-axis]/2)].append((box,o.name))
        for band in bands.values():
            band.sort(key=lambda v:v[0][axis]);gaps=[(b[0][axis]-a[0][axis+2],b[1]) for a,b in zip(band,band[1:])]
            if len(gaps)>1 and min(gaps)[0]>=0 and max(gaps)[0]>max(12,2*min(gaps)[0]):
                warn(f'{where} {max(gaps)[1]} 前间距 {max(gaps)[0]:.1f}pt，最窄 {min(gaps)[0]:.1f}pt，核对分组和疏密')
    for edge,box in group['edge']:
        if edge.shape_type!=K.LINE:continue
        a=list(box[:2]);b=list(box[2:]);xf=edge._element.xpath('./p:spPr/a:xfrm')
        if xf:
            for i,flip in enumerate(('flipH','flipV')):
                if xf[0].get(flip) in ('1','true'):a[i],b[i]=b[i],a[i]
        arrow=bool(edge._element.xpath('./p:spPr/a:ln/*[self::a:headEnd or self::a:tailEnd][@type!="none"]'))
        baseline=edge.name.split('|')[1] in ('dumbbell','quadrant','waterfall') and not arrow
        for o,rect in nodes+([] if baseline else labels):
            if crosses(a,b,rect) and min(distance(a,rect),distance(b,rect))>0:
                warn(f'{where} {edge.name} 穿过 {o.name}，调整路径或移开标注')
        if nodes and arrow:
            for end,point in zip(('起','终'),(a,b)):
                if edge.name.startswith('DG|fishbone|'):
                    if end=='起' and a[1]==b[1]:continue
                    if any(other is not edge and r[1]==r[3] and distance(point,r)<1 for other,r in group['edge']):continue
                gap=min(distance(point,r) for _,r in nodes)
                if gap>12:warn(f'{where} {edge.name} {end}点距节点 {gap:.1f}pt，核对端口或折线转角')
        for o,r in labels:
            if not o.name.endswith('|edge:'+edge.name.split('|')[-1]):continue
            x,y=(r[0]+r[2])/2,(r[1]+r[3])/2
            dx,dy=b[0]-a[0],b[1]-a[1]
            k=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy or 1)))
            if distance((a[0]+dx*k,a[1]+dy*k),r)>12:warn(f'{where} {o.name} 标签远离对应线，移近连线')


def audit(deck,plan=None):
    errors=[];review=[];counts=[]
    for i,slide in enumerate(deck.slides,1):
        groups=defaultdict(lambda:defaultdict(list));small=[]
        for shape,box in objects(slide.shapes):
            parts=shape.name.split('|',3)
            if len(parts)!=4 or parts[2] not in ('node','label','edge','art'):
                errors.append(f'第{i}页标记错误 {shape.name}');continue
            _,kind,role,_=parts;groups[kind][role].append((shape,box))
            if min(box[:2])<-.5 or box[2]>deck.slide_width/12700+.5 or box[3]>deck.slide_height/12700+.5:
                review.append(f'第{i}页 {shape.name} 越界，回收轮廓或确认出血')
            if shape.has_text_frame and shape.text.strip():
                runs=[r for p in shape.text_frame.paragraphs for r in p.runs if r.font.size]
                if any(r.font.size.pt<11 for r in runs):small.append(shape.name)
                if runs and sum(max((r.font.size.pt for r in p.runs if r.font.size),default=0) for p in shape.text_frame.paragraphs)>box[3]-box[1]+1:
                    review.append(f'第{i}页 {shape.name} 字高可能超框，放大文本区并看实渲')
        if small:review.append(f'第{i}页 {small[0]} 等{len(small)}处小于11pt，核实图注可读性')
        if plan:
            expected=plan[i-1]['diagram']
            if expected in KINDS and expected not in groups:errors.append(f'第{i}页缺计划图解 DG|{expected}|，检查组件或修订计划')
        counts.append({k:sum(map(len,v.values())) for k,v in groups.items()})
        for kind,group in groups.items():geometry(group,f'第{i}页 {kind}',review.append)
    return dict(errors=errors,review=review,objects=counts)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('deck')
    result=audit(Presentation(parser.parse_args().deck))
    print(json.dumps(result,ensure_ascii=False,indent=2))
    raise SystemExit(1 if result['errors'] else 2 if result['review'] else 0)
