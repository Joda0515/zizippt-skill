"""Native diagrams. See diagram_samples.SAMPLES for the data contracts."""
from math import sqrt, isfinite
from pptx.util import Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from visual_components import (_el, _line, _paint, _polygon, _run, text, field,
                               BLUE, DEEP, LINE, MUTED, WHITE, LIGHT, PAPER)
from relationship_shapes import ribbon

TEAL, SKY, WARM = '007D79', '247ECD', 'BF582B'
PALETTE = [BLUE, TEAL, SKY, '555F9F', WARM]


def mix(a, b=WHITE, t=.5):
    return ''.join(f'{round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t):02X}' for i in (0,2,4))


def fit(value, w, h, size):
    units = sum(.69 if ord(ch)<128 else 1.02 for ch in str(value))
    return min(size, w/max(1,units), h/1.42)


class Pen:
    def __init__(self, slide, kind, box):
        self.sl, self.kind = slide, kind
        self.x, self.y, self.w, self.h = box
        self.s = min(self.w/880,self.h/360)
        self.items = []

    def add(self, sh, role='art'):
        self.items.append(sh)
        sh.name = f'DG|{self.kind}|{role}|{sh.shape_id}'
        return sh

    def rect(self,x,y,w,h,color,role='art'):
        return self.add(field(self.sl,(x,y,w,h),[color] if isinstance(color,str) else color,0),role)

    def label(self,x,y,w,h,value,size=16,color=DEEP,bold=False,align='center'):
        sh = text(self.sl,(x,y,w,h),str(value),fit(value,w,h,size*self.s),color,bold,'图注')
        sh.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        sh.text_frame.paragraphs[0].alignment = getattr(PP_ALIGN,align.upper())
        return self.add(sh,'label')

    def node(self,x,y,w,h,value,bg=BLUE,fg=WHITE,size=16):
        sh = self.rect(x,y,w,h,bg,'node')
        tf = sh.text_frame
        tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=0
        tf.auto_size=MSO_AUTO_SIZE.NONE
        tf.word_wrap=False
        tf.vertical_anchor=MSO_ANCHOR.MIDDLE
        p=tf.paragraphs[0]
        p.alignment=PP_ALIGN.CENTER
        _run(p,str(value),fit(value,w*.93,h,size*self.s),fg,True)
        return sh

    def line(self,a,b,c=LINE,width=1,arrow=False):
        sh = _line(self.sl,*a,*b,c,width*self.s)
        sh._element.spPr.append(_el('effectLst'))
        if arrow:
            sh._element.spPr.get_or_add_ln().append(_el('tailEnd',type='triangle'))
        return self.add(sh,'edge')

    def link(self,a,b,vertical=False):
        sh=self.line((0,0),(1,1),SKY,1.8,True)
        start,end = (2,0) if vertical else (3,1)
        if (a.top>b.top if vertical else a.left>b.left):
            start,end=end,start
        sh.begin_connect(a,start)
        sh.end_connect(b,end)

    def dot(self,x,y,r,color):
        sh=self.sl.shapes.add_shape(MSO_SHAPE.OVAL,*map(Pt,(x-r,y-r,2*r,2*r)))
        return self.add(_paint(sh,[color]))

    def poly(self,pts,color):
        return self.add(_polygon(self.sl,pts,[color] if isinstance(color,str) else color,'面'))


def heatmap(p,d):
    x,y,w,h=p.x,p.y,p.w,p.h
    cols,rows=d['columns'],d['rows']
    lo,hi=d['range']
    a=w*.15; b=(w-a)/len(cols); r=h/(len(rows)+1.85)
    for j,col in enumerate(cols):
        p.label(x+a+j*b,y,b,r,col,16,MUTED,True)
    for i,(key,vals) in enumerate(rows):
        if len(vals)!=len(cols): raise ValueError('热力图行列数不符')
        v=y+(i+1)*r
        p.label(x,v,a,r,key,16,DEEP,True,'left')
        for j,val in enumerate(vals):
            t=(val-lo)/(hi-lo)
            if not 0<=t<=1: raise ValueError('热度超出色阶')
            p.node(x+a+b*j,v,b-3*p.s,r-3*p.s,val,mix(PAPER,BLUE,t),WHITE if t>.65 else '082341',18)
    v=y+h-r*.69
    p.label(x,v,a,r*.65,d['unit'],14,MUTED,False,'left')
    p.rect(x+a+.05*w,v+.22*r,.26*w,.2*r,[PAPER,BLUE])
    for offset,val in [(0,lo),(.31,hi)]: p.label(x+a+offset*w,v,.05*w,.65*r,val,14)


