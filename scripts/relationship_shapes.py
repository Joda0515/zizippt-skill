"""Native, editable relationship geometry. Coordinates in PowerPoint points."""
from math import radians,cos,sin,tan,ceil
from pptx.util import Pt
from pptx.enum.shapes import MSO_SHAPE as K
from visual_components import _el,_paint,field


def contour(sl,commands,colors,name,angle=45):
    """Closed absolute M,L,C path. Keep the control polygon in the shape bounds."""
    xs=[v for c in commands for v in c[1::2]];ys=[v for c in commands for v in c[2::2]]
    x,y=min(xs),min(ys);w,h=max(xs)-x,max(ys)-y
    if w<=0 or h<=0 or commands[0][0]!='M':raise ValueError('需给出有面积的闭合轮廓')
    sh=field(sl,(x,y,w,h),colors,angle,name=name);pr=sh._element.spPr
    geom=_el('custGeom')
    for tag in ('avLst','gdLst','ahLst','cxnLst'):geom.append(_el(tag))
    geom.append(_el('rect',l='l',t='t',r='r',b='b'));paths=_el('pathLst');geom.append(paths)
    path=_el('path',w=round(w*1000),h=round(h*1000));paths.append(path)
    for op,*pts in commands:
        if len(pts)!={'M':2,'L':2,'C':6}[op]:raise ValueError('路径控制点数量错误')
        cmd=_el({'M':'moveTo','L':'lnTo','C':'cubicBezTo'}[op]);path.append(cmd)
        for a,b in zip(pts[::2],pts[1::2]):cmd.append(_el('pt',x=round((a-x)*1000),y=round((b-y)*1000)))
    path.append(_el('close'));pr.replace(pr.xpath('./a:prstGeom')[0],geom);return sh


def ribbon(sl,start,end,thickness,colors,name='联系带',bend=.46):
    x,y=start;u,v=end;d=thickness/2;k=(u-x)*bend
    if u<=x or d<=0:raise ValueError('联系带需由左至右，厚度为正')
    return contour(sl,[('M',x,y-d),('C',x+k,y-d,u-k,v-d,u,v-d),('L',u,v+d),('C',u-k,v+d,x+k,y+d,x,y+d)],colors,name,0)


def arc_band(sl,center,radii,inner,span,colors,name='环段'):
    cx,cy=center;rx,ry=radii;start,end=map(radians,span)
    if not (0<inner<1 and 0<abs(span[1]-span[0])<=360):raise ValueError('核对内径比例和角度')
    n=ceil(abs(span[1]-span[0])/90);cmd=[]
    for a,b,f,op in [(start,end,1,'M'),(end,start,inner,'L')]:
        def pt(t,k=0):return (cx+rx*f*(cos(t)-k*sin(t)),cy+ry*f*(sin(t)+k*cos(t)))
        cmd.append((op,*pt(a)));step=(b-a)/n;k=4/3*tan(step/4)
        for j in range(n):
            t=a+j*step;cmd.append(('C',*pt(t,k),*pt(t+step,-k),*pt(t+step)))
    return contour(sl,cmd,colors,name)


def lens(sl,center,radii,colors,name='核心'):
    x,y=center;a,b=radii;sh=sl.shapes.add_shape(K.OVAL,*map(Pt,(x-a,y-b,2*a,2*b)));sh.name=name
    return _paint(sh,colors,65)


def layer(sl,box,depth,colors,side,name='层'):
    x,y,w,h=box;a=w/2;b=h/2;k=.552285
    wall=contour(sl,[('M',x,y+b),('L',x,y+b+depth),('C',x,y+b+depth+k*b,x+a-k*a,y+h+depth,x+a,y+h+depth),('C',x+a+k*a,y+h+depth,x+w,y+b+depth+k*b,x+w,y+b+depth),('L',x+w,y+b)],side,name+'·侧面',0)
    return wall,lens(sl,(x+a,y+b),(a,b),colors,name+'·顶面')
