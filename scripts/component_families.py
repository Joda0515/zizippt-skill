"""Second experiment: independent, editable layout variations, coordinates in pt."""
from math import sin, cos, radians, pi
from visual_components import (BLUE,DEEP,INK,WHITE,PAPER,LIGHT,LINE,MUTED,RED,
    text,field,cycle,metric,foreground,_line,_polygon,_paint,_el,Pt,S)


def caption(s,x,y,w,label,sz=18,col=BLUE,center=False):
    return text(s,(x,y,w,sz*1.5),label,sz,col,True,'小标题',center)


def link(s,x,y,X,Y,arrow=True):
    a=_line(s,x,y,X,Y,'6994BE',1.8)
    if arrow: a._element.spPr.get_or_add_ln().append(_el('tailEnd',type='triangle'))
    return a


def disc(s,x,y,r,col=WHITE,tint=LIGHT):
    return _paint(s.shapes.add_shape(S.OVAL,*map(Pt,(x-r,y-r,2*r,2*r))),(col,tint))


def scene(s,box,file,variant,focus=.5):
    x,y,w,h=box;cx=x+w*focus;bottom=y+h
    if not .35<=focus<=.65:raise ValueError('前景重心超出三分区适用范围')
    start=x+w*.29; end=x+w*.71
    if variant=='fan':
        _polygon(s,[(start,y),(end,y),(cx,bottom)],(WHITE,'BED7EC'),'法线分区')
        for a in (start,end):_line(s,a,y,cx,bottom,WHITE,2)
    elif variant=='horizon':
        for k,c in enumerate(['E2EFF8','C6DDF0','A2C5E3']):
            pts=[(x+w*j/60,bottom-h*(.28-.069*k+.045*sin(j*pi/30+k*1.55))) for j in range(61)]
            _polygon(s,pts+[(x+w,bottom),(x,bottom)],(c,LIGHT),f'远景层{k+1}')
    elif variant=='arch':
        for k,(r,col) in enumerate([(h*.52,'E0EDF8'),(h*.44,'BBD6EC'),(h*.36,BLUE)]):
            pts=[(cx+r*cos(radians(i)),bottom+r*sin(radians(i))) for i in range(180,361,2)]
            _polygon(s,pts,(col,col),f'同心弧面{k+1}')
    else:raise ValueError(variant)
    return foreground(s,(cx-w*.20,bottom-h*.53,w*.40,h*.53),file)


def numbers(s,box,items,variant):
    x,y,w,h=box;n=len(items)
    if not 2<=n<=5 or h<135 or w/n<159:raise ValueError('指标区容量不足')
    if variant=='band':field(s,box,(DEEP,BLUE),0,name='成果通栏')
    elif variant=='open':_line(s,x,y+8,x+w,y+8,LINE,1.5)
    elif variant!='tiles':raise ValueError(variant)
    for j,(label,number,unit) in enumerate(items):
        a=x+j*w/n;cw=w/n
        if variant=='tiles':field(s,(a+6,y,cw-12,h),(WHITE,LIGHT),radius=8,name='独立浅底·'+label)
        elif j:_line(s,a,y+28,a,y+h-24,'7198BD' if variant=='band' else LINE,1)
        metric(s,(a+18,y+(h-88)/2,cw-29,90),label,number,unit,33,.56,variant=='band')


def route(s,box,steps,variant):
    x,y,w,h=box; n=len(steps);cw=w/n
    if n not in (3,4) or cw<212 or h<220:raise ValueError('需 3–4 个节点并预留说明区')
    if variant not in ('axis','crest','vertical'):raise ValueError(variant)
    if variant=='vertical':
        for j,(title,desc) in enumerate(steps):
            cy=y+(j+.5)*h/n
            if j<n-1:link(s,x+29,cy+19,x+29,cy+h/n-19)
            disc(s,x+29,cy,16,BLUE,DEEP);caption(s,x+12,cy-11,34,str(j+1),15,WHITE,True)
            caption(s,x+68,cy-14,160,title,19);text(s,(x+239,cy-14,w-242,54),desc)
        return
    level=lambda u:y+h*(.5 if variant=='axis' else .58-.32*sin(pi*u))
    if variant=='crest':
        pts=[(x+w*k/90,level(k/90)) for k in range(91)]
        _polygon(s,pts+[(x+w,y+h),(x,y+h)],('D6E8F7',PAPER),'弧形路径底层')
    else:link(s,x,level(0),x+w,level(0))
    for j,(title,desc) in enumerate(steps):
        cx=x+(j+.5)*cw;cy=level((j+.5)/n); above=variant=='axis' and j%2==0
        disc(s,cx,cy,22,WHITE,LINE);disc(s,cx,cy,16,BLUE,DEEP);caption(s,cx-16,cy-11,32,str(j+1),15,WHITE,True)
        ty=cy-110 if above else cy+31
        caption(s,cx-cw/2,ty,cw,title,19,BLUE,True)
        text(s,(cx-cw/2+19,ty+34,cw-38,62),desc)


def loop(s,center,r,labels,hub,variant):
    cx,cy=center
    if len(labels)!=4 or any(len(t)>2 for t in labels) or r<124:raise ValueError('此对照限四个短标签，半径至少124pt')
    if variant=='segments':cycle(s,center,r,labels,hub,.43);return
    if variant not in ('orbit','square'):raise ValueError(variant)
    if variant=='orbit':
        disc(s,cx,cy,r,LIGHT,WHITE);disc(s,cx,cy,r*.63,WHITE,PAPER)
        loc=[(0,-1),(1,0),(0,1),(-1,0)]
        for j in range(4):
            a=j*90-90
            def pt(t,rad):return (cx+rad*cos(radians(t)),cy+rad*sin(radians(t)))
            pts=[pt(a+k,r*.83) for k in range(16,68,2)]+[pt(a+66,r*.88),pt(a+73,r*.81),pt(a+66,r*.74)]+[pt(a+k,r*.79) for k in range(66,15,-2)]
            _polygon(s,pts,(BLUE,'5486B5'),'方向弧'+str(j+1))
        for j,(dx,dy) in enumerate(loc):
            a,b=cx+dx*.81*r,cy+dy*.81*r;disc(s,a,b,26,BLUE,DEEP);caption(s,a-26,b-11,52,labels[j],16,WHITE,True)
    else:
        a,b=r*.64,r*.65
        loc=[(cx-a,cy-b),(cx+a,cy-b),(cx+a,cy+b),(cx-a,cy+b)]
        for j,(x,y) in enumerate(loc):
            X,Y=loc[(j+1)%4];dx=(X-x)/(2*a);dy=(Y-y)/(2*b);link(s,x+dx*47,y+dy*24,X-dx*47,Y-dy*24)
            field(s,(x-42,y-20,84,40),(BLUE,DEEP),radius=6,name='闭环节点'+str(j+1));caption(s,x-42,y-11,84,labels[j],16,WHITE,True)
    for j,t in enumerate(hub):caption(s,cx-r*.55,cy-12+(j-(len(hub)-1)/2)*28,r*1.1,t,18,BLUE if not j else INK,True)
