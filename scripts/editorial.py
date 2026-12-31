"""Local reading cues and visual hierarchy review for native PowerPoint decks."""
import json
import re
from collections import defaultdict
from pathlib import Path
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE as K
from page_review import norm,contains,body_text

MEASURE=re.compile(r'(?<![\d.])(?:超过|超|约|近|逾|不足|至少)?\d+(?:\.\d+)?(?:余|多)?(?:亿|万|千)?(?:平方米|平方公里|公里|公顷|米|亿元|元|人次|人|百分点|%|项|个|座|处|条|栋|套|户|家|场|间|亩|台|公里|层|所|张|次|小时|分钟|床位|组|辆|起)(?:以上|以下)?')
ACTION=re.compile('保留|腾出|改为|取消|新增|拆除|限于|仅限|不得|开放|轮休|落地|移出|服务|受益|修复|应当|须经|不影响|征得|另须|表决|适用')
RATIO=re.compile(r'[一二三四五六七八九十百]+分之[一二三四五六七八九十百]+|(?<![\d/])\d{1,2}/[1-9]\d?(?![\d/])')


def normal_ratio(text):
    for original,ratio in [('三分之二','2/3'),('四分之三','3/4'),('二分之一','1/2'),('三分之一','1/3'),('四分之一','1/4')]:
        text=text.replace(original,ratio)
    return norm(text)


def shortlist(root,research):
    by_record=defaultdict(list)
    rows=[]
    for item in research['sources']:
        ids=[item['id']]
        rows.append((ids,'来源记录','。'.join(item.get(k,'') for k in ['excerpt','finding'])))
        if item.get('kind')=='web':by_record[item['record']].append(item['id'])
    for name,ids in by_record.items():
        path=(root/name).resolve()
        if root.resolve() not in path.parents:raise ValueError('阅读笔记应保存在项目内')
        rows.append((ids,name,path.read_text(encoding='utf-8-sig')))
    results=[];seen=set()
    for ids,where,raw in rows:
        for line in re.split(r'[。；！？\n]',re.sub(r'https?://\S+','',raw)):
            line=line.strip()
            if not line:continue
            tokens=list(dict.fromkeys(MEASURE.findall(norm(line))+RATIO.findall(norm(line))))
            if not tokens and not ACTION.search(line):continue
            key=(tuple(ids),line)
            if key in seen:continue
            seen.add(key)
            results.append(dict(sources=ids,record=where,context=line[:220],measures=tokens))
    return results


def positions(shapes,scale=(1,1,0,0)):
    sx,sy,tx,ty=scale
    for obj in shapes:
        if obj._element.xpath('./*/p:cNvPr[@hidden="1" or @hidden="true"]'):continue
        x,y,w,h=obj.left,obj.top,obj.width,obj.height
        if None in (x,y,w,h):continue
        l,t=x*sx+tx,y*sy+ty
        if obj.shape_type==K.GROUP:
            tr=obj._element.grpSpPr.xfrm
            if tr is not None and tr.chExt.cx and tr.chExt.cy:
                a,b=sx*w/tr.chExt.cx,sy*h/tr.chExt.cy
                yield from positions(obj.shapes,(a,b,l-a*tr.chOff.x,t-b*tr.chOff.y))
        else:yield obj,(l,t,l+w*sx,t+h*sy)


def gap(a,b):
    return max(0,a[0]-b[2],b[0]-a[2],a[1]-b[3],b[1]-a[3])/12700


def analyse(deck,plan,candidates):
    pages=[];review=[];body=[]
    for idx,(sl,goal) in enumerate(zip(deck.slides,plan),1):
        body.append(list(body_text(sl.shapes,deck)))
        labels=[];pictures=[];metrics=[];numbers=[]
        for obj,box in positions(sl.shapes):
            if box[0]>=deck.slide_width or box[1]>=deck.slide_height or min(box[2:])<=0:continue
            if obj.shape_type==K.PICTURE:pictures.append((obj.name,box))
            if not obj.has_text_frame or not obj.text.strip() or obj.name.startswith(('主标题','页脚','来源','资料来源','封面标题')):continue
            labels.append((obj.text,box))
            size=max((r.font.size.pt for p in obj.text_frame.paragraphs for r in p.runs if r.font.size),default=0)
            if size>=24 and MEASURE.search(norm(obj.text)):metrics.append((size,obj.text.strip()))
            elif size>=24 and re.fullmatch(r'(?:约|近|超)?\d+(?:\.\d+)?',norm(obj.text)):numbers.append((size,obj.text,box))
        for size,num,box in numbers:
            options=[u for u,b in labels if b[0]>box[0] and b[0]<box[2]+12*12700 and min(box[3],b[3])>max(box[1],b[1]) and MEASURE.fullmatch(norm(num+u))]
            if len(options)==1:
                metrics.append((size,num+options[0]));body[-1].append(num+options[0])
        main=sorted(metrics,reverse=True)[:1];flags=[];links=[]
        assigned=goal.get('proof') or []
        if main and assigned and not any(contains(a['text'],main[0][1]) or contains(main[0][1],a['text']) for a in assigned):
            flags.append('最醒目的读数“'+main[0][1][:45]+'”未列入正文证据。比较它与本页结论的关系，必要时调整主次')
        if pictures and assigned and not any(a.get('image') for a in assigned):
            flags.append('未绑定照片与图注。核实主要实景能证明哪项事实，确认图注位置和拍摄范围')
        for a in assigned:
            if not a.get('image'):continue
            pics=[box for name,box in pictures if name==a['image']]
            boxes=[box for txt,box in labels if contains(a['text'],txt)]
            if len(pics)!=1 or len(boxes)!=1:
                flags.append('检查“'+a['text']+'”与图片“'+a['image']+'”的对象名和标注是否唯一')
                continue
            distance=gap(pics[0],boxes[0]);links.append(dict(text=a['text'],image=a['image'],gap_pt=round(distance,1)))
            if distance>deck.slide_width/12700*.1:flags.append(f"“{a['text']}”离对应图 {distance:.0f} 磅。核对引线、索引或移近图注")
        review.extend(f'第{idx}页 {msg}' for msg in flags)
        pages.append(dict(page=idx,largest=main,links=links,issues=flags))
    unused=[];seen=set()
    for item in candidates:
        for token in item['measures']:
            k=(tuple(item['sources']),token)
            if k in seen:continue
            seen.add(k)
            if not any(contains(normal_ratio(token),normal_ratio(txt)) for texts in body for txt in texts):unused.append(dict(item,measure=token))
    return dict(pages=pages,review=review,unmatched=unused)


def save(root,name,data):
    (root/'.studio'/name).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('project',type=Path)
    root=parser.parse_args().project.resolve()
    def load(name):return json.loads((root/name).read_text(encoding='utf-8-sig'))
    print(json.dumps(analyse(Presentation(root/'final.pptx'),load('plan.json'),shortlist(root,load('research.json'))),ensure_ascii=False,indent=2))