def dumbbell(p,d):
    x,y,w,h=p.x,p.y,p.w,p.h
    lo,hi=d['range']; rows=d['rows']; r=h/(len(rows)+1.1)
    pos=lambda v:x+w*(.19+.62*(v-lo)/(hi-lo))
    for i,(key,c) in enumerate(zip(d['series'],[MUTED,TEAL])):
        a=x+w*(.01+.12*i)
        p.dot(a,y+.35*r,5*p.s,c)
        p.label(a+w*.015,y,.095*w,.7*r,key,14,c,True,'left')
    p.label(x+.82*w,y,.18*w,.7*r,d['delta'],14,MUTED,True,'right')
    for i,(key,u,v) in enumerate(rows):
        cy=y+(1.5+i)*r
        if i%2==0: p.rect(x,cy-r*.48,w,r*.96,PAPER)
        p.label(x,cy-r/2,w*.125,r,key,17,DEEP,True)
        p.line((pos(lo),cy),(pos(hi),cy))
        p.line((pos(u),cy),(pos(v),cy),'84CFC6',5)
        for j,(val,c) in enumerate([(u,MUTED),(v,TEAL)]):
            a=pos(val); left=(j==0)==(u<=v)
            p.dot(a,cy,(6 if j else 5)*p.s,c)
            p.label(a+w*(-.08 if left else .013),cy-r/2,.067*w,r,f'{val:g}'+d.get('suffix',''),15,c,True,'right' if left else 'left')
        p.label(x+.9*w,cy-r/2,.095*w,r,f'{v-u:+g}',20,TEAL if v>=u else WARM,True)


def quadrant(p,d):
    x,y,w,h=p.x+p.w*.06,p.y+p.h*.09,p.w*.92,p.h*.79
    l,b=d.get('min',(0,0)); u,t=d['max']; mx,my=d['split']
    X=lambda v:x+w*(v-l)/(u-l)
    Y=lambda v:y+h*(t-v)/(t-b)
    for j,key in enumerate(d['zones']):
        a,c=(X(mx),X(u)) if j%2 else (x,X(mx))
        v,e=(Y(my),Y(b)) if j>=2 else (y,Y(my))
        p.rect(a,v,c-a,e-v,[LIGHT,'DBF3EE',PAPER,'EAF3FB'][j])
        p.label(a+.012*w,v,.22*w,h*.14,key,16,TEAL if j==1 else BLUE,True,'left')
    for a,c in [((x,Y(my)),(x+w,Y(my))),((X(mx),y),(X(mx),y+h))]: p.line(a,c,'98BAD2',1.4)
    for v in [l,mx,u]: p.label(X(v)-.022*w,y+h,.044*w,h*.13,v,13,MUTED)
    for v in [my,t]: p.label(x-.06*w,Y(v)-.06*h,.05*w,h*.12,v,13,MUTED)
    p.label(x,y-.115*h,.35*w,h*.1,d['axes'][1],14,MUTED,True,'left')
    p.label(x+.62*w,y+h,.31*w,h*.13,d['axes'][0],14,MUTED,True,'right')
    for name,a,c in d['points']:
        px,py=X(a),Y(c); color=TEAL if a>=mx and c>=my else BLUE
        p.dot(px,py,9*p.s,WHITE); p.dot(px,py,6*p.s,color)
        left=a>l+.84*(u-l)
        p.label(px+(-.184 if left else .014)*w,py-.055*h,.17*w,.11*h,name,15,DEEP,True,'right' if left else 'left')


def lanes(p,d):
    x,y,w,h=p.x,p.y,p.w,p.h
    rows,cols=d['lanes'],d['stages']; a=.145*w; b=(w-a)/len(cols); r=h/(len(rows)+.72)
    for j,col in enumerate(cols):
        p.label(x+a+j*b,y,b,.72*r,col,16,BLUE,True)
    y+=.72*r
    for i,key in enumerate(rows):
        v=y+i*r
        p.rect(x+a,v,w-a,r-2*p.s,LIGHT if i%2==0 else PAPER)
        p.node(x,v,a-2*p.s,r-2*p.s,key,DEEP if i==0 else BLUE)
        if p.kind=='blueprint' and i in d.get('boundaries',[]):
            p.line((x+a,v),(x+w,v),TEAL,2)
    nodes=[]
    for i,j,name in d['tasks']:
        c=TEAL if i==0 else BLUE if i==1 else DEEP
        nodes.append(p.node(x+a+(j+.11)*b,y+(i+.23)*r,b*.78,.54*r,name,c,WHITE,15))
    for i,j in d['links']:
        p.link(nodes[i],nodes[j],d['tasks'][i][1]==d['tasks'][j][1])


