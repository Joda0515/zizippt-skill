"""Optional editable facets for a single display metric (points)."""
from pptx.util import Pt
from pptx.enum.text import MSO_ANCHOR
from visual_components import text, _el, _line
from relationship_shapes import contour, lens


def prism(sl, center, width, height, fraction, label, value):
    if not 0 <= fraction <= 1 or width <= 0 or height <= 0:
        raise ValueError('核对尺寸与液位比例')
    x,y=center;w=width/2;start=len(sl.shapes);h=height*fraction
    def diamond(z,r):return [(x-r,z),(x,z-r*.46),(x+r,z),(x,z+r*.46)]
    def face(points,colors,alphas,name,angle=0):
        sh=contour(sl,[('L' if i else 'M',*pt) for i,pt in enumerate(points)],colors,name,angle)
        for c,v in zip(sh._element.xpath('.//a:gs/a:srgbClr'),alphas):c.append(_el('alpha',val=v*1000))
        return sh
    def panes(z,r,high,colors,alpha,name):
        l,_,right,f=diamond(z,r)
        for a,b in [(l,f),(f,right)]:face([a,b,(b[0],b[1]-high),(a[0],a[1]-high)],colors,alpha,name)
    W='FFFFFF';m='498DDB';d='134E9A';pale='A1DBFE'
    sh=lens(sl,(x+w*.21,y+w*.13),(w*1.7,w*.8),('B4CDDF','ECF7FF'),'接触阴影')
    sh._element.spPr.xpath('./a:effectLst')[0].append(_el('softEdge',rad=int(Pt(w*.32))))
    panes(y+w*.19,w*1.32,w*.19,(d,pale,d,pale),(60,95,65,90),'底座')
    face(diamond(y,w*1.32),(pale,W,m),(90,100,68),'顶板',35)
    panes(y,w,height,(m,pale,m),(38,24,42),'背面')
    if h:
        panes(y,w,h,(m,d,m),(96,95,90),'液位')
        face(diamond(y-h,w),(pale,m,pale),(90,95,87),'液面',50)
    panes(y,w,height,(d,W,pale,W,d),(23,27,6,20,23),'反射')
    top=diamond(y-height,w);face(top,(m,W,pale),(60,70,78),'折射顶面',20)
    for a,b in zip(top,top[1:]+top[:1]):_line(sl,*a,*b,W,.65).shadow.inherit=False
    for dx in [-w,w,0]:
        yy=y+(0 if dx else w*.46);_line(sl,x+dx,yy,x+dx,yy-height,W if not dx else '82B4D9',.7).shadow.inherit=False
    for v,z,sz in [(label,y-height-w*.46-22,15),(value,y-h,18)]:
        o=text(sl,(x-w*1.35,z-15,w*2.7,30),v,sz,'123B68',True,'指标',True);o.text_frame.vertical_anchor=MSO_ANCHOR.MIDDLE
    group=sl.shapes.add_group_shape(list(sl.shapes)[start:]);group.name='分面指标·'+label;return group
