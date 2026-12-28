"""Finishing details for editable slides. Point boxes; image regions are fractions."""
from contextlib import contextmanager
from PIL import Image, ImageChops, ImageOps, ImageStat
from pptx.util import Pt
from pptx.dml.color import RGBColor
from visual_components import BLUE, DEEP, LIGHT, MUTED, WHITE, _el, _run, field, text


def _image(source):
    if isinstance(source, Image.Image):
        return ImageOps.exif_transpose(source).convert('RGBA')
    with Image.open(source) as im:
        return ImageOps.exif_transpose(im).convert('RGBA')


def local_color(source, region):
    """Median RGB of visible pixels in a normalized, oriented source rectangle."""
    im = _image(source)
    x,y,r,b = region
    if not (0 <= x < r <= 1 and 0 <= y < b <= 1):
        raise ValueError('局部取色范围须在 0–1 之间')
    tile = im.crop((round(x*im.width),round(y*im.height),round(r*im.width),round(b*im.height)))
    mask = tile.getchannel('A').point(lambda a: 255 if a >= 128 else 0)
    if not mask.getbbox():
        raise ValueError('取色区没有可用像素')
    return '%02X%02X%02X' % tuple(ImageStat.Stat(tile.convert('RGB'),mask).median)


def fade(source, edge='left', start=0, end=.35):
    """Fade from transparent to original alpha, measured inward from edge."""
    if edge not in ('left','right','top','bottom') or not 0 <= start < end <= 1:
        raise ValueError('核对渐隐边和起止比例')
    im = _image(source)
    horizontal = edge in ('left','right')
    n = im.width if horizontal else im.height
    if n < 2:
        raise ValueError('渐隐方向至少需要两个像素')
    values = []
    for i in range(n):
        t = max(0,min(1,(i/(n-1)-start)/(end-start)))
        values.append(round(255*t*t*(3-2*t)))
    if edge in ('right','bottom'):
        values.reverse()
    ramp = Image.new('L',(n,1) if horizontal else (1,n))
    ramp.putdata(values)
    im.putalpha(ImageChops.multiply(im.getchannel('A'),ramp.resize(im.size)))
    return im


def gradient_number(sl, box, label, value, unit, scope, size=44, unit_size=21,
                    colors=('287ABA',DEEP)):
    """One native group; unit shares the baseline but not the text gradient."""
    x,y,w,h = box
    if not 0 < unit_size <= size or h < 49+1.35*size or len(colors)!=2:
        raise ValueError('请核对字级、指标区高度和两个渐变色标')
    title = text(sl,(x,y,w,25),label,17,DEEP,True,'指标名')
    number = text(sl,(x,y+24,w,1.35*size),str(value),size,BLUE,True,'数字')
    p = number.text_frame.paragraphs[0]
    pr = p.runs[0]._r.get_or_add_rPr()
    g = _el('gradFill',rotWithShape=0)
    stops = _el('gsLst'); g.append(stops)
    for pos,color in zip((0,100000),colors):
        stop = _el('gs',pos=pos); stop.append(_el('srgbClr',val=color)); stops.append(stop)
    g.append(_el('lin',ang=5400000,scaled=0))
    pr.replace(pr.xpath('./a:solidFill')[0],g)
    _run(p,' '+unit,unit_size,BLUE,True)
    dy = 24+1.35*size
    note = text(sl,(x,y+dy,w,h-dy),scope,14,MUTED,False,'口径')
    group = sl.shapes.add_group_shape([title,number,note]); group.name = '指标·'+label
    return group


def _mount(sl, box, opacity):
    panel = field(sl,box,(WHITE,),name='图件衬纸')
    if opacity:
        shadow = _el('outerShdw',blurRad=int(Pt(9)),dist=int(Pt(3)),dir=5400000,rotWithShape=0)
        color = _el('srgbClr',val=DEEP); color.append(_el('alpha',val=round(opacity*100000)))
        shadow.append(color); panel._element.spPr.xpath('./a:effectLst')[0].append(shadow)
    return panel


@contextmanager
def plate(sl, box, title, caption, pad=12, opacity=.13):
    """Add artwork and legend inside the yielded point box; group on exit."""
    x,y,w,h = box
    if not 0 <= opacity <= 1 or pad < 0 or min(w-2*pad,h-2*pad-53)<=0:
        raise ValueError('核对图件空间、边距和投影不透明度')
    first = len(sl.shapes)
    _mount(sl,box,opacity)
    text(sl,(x+pad,y+pad,w-2*pad,25),title,16,DEEP,True,'图题')
    yield x+pad,y+pad+29,w-2*pad,h-2*pad-53
    text(sl,(x+pad,y+h-pad-20,w-2*pad,20),caption,13,MUTED,False,'图注')
    group = sl.shapes.add_group_shape(list(sl.shapes)[first:]); group.name = '图件·'+title


def image_set(sl, boxes, files, border=3, opacity=.13):
    """Caller chooses placement across the background seam. No cropping."""
    if not boxes or len(boxes)!=len(files) or border<0 or not 0<=opacity<=1:
        raise ValueError('请核对图组数量、白边和投影')
    parts = []
    for (x,y,w,h),file in zip(boxes,files):
        with Image.open(file) as im:
            k = min((w-2*border)/im.width,(h-2*border)/im.height)
            if k <= 0:
                raise ValueError('图框小于白边')
            a,b = im.width*k,im.height*k
        u,v = x+(w-a)/2,y+(h-b)/2
        parts.append(_mount(sl,(u-border,v-border,a+2*border,b+2*border),opacity))
        parts.append(sl.shapes.add_picture(str(file),*map(Pt,(u,v,a,b))))
    group = sl.shapes.add_group_shape(parts); group.name = '可替换图组'
    return group


def texture(sl, box, paths, color=LIGHT, width=.65):
    """Native open polylines, supplied as normalized theme-specific motifs."""
    x,y,w,h = box
    parts = []
    for path in paths:
        if len(path)<2 or any(not (0<=u<=1 and 0<=v<=1) for u,v in path):
            raise ValueError('每条纹理线至少两个归一化点')
        pts = [(round((x+w*u)*100),round((y+h*v)*100)) for u,v in path]
        fb = sl.shapes.build_freeform(*pts[0],scale=Pt(.01))
        fb.add_line_segments(pts[1:],close=False)
        shape = fb.convert_to_shape(); shape.fill.background(); shape.shadow.inherit = False
        shape.line.color.rgb = RGBColor.from_string(color); shape.line.width = Pt(width)
        parts.append(shape)
    if not parts:
        raise ValueError('需要主题纹理路径')
    group = sl.shapes.add_group_shape(parts); group.name = '主题纹理·非地理要素'
    return group
