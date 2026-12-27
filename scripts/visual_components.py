"""Editable PowerPoint component experiments. Coordinates and font sizes in points."""
from math import cos, sin, radians
from pathlib import Path
from PIL import Image, ImageFont
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE as S, MSO_CONNECTOR as C
from pptx.enum.text import MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Pt

BLUE='15559A'; DEEP='123B68'; LIGHT='E5F0FA'; PAPER='F5F9FD'; LINE='C3D6E8'; INK='203247'; WHITE='FFFFFF'; MUTED='495F77'; RED='BF3553'


def _el(tag, **attrs):
    node=OxmlElement('a:'+tag)
    for k,v in attrs.items(): node.set(k,str(v))
    return node


def _run(p, value, size, color, bold):
    r=p.add_run(); r.text=value; r.font.name='Microsoft YaHei'; r.font.size=Pt(size)
    r.font.bold=bold; r.font.color.rgb=RGBColor.from_string(color)
    r._r.get_or_add_rPr().append(_el('ea',typeface='Microsoft YaHei'))


def text(sl, box, value, size=16, color=INK, bold=False, role='正文', center=False):
    s=sl.shapes.add_textbox(*map(Pt,box)); s.name=role+'·'+value[:20]
    f=s.text_frame; f.auto_size=MSO_AUTO_SIZE.NONE; f.margin_left=f.margin_top=f.margin_right=f.margin_bottom=0
    f.word_wrap=role in ('正文','导语'); p=f.paragraphs[0]; p.space_before=p.space_after=Pt(0)
    p.alignment=PP_ALIGN.JUSTIFY if f.word_wrap else PP_ALIGN.CENTER if center else PP_ALIGN.LEFT
    if f.word_wrap:
        p.line_spacing=1.2
        p._p.get_or_add_pPr().set('hangingPunct','0')
    _run(p,value,size,color,bold);return s


def _paint(s, colors, angle=90):
    s.line.fill.background(); s.fill.solid(); s.fill.fore_color.rgb=RGBColor.from_string(colors[0]); pr=s._element.spPr
    if len(colors)>1:
        g=_el('gradFill',rotWithShape=1); stops=_el('gsLst');g.append(stops)
        for i,c in enumerate(colors):
            stop=_el('gs',pos=round(100000*i/(len(colors)-1)));stop.append(_el('srgbClr',val=c));stops.append(stop)
        g.append(_el('lin',ang=round(angle%360*60000),scaled=0));pr.replace(pr.xpath('./a:solidFill')[0],g)
    pr.append(_el('effectLst'));return s


def field(sl,box,colors,angle=90,radius=0,name='色层'):
    s=sl.shapes.add_shape(S.ROUNDED_RECTANGLE if radius else S.RECTANGLE,*map(Pt,box));s.name=name
    if radius:s.adjustments[0]=min(.5,radius/min(box[2:]))
    return _paint(s,colors,angle)


def _polygon(sl,points,colors,name):
    pts=[(round(x*10),round(y*10)) for x,y in points];fb=sl.shapes.build_freeform(*pts[0],scale=Pt(.1));fb.add_line_segments(pts[1:],close=True)
    s=fb.convert_to_shape();s.name=name;return _paint(s,colors,45)


def _line(sl,x,y,x2,y2,color=LINE,width=1):
    s=sl.shapes.add_connector(C.STRAIGHT,*map(Pt,(x,y,x2,y2)));s.line.color.rgb=RGBColor.from_string(color);s.line.width=Pt(width);return s


def background(sl,box,angle=90,focus=None,spread=.56):
    x,y,w,h=box;field(sl,box,('FFFFFF',PAPER,LIGHT),angle,name='页面底色')
    if focus is not None:
        cx=x+w*focus; half=min(w*spread/2,cx-x,x+w-cx)
        if half<=0:raise ValueError('分区焦点必须位于画幅内部')
        _polygon(sl,[(cx-half,y),(cx+half,y),(cx,y+h)],(WHITE,'D0E4F4'),'放射分区')
        for xx in (cx-half,cx+half):_line(sl,xx,y,cx,y+h,WHITE,1.5)