def process(p,d):
    x,y,w,h=p.x,p.y,p.w,p.h
    rows=d['steps']; b=w/len(rows); prev=None
    for i,(key,action,out) in enumerate(rows):
        a=x+b*i; c=TEAL if i==len(rows)-1 else BLUE
        p.label(a,y+.04*h,b,.18*h,f'{i+1:02}',35,c,True)
        p.line((a+b/2,y+.24*h),(a+b/2,y+.34*h),c,1.5)
        n=p.node(a+.07*b,y+.34*h,.86*b,.19*h,key,[c,mix(c,DEEP,.32)],WHITE,19)
        if prev is not None: p.link(prev,n)
        prev=n
        p.label(a,y+.56*h,b,.14*h,action,16,MUTED)
        p.line((a+.1*b,y+.76*h),(a+.9*b,y+.76*h))
        p.label(a,y+.78*h,b,.15*h,out,16,c,True)


def stack(p,d):
    x,y,w,h=p.x,p.y,p.w,p.h
    r=h/len(d['tiers'])
    for i,(key,items) in enumerate(d['tiers']):
        v=y+i*r; c=PALETTE[i%len(PALETTE)]
        p.node(x,v,.2*w,r*.94,key,c,WHITE,19)
        b=w*.79/len(items)
        for j,item in enumerate(items):
            p.node(x+w*.21+j*b,v,b-3*p.s,.94*r,item,mix(c,WHITE,.87),DEEP,16)


def tree(p,d):
    x,y,w,h=p.x,p.y,p.w,p.h
    rows=d['branches']; b=w/len(rows); mid=x+w/2
    p.node(mid-.17*w,y,.34*w,.17*h,d['root'],DEEP,WHITE,20)
    p.line((mid,y+.17*h),(mid,y+.26*h),SKY,1.6)
    if len(rows)>1: p.line((x+b/2,y+.26*h),(x+w-b/2,y+.26*h),SKY,1.6)
    for i,(name,leaves) in enumerate(rows):
        a=x+i*b; c=PALETTE[i%len(PALETTE)]
        p.line((a+b/2,y+.26*h),(a+b/2,y+.35*h),SKY,1.6)
        p.node(a+.04*b,y+.35*h,.92*b,.15*h,name,c,WHITE,18)
        r=.46*h/len(leaves)
        p.line((a+.1*b,y+.5*h),(a+.1*b,y+h-r/2),c,1.4)
        for j,key in enumerate(leaves):
            v=y+.54*h+j*r
            p.line((a+.1*b,v+r/2),(a+.18*b,v+r/2),c,1.4)
            p.node(a+.18*b,v+.08*r,.78*b,.84*r,key,mix(c,WHITE,.9),DEEP,15)


def nested(p,d):
    x,y,w,h=p.x,p.y,p.w,p.h
    rows=d['levels']; b=w/len(rows); r=.76*h/len(rows)
    for i,(name,desc) in enumerate(rows):
        a=x+b*i; v=y+i*r/2; c=mix(PAPER,BLUE,i/(len(rows)-1 or 1)); fg=WHITE if i>=(len(rows)-1)*.55 else DEEP
        p.rect(a,v,w-i*b,h-i*r,c)
        p.label(a,y+.24*h,b,.18*h,f'{i+1:02}',28,fg,True)
        p.label(a,y+.42*h,b,.16*h,name,20,fg,True)
        p.label(a,y+.59*h,b,.13*h,desc,15,fg)


