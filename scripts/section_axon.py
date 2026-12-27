"""Editable axonometric drawing primitives. No default scene or project geometry."""
from math import isfinite
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Pt
from visual_components import _line, _polygon, _el


class Axon:
    def __init__(self, slide, origin, scale=1, slope=.45, ink='55636C', leaf='70B59F'):
        if not all(isfinite(v) and v > 0 for v in (scale, slope)):
            raise ValueError('缩放与轴向斜率须为正数')
        self.slide = slide
        self.origin = origin
        self.scale = scale
        self.slope = slope
        self.ink = ink
        self.leaf = leaf
        self._parts = []

    def point(self, u, v, h):
        x, y = self.origin
        return x+self.scale*(u+v), y+self.scale*(self.slope*(v-u)-h)

    def face(self, points, color, label='面', edge=None, weight=.55):
        if len(points) < 3:
            raise ValueError('面至少需要三个顶点')
        shape = _polygon(self.slide, [self.point(*p) for p in points], (color,), label)
        if weight:
            shape.line.color.rgb = RGBColor.from_string(edge or self.ink)
            shape.line.width = Pt(max(.3, weight*self.scale))
        self._parts.append(shape)
        return shape

    def line(self, a, b, color=None, weight=.5):
        shape = _line(self.slide, *self.point(*a), *self.point(*b), color or self.ink, max(.3, weight*self.scale))
        shape.shadow.inherit = False
        shape.name = '图解线'
        self._parts.append(shape)
        return shape

    def tree(self, u, v, h, r=5):
        cx, cy = self.point(u, v, h+1.85*r)
        for dx,dy,f in [(-.45,.03,.72),(.35,.1,.74),(0,-.59,.8),(0,0,.84)]:
            rr = r*self.scale
            coords = (cx+(dx-f)*rr, cy+(dy-f)*rr, 2*f*rr, 2*f*rr)
            o = self.slide.shapes.add_shape(MSO_SHAPE.OVAL, *map(Pt, coords))
            o.name = '简化树冠'
            o.line.fill.background()
            o.fill.solid()
            o.shadow.inherit = False
            o.fill.fore_color.rgb = RGBColor.from_string(self.leaf)
            o._element.spPr.xpath('./a:solidFill/a:srgbClr')[0].append(_el('alpha',val=60000))
            self._parts.append(o)
        self.line((u,v,h),(u,v,h+2.45*r),'627D71',.75)
        self.line((u,v,h+r),(u,v+r*.55,h+2.15*r),'627D71')

    def block(self, u, v, h, a, b, z, roof=False):
        if min(a,b,z) <= 0:
            raise ValueError('体块长宽高须为正数')
        g = h+z
        self.face([(u,v,h),(u,v+b,h),(u,v+b,g),(u,v,g)],'F9FBFC','建筑正面')
        self.face([(u,v+b,h),(u+a,v+b,h),(u+a,v+b,g),(u,v+b,g)],'FFFFFF','建筑侧面')
        if roof:
            top = g+b*.23
            ridge = [(u+a,v+b/2,top),(u,v+b/2,top)]
            self.face([(u,v,g),(u+a,v,g),*ridge],'FFFFFF','坡屋面')
            self.face([(u,v+b,g),(u+a,v+b,g),*ridge],'EDF1F5','坡屋面')
            self.face([(u,v,g),(u,v+b,g),ridge[1]],'FFFFFF','山墙')
        else:
            self.face([(u,v,g),(u+a,v,g),(u+a,v+b,g),(u,v+b,g)],'FFFFFF','建筑顶面')

    def section(self, profile, depth, colors, base=None):
        if len(profile)<2 or len(colors)!=len(profile)-1 or depth<=0:
            raise ValueError('每段剖面需要一个面色，进深须为正数')
        if any(x>u or (x==u and y==v) for (x,y),(u,v) in zip(profile,profile[1:])) or profile[0][0]==profile[-1][0]:
            raise ValueError('剖面按水平位置正序，允许竖向高差，不可重复点')
        low = min(h for _,h in profile)
        if base is None:
            base = low-3
        if base>=low:
            raise ValueError('剖切底线须低于最低点')
        self.face([(x,depth,h) for x,h in profile]+[(profile[-1][0],depth,base),(profile[0][0],depth,base)],'FFFFFF','剖切面')
        x,h = profile[0]
        self.face([(x,0,base),(x,depth,base),(x,depth,h),(x,0,h)],'F4F7FA','端面')
        for i in reversed(range(len(colors))):
            x,h = profile[i]
            u,z = profile[i+1]
            self.face([(x,0,h),(u,0,z),(u,depth,z),(x,depth,h)],colors[i],'分带',weight=.42)

    def finish(self, name):
        if not self._parts:
            raise ValueError('没有可组合的图元')
        group = self.slide.shapes.add_group_shape(self._parts)
        group.name = name
        self._parts = []
        return group
