"""Map annotations in source-image fractions, not geographic coordinates."""
from PIL import Image
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR
from visual_components import text,_line,_paint


def marker(sl,center,label,color='15559A',radius=10):
    x,y=center
    disk=sl.shapes.add_shape(MSO_SHAPE.OVAL,*map(Pt,[x-radius,y-radius,2*radius,2*radius]))
    _paint(disk,(color,));disk.line.color.rgb=RGBColor.from_string('FFFFFF');disk.line.width=Pt(1.3)
    t=text(sl,(x-radius,y-radius,2*radius,2*radius),str(label),radius*1.14,'FFFFFF',True,'索引',True)
    t.text_frame.vertical_anchor=MSO_ANCHOR.MIDDLE
    return disk,t


class MapFrame:
    def __init__(self,sl,file,x,y,width,region=(0,0,1,1)):
        self.sl,self.file,self.region=sl,file,region
        left,top,right,bottom=region
        if not (0<=left<right<=1 and 0<=top<bottom<=1 and width>0):raise ValueError('核对原图内的取景范围')
        with Image.open(file) as im:height=width*im.height*(bottom-top)/(im.width*(right-left))
        self.box=x,y,width,height
        pic=sl.shapes.add_picture(str(file),*map(Pt,self.box));self.pic=pic
        pic.crop_left=left;pic.crop_top=top;pic.crop_right=1-right;pic.crop_bottom=1-bottom
        pic.name='完整总图' if region==(0,0,1,1) else '局部图·原图裁剪'

    def point(self,pt):
        a,b,c,d=self.region;x,y,w,h=self.box;u,v=pt
        if not (a<=u<=c and b<=v<=d):raise ValueError('标注超出当前图幅')
        return x+w*(u-a)/(c-a),y+h*(v-b)/(d-b)

    def index(self,target,badge,label,color='15559A'):
        pt=self.point(target);xy=self.point(badge)
        link=_line(self.sl,*pt,*xy,color,1.15);link.shadow.inherit=False
        g=self.sl.shapes.add_group_shape([link,*marker(self.sl,xy,label,color)]);g.name='读图索引·'+str(label);return g

    def focus(self,region,x,y,width,color='15559A'):
        left,top=self.point(region[:2]);right,bottom=self.point(region[2:]);inset=MapFrame(self.sl,self.file,x,y,width,region)
        for box in [(left,top,right-left,bottom-top),inset.box]:
            sh=self.sl.shapes.add_shape(MSO_SHAPE.RECTANGLE,*map(Pt,box));sh.name='阅读取景框·非规划边界';sh.fill.background();sh.shadow.inherit=False;sh.line.width=Pt(1.35);sh.line.color.rgb=RGBColor.from_string(color)
        return inset,width/(right-left)
