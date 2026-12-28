"""Detect compound review risk, not a visual quality score."""
from collections import Counter
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE as K
from polish_check import read
from rhythm_check import walk
from visual_audit import image_blobs


def require_trial(report):
    pages=report['pages']
    if len(pages)<3:return []
    fragile=[p['page'] for p in pages if p['category']!='对象或布局变化' or p['percent']<.1]
    flagged={p['page'] for p in pages if any(t.startswith(f"第{p['page']}页原生表达") for t in report['attention'])}
    consecutive={i+j for i in flagged if i+1 in flagged and i+2 in flagged for j in range(3)}
    if consecutive:return sorted(consecutive)
    basic=[n for n in fragile if n in flagged]
    no_media=not any(p['embedded_images'] for p in pages)
    if len(fragile)*2>=len(pages) and (no_media or len(basic)>=2):return basic or fragile
    return []


def structure(slide):
    # Ignore empty panels, hairlines and footer decorations. Compare positions of reading objects.
    boxes=[]
    for o in walk(slide.shapes):
        if o.name.startswith(('页脚','主标题','导语')):continue
        if (o.has_text_frame and o.text.strip()) or o.has_chart or o.has_table or o.shape_type==K.PICTURE:
            boxes.append(tuple(round(v/12700/8) for v in (o.left,o.top,o.width,o.height)))
    return Counter(boxes)


def inspect_trial(root,plan,choices,final,render):
    meta=read(root/'trial.json');n=meta['page']
    if type(n)!=int or n not in choices:raise ValueError('备选页必须对应提示中的实际页号')
    source=root/'alternative.pptx';alt=Presentation(source);deck=Presentation(final)
    if len(alt.slides)!=1 or (alt.slide_width,alt.slide_height)!=(deck.slide_width,deck.slide_height):raise ValueError('备选稿须为同画布单页')
    a,b=deck.slides[n-1],alt.slides[0];anchor=plan[n-1]['anchor']
    if not any(o.has_text_frame and anchor in o.text for o in walk(b.shapes)):raise ValueError('备选页缺少同一可编辑锚点')
    if Counter(image_blobs(b))!=Counter(image_blobs(a)):raise ValueError('备选页锁定原素材；更换素材请回到 assets')
    x,y=structure(a),structure(b)
    if max(sum((x-y).values()),sum((y-x).values()))<2:raise ValueError('两个方案的内容对象位置过于接近，改配色或加线不能代替第二种读序')
    for key in ('first','tradeoff'):
        if not isinstance(meta.get(key),str) or not meta[key].strip():raise ValueError('请写明备选读序与比较目标')
    result=render(root,'alternative',source)
    if result['warnings']:raise ValueError('备选页有文字框尺寸警告，请修正后再比较')
    name=f'slide-{n:03}.png'
    with Image.open(root/'final'/name) as left,Image.open(root/'alternative/slide-001.png') as right:
        if left.size!=right.size or left.convert('RGB').tobytes()==right.convert('RGB').tobytes():raise ValueError('备选与成稿必须同尺度且实际不同')
        w,h=left.size;board=Image.new('RGB',(2*w+18,h+38),'#E6EFF6');draw=ImageDraw.Draw(board)
        for i,(im,label) in enumerate([(left,'FINAL'),(right,'ALTERNATIVE')]):
            draw.text(((w+18)*i+10,6),f'{label}  {n:02}',fill='#123B68',font_size=20);board.paste(im,((w+18)*i,38))
        board.save(root/'trial-compare.png')
    return dict(page=n,first=meta['first'],tradeoff=meta['tradeoff'],source=result['source_sha256'])