def fishbone(p,d):
    x,y,w,h=p.x,p.y,p.w,p.h
    cy=y+h/2; rows=d['causes']; b=.8*w/((len(rows)+1)//2)
    p.line((x,cy),(x+.81*w,cy),DEEP,3,True)
    p.node(x+.81*w,cy-.1*h,.19*w,.2*h,d['effect'],DEEP,WHITE,18)
    for i,(key,items) in enumerate(rows):
        a=x+(i//2)*b; sign=1 if i%2 else -1; c=TEAL if i%2 else BLUE
        v=cy+sign*.36*h
        p.node(a+.16*b,v+(.015 if sign>0 else -.135)*h,b*.72,.12*h,key,c)
        p.line((a+.52*b,v+sign*.015*h),(a+.91*b,cy),c,2,True)
        for j,item in enumerate(items):
            f=(j+.75)/(len(items)+.45); yy=cy+sign*f*.36*h
            u=a+(.91-.39*f*.36/.375)*b
            p.line((a+.53*b,yy),(u,yy),c,1.3)
            p.label(a,yy-.05*h,b*.5,.1*h,item,14,MUTED,False,'right')


def sankey(p,d):
    x,y,w,h=p.x,p.y,p.w,p.h
    left,right,flows=d['left'],d['right'],d['flows']
    if len(flows)!=len(left) or any(len(row)!=len(right) for row in flows): raise ValueError('流量矩阵维度不符')
    if any(v<0 or not isfinite(v) for row in flows for v in row): raise ValueError('流量须为非负有限数')
    totals=[list(map(sum,flows)),list(map(sum,zip(*flows)))]
    if min(map(min,totals))<=0: raise ValueError('请移除无流量节点')
    for expected,actual in zip(('left_totals','right_totals'),totals):
        if expected in d and (len(d[expected])!=len(actual) or any(not abs(a-b)<=1e-7 for a,b in zip(d[expected],actual))):
            raise ValueError(f'{expected} 与流量矩阵不守恒，核查原始账目')
    n=max(len(left),len(right)); gap=h*.23/n; k=(h-gap*(n-1))/sum(totals[0])
    offsets=[]
    for side,keys in enumerate((left,right)):
        v=y+gap*(n-len(keys))/2; offsets.append([])
        for i,(key,val) in enumerate(zip(keys,totals[side])):
            c=DEEP if side else PALETTE[i%len(PALETTE)]
            offsets[side].append(v)
            p.rect(x+(.81 if side else .175)*w,v,.015*w,k*val,c,'node')
            a=x+(.84 if side else 0)*w; align='left' if side else 'right'; mid=v+k*val/2
            p.label(a,mid-h*.08,w*.16,h*.075,key,15,MUTED,True,align)
            p.label(a,mid-h*.01,w*.16,h*.095,f'{val:g}'+d.get('unit',''),20,c,True,align)
            v+=k*val+gap
    for i,row in enumerate(flows):
        c=PALETTE[i%len(PALETTE)]
        for j,val in enumerate(row):
            if not val: continue
            r=k*val
            sh=ribbon(p.sl,(x+.19*w,offsets[0][i]+r/2),(x+.81*w,offsets[1][j]+r/2),r,[mix(c,WHITE,.23),mix(c,WHITE,.55)])
            for stop in sh._element.spPr.xpath('./a:gradFill/a:gsLst/a:gs/a:srgbClr'): stop.append(_el('alpha',val=82000))
            p.add(sh)
            if r>=24*p.s:
                p.label(x+.45*w,(offsets[0][i]+offsets[1][j]+r)/2-11*p.s,.1*w,22*p.s,f'{val:g}',15,'082341',True)
            offsets[0][i]+=r; offsets[1][j]+=r


def waterfall(p,d):
    x,y,w,h=p.x,p.y,p.w,p.h
    rows=[(d['start'][0],0,d['start'][1])]
    for key,delta in d['changes']:
        v=rows[-1][2]; rows.append((key,v,v+delta))
    rows.append((d['end'],0,rows[-1][2]))
    nums=[0]+[row[2] for row in rows]; lo,hi=min(nums),max(nums)
    Y=lambda v:y+h*(.79-.66*(v-lo)/(hi-lo or 1))
    b=w/len(rows)
    p.line((x,Y(0)),(x+w,Y(0)),MUTED,1.2)
    for i,(key,start,end) in enumerate(rows):
        a=x+i*b; total=i in (0,len(rows)-1); color=BLUE if total else TEAL if end>start else WARM
        v=min(Y(start),Y(end)); ht=abs(Y(start)-Y(end))
        if ht: p.rect(a+.16*b,v,.68*b,ht,[color,mix(color,WHITE,.18)],'node')
        if i<len(rows)-1: p.line((a+.84*b,Y(end)),(a+1.16*b,Y(end)),MUTED,1.2)
        value=f'{end:g}' if total else f'{end-start:+g}'
        p.label(a,v-.112*h,b,.104*h,value,21,color,True)
        p.label(a,y+h*.87,b,h*.12,key,16,DEEP,True)


def spatial(p,d):
    """Isometric world units: footprint (U,V), floors bottom up, local (u,v,du,dv,height,color)."""
    x,y,w,h=p.x,p.y,p.w,p.h
    U,V=d['site']; rows=d['floors']; gap=d.get('gap',0); slab=d.get('slab',2)
    levels=[]; z=0
    for name,desc,color,blocks in rows:
        levels.append(z)
        z+=slab+max((block[4] for block in blocks),default=0)+gap
    height=(U+V)*.5+z-gap
    k=min(.62*w/((U+V)*sqrt(3)/2),h/height)
    ox=x+.31*w+(V-U)*sqrt(3)*k/4; oy=y+(h+height*k)/2-(U+V)*k/2
    def iso(u,v,z): return ox+(u-v)*sqrt(3)*k/2,oy+((u+v)*.5-z)*k
    def prism(u,v,z,du,dv,dz,c):
        top=[iso(a,b,z+dz) for a,b in [(u,v),(u+du,v),(u+du,v+dv),(u,v+dv)]]
        low=[(a,b+dz*k) for a,b in top]
        if dz:
            for i,shade in [(1,.37),(2,.16)]:
                p.poly([top[i],top[i+1],low[i+1],low[i]],mix(c,DEEP,shade))
        p.poly(top,[mix(c,WHITE,.21),c])
    for i,(name,desc,c,blocks) in enumerate(rows):
        z=levels[i]
        if i:
            for a,b in [(0,0),(U,0),(0,V)]: p.line(iso(a,b,levels[i-1]+slab),iso(a,b,z),LINE,.9)
        prism(0,0,z,U,V,slab,c)
        for u,v,du,dv,dz,col in sorted(blocks,key=lambda b:(b[4]>0,b[0]+b[1])):
            prism(u,v,z+slab,du,dv,dz,col)
            if d.get('storey') and dz>d['storey']:
                for j in range(1,int(dz/d['storey'])):
                    f=z+slab+j*d['storey']
                    for a,b in [((u+du,v),(u+du,v+dv)),((u,v+dv),(u+du,v+dv))]:
                        p.line(iso(*a,f),iso(*b,f),mix(col,WHITE,.66),.6)
    notes=d.get('notes') or [(a,b,c,(U,0,z+slab)) for (a,b,c,_),z in zip(rows,levels)]
    r=h/len(notes)
    for i,(name,desc,c,anchor) in enumerate(sorted(notes,key=lambda item:iso(*item[3])[1])):
        v=y+r*(i+.5); a,b=iso(*anchor); end=x+.68*w
        p.line((a,b),(end-.04*w,b),MUTED,.9); p.line((end-.04*w,b),(end,v),MUTED,.9)
        p.dot(a,b,4*p.s,WHITE); p.dot(a,b,2.7*p.s,DEEP)
        p.rect(end,v-.26*r,.006*w,.52*r,c)
        p.label(end+.02*w,v-.3*r,.3*w,.3*r,name,19,DEEP,True,'left')
        p.label(end+.02*w,v+.01*r,.3*w,.27*r,desc,15,MUTED,False,'left')


KINDS={'heatmap':heatmap,'dumbbell':dumbbell,'quadrant':quadrant,'swimlane':lanes,
       'blueprint':lanes,'process':process,'stack':stack,'tree':tree,'nested':nested,
       'exploded':spatial,'axon':spatial,'layers':spatial,'fishbone':fishbone,
       'sankey':sankey,'waterfall':waterfall}


def draw(slide,kind,box,data):
    """Draw into (left, top, width, height) in pt. Returns the native shapes in z order."""
    if kind in ('heatmap','dumbbell'):
        lo,hi=data['range']
        if not isfinite(lo) or not isfinite(hi) or lo>=hi:
            raise ValueError('图表上下限须为递增的有限数值')
        if kind=='dumbbell' and any(not lo<=v<=hi for _,a,b in data['rows'] for v in (a,b)):
            raise ValueError('两期数据超出共用坐标范围')
    if kind=='quadrant':
        lo=data.get('min',(0,0));hi=data['max']
        if any(not lo[i]<data['split'][i]<hi[i] for i in range(2)):
            raise ValueError('象限分界须在坐标范围内')
        if any(not (lo[0]<=x<=hi[0] and lo[1]<=y<=hi[1]) for _,x,y in data['points']):
            raise ValueError('点位超出象限范围')
    if kind=='waterfall':
        values=[data['start'][1]]+[v for _,v in data['changes']]
        if not all(map(isfinite,values)) or ('total' in data and abs(sum(values)-data['total'])>1e-7):
            raise ValueError('瀑布图数值无效或期末数与增减项不符')
    if kind in ('blueprint','swimlane'):
        rows,cols=len(data['lanes']),len(data['stages'])
        if any(not (0<=i<rows and 0<=j<cols) for i,j,_ in data['tasks']):
            raise ValueError('任务不在已定义的主体与阶段内')
        if any(not (0<=a<len(data['tasks']) and 0<=b<len(data['tasks']) and a!=b) for a,b in data['links']):
            raise ValueError('检查任务交接两端的编号')
    p=Pen(slide,kind,box)
    KINDS[kind](p,data)
    return p.items
