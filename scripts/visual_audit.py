"""Experimental refinement check. Uses V2.1's PNG and review validation."""
from collections import Counter
from pathlib import Path
import argparse, json, sys
from zipfile import BadZipFile
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE as K
from pptx.exc import PackageNotFoundError
from pptx.oxml.ns import qn
def image_blobs(slide):
    for blip in slide._element.xpath('.//a:blip'):
        rel = blip.get(qn('r:embed'))
        if rel:
            yield slide.part.related_part(rel).blob

from polish_check import audit, read, manifest


def signature(node, skip=()):
    if node is None:
        return ()
    return (node.tag, tuple(sorted(node.attrib.items())), tuple(signature(x,skip) for x in node if x.tag not in skip))


def snapshot(slide):
    parts = {k:Counter() for k in ('文字','字体段落','位置尺寸','图形样式','图片素材','背景','对象类型')}
    parts['背景'][signature(slide._element.cSld.find(qn('p:bg')))] += 1
    order=[]
    def walk(shapes, parent=()):
        for sh in shapes:
            el = sh._element
            kind=sh.shape_type
            trans=tuple(signature(n) for n in el.xpath('./p:spPr/a:xfrm|./p:grpSpPr/a:xfrm|./p:xfrm'))
            key=(parent,kind,trans)
            parts['对象类型'][kind]+=1
            parts['位置尺寸'][key]+=1
            style=tuple(signature(n,(qn('a:xfrm'),)) for n in el.xpath('./p:spPr|./p:style|./p:grpSpPr|./p:blipFill/a:srcRect'))
            parts['图形样式'][key,style]+=1
            order.append((key,style))
            if kind==K.GROUP:
                walk(sh.shapes,parent+(trans,))
            for body in el.xpath('.//a:txBody|./p:txBody') if kind!=K.GROUP else []:
                text=tuple(''.join(t.text or '' for t in p.iter(qn('a:t'))) for p in body.findall(qn('a:p')))
                if not any(text):continue
                parts['文字'][key,text]+=1
                parts['字体段落'][key,signature(body)]+=1
    walk(slide.shapes)
    parts['图片素材'].update(image_blobs(slide))
    return parts,order


def compare(old,new):
    a,z=snapshot(old);b,w=snapshot(new)
    changes=[k for k in a if a[k]!=b[k]]
    if z!=w and Counter(z)==Counter(w):changes.append('图层顺序')
    if a['位置尺寸']!=b['位置尺寸']:
        # Location changes alone must not imply that text, fonts or paint changed.
        for key in ('文字','字体段落','图形样式'):
            def values(d):
                count=Counter()
                for (_,val),n in d[key].items():count[val]+=n
                return count
            if key in changes and values(a)==values(b):changes.remove(key)
    return changes, sum(b['图片素材'].values()),sum((b['图片素材']-a['图片素材']).values())


def check(old,new,initial,final,review):
    report=audit(initial,final,read(review));before,after=Presentation(old),Presentation(new)
    n,size=manifest(initial)
    for deck in (before,after):
        if len(deck.slides)!=n or abs(deck.slide_width/deck.slide_height*size[1]-size[0])>1:
            raise ValueError('PPTX 与预览页数或画幅不匹配')
    limited=[];images=0
    for j,(a,b,row) in enumerate(zip(before.slides,after.slides,report['pages']),1):
        changes,count,added=compare(a,b);images+=count
        if not row['changed']:label='画面未变'
        elif not changes:label='像素差异待查'
        elif changes==['文字']:label='仅文案'
        elif set(changes)<={'文字','字体段落'}:label='文字排版'
        elif set(changes)<={'文字','字体段落','图形样式','背景'}:label='样式调整'
        else:label='对象或布局变化'
        if label in ('仅文案','文字排版','像素差异待查'):limited.append(j)
        elif row['changed'] and row['percent'] < 0.1:
            report['attention'].append(f'第{j}页变化少于千分之一，核实是否仅局部修线或标点。面积不作为美观评分。')
        row.update(category=label,changes=changes,embedded_images=count,new_image_instances=added)
    if limited:report['attention'].append(f'第 {limited} 页未发现明确的图形、素材或布局变化。校订文字不等于视觉深化，逐页复核主体与证据。')
    if not images:report['attention'].append('未检测到内嵌照片或图件对象。回查真实素材的检索、取舍或替代依据；纯原生图解可以成立，不要求凑图。')
    report['status']='记录异常' if report['issues'] else '待人工复审' if report['attention'] else '结构核对完成，仍需目视'
    return report


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for key in ('old','new','initial','final','review','out'):cli.add_argument(key,type=Path)
    x=cli.parse_args()
    try:
        r=check(x.old,x.new,x.initial,x.final,x.review)
        with x.out.open('x',encoding='utf8') as f:json.dump(r,f,ensure_ascii=False,indent=2)
    except (ValueError,KeyError,TypeError,OSError,BadZipFile,PackageNotFoundError) as e:cli.error(str(e))
    print(r['status'],[(row['page'],row['category']) for row in r['pages']])
    sys.exit(1 if r['issues'] else 3 if r['attention'] else 0)