def overlap(sl,box,ratios=(2,1),depth=.17,gap=16):
    x,y,w,h=box
    if not ratios or min(ratios)<=0 or not 0<depth<.5:raise ValueError('需要正栏宽和适度跨界')
    free=w-gap*(len(ratios)-1); result=[]
    for i,weight in enumerate(ratios):
        cw=free*weight/sum(ratios); panel=field(sl,(x,y-h*depth,cw,h),(LIGHT if weight==max(ratios) else PAPER,WHITE,WHITE),radius=9,name=f'跨界面板{i+1}')
        shadow=_el('outerShdw',blurRad=int(Pt(8)),dist=int(Pt(3)),dir=5400000,rotWithShape=0);c=_el('srgbClr',val=DEEP);c.append(_el('alpha',val=12000));shadow.append(c);panel._element.spPr.xpath('./a:effectLst')[0].append(shadow)
        result.append((x+16,y-h*depth+14,cw-32,h-28));x+=cw+gap
    return result


def metric(sl,box,label,number,unit,size=34,ratio=.65,on_dark=False):
    x,y,w,h=box;unit_size=max(14,round(size*ratio));font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',round(size*2))
    need=font.getlength(number)/2+ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',unit_size*2).getlength(' '+unit)/2
    if need>w-2 or h<25+size*1.3:raise ValueError('指标区容量不足：'+label)
    text(sl,(x,y,w,24),label,16,WHITE if on_dark else MUTED,True,'指标名')
    s=text(sl,(x,y+25,w,h-25),number,size,WHITE if on_dark else BLUE,True,'数字');_run(s.text_frame.paragraphs[0],' '+unit,unit_size,WHITE if on_dark else BLUE,True)


def cycle(sl,center,r,labels,hub,thickness=.35):
    cx,cy=center;n=len(labels)
    if not 3<=n<=6 or not .25<=thickness<=.5:raise ValueError('环图只测试3至6段，厚度比例0.25至0.5')
    def point(a,rad):return cx+cos(radians(a))*rad,cy+sin(radians(a))*rad
    inner=r*(1-thickness);mid=(r+inner)/2
    for i,label in enumerate(labels):
        angle=-90+360*i/n; a=angle-180/n;b=angle+180/n; tip=7
        pts=[point(a+2+j*(b-a-tip-2)/36,r) for j in range(37)]+[point(b-1,mid)]+[point(b-tip-j*(b-a-tip-2)/36,inner) for j in range(37)]+[point(a+tip,mid)]
        _polygon(sl,pts,(BLUE,DEEP) if i%2==0 else ('347DAE','205A8E'),f'环节{i+1}·{label}')
        x,y=point(angle,mid); text(sl,(x-42,y-11,84,24),label,16,WHITE,True,'节点',True)
    for j,t in enumerate(hub):text(sl,(cx-inner,cy-12+(j-(len(hub)-1)/2)*26,inner*2,25),t,17,BLUE if j==0 else INK,True,'环心',True)


def flow(sl,box,items,stagger=36):
    x,y,w,h=box;n=len(items);gap=18
    if not 2<=n<=5: raise ValueError('节点过多，改用分段表达')
    weight=[1+min(.4,len(t)/100) for _,t in items]; free=w-(n-1)*gap;bottom=y+h
    for j,(label,t) in enumerate(items):
        cw=free*weight[j]/sum(weight);yy=y+stagger*(j%2); width=int((cw-22)/16)*16+1
        if width<max(16,(len(label)+2)*18) or bottom-yy<69 or len(t)>int(width/16)*int((bottom-yy-44)/25):raise ValueError('流程说明过长或区域过窄：'+label)
        line_count=max(1,(len(t)+int(width/16)-1)//int(width/16))
        _line(sl,x+5,yy+11,x+5,min(bottom,yy+40+line_count*25),'8BB1D2',1.3)
        _paint(sl.shapes.add_shape(S.OVAL,*map(Pt,(x,yy+6,10,10))),(BLUE,))
        text(sl,(x+19,yy,width,27),f'{j+1:02}  {label}',18,BLUE,True,'步骤')
        text(sl,(x+19,yy+36,width,bottom-yy-36),t);x+=cw+gap


def foreground(sl,box,file,align=.5):
    x,y,w,h=box
    with Image.open(file) as im:
        if 'A' not in im.getbands() or im.getchannel('A').getextrema()[0]==255:raise ValueError('前景需要透明图层')
        scale=min(w/im.width,h/im.height);pw,ph=im.width*scale,im.height*scale
    s=sl.shapes.add_picture(str(file),*map(Pt,(x+(w-pw)*align,y+h-ph,pw,ph)));s.name='独立透明前景·'+Path(file).stem;return s
