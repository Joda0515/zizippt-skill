import argparse
from pathlib import Path
from zipfile import ZipFile
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE as K
from pptx.enum.text import PP_ALIGN

parser=argparse.ArgumentParser(description='只读检查个人规划汇报稿显式段落属性，非视觉审查')
parser.add_argument('pptx',type=Path)
a=parser.parse_args()
if not a.pptx.is_file(): parser.error(f'文件不存在：{a.pptx}')
with ZipFile(a.pptx) as z:
    bad=z.testzip()
    if bad: raise SystemExit(f'压缩包损坏：{bad}')
prs=Presentation(a.pptx);issues=[];review=[]

def walk(items):
    for s in items:
        if s.shape_type==K.GROUP: yield from walk(s.shapes)
        elif s.has_text_frame and s.text.strip(): yield s

for i,sl in enumerate(prs.slides,1):
    titles=body=0
    shapes=list(walk(sl.shapes))
    cover=any(s.name.startswith('封面标题·') for s in shapes)
    if cover:
        print(f'第{i}页：独立封面，人工检查标题、轮廓和对比度')
        if any(s.name.startswith(('主标题·','正文·','导语·')) for s in shapes):
            review.append(f'第{i}页封面与正式内容角色混用')
    for s in shapes:
        if cover and s.name.startswith(('封面标题·','封面信息·')):continue
        key=f'第{i}页 / {s.shape_id} / {s.text[:12]}'
        is_title=s.name.startswith('主标题·'); is_body=s.name.startswith(('正文·','导语·'))
        if not (is_body or is_title) and s.top < prs.slide_height*.2 and s.width > prs.slide_width*.5 and any(r.font.size and r.font.size.pt>=30 for p in s.text_frame.paragraphs for r in p.runs):
            is_title=True
            print(key+'：按位置与字号推定主标题')
        if not (is_body or is_title):
            if len(s.text)>=16 or any(r.font.size and r.font.size.pt>=36 for p in s.text_frame.paragraphs for r in p.runs): review.append(key+'：未标记，请判断角色')
            continue
        titles+=int(is_title)
        for p in s.text_frame.paragraphs:
            if not p.text.strip():continue
            if is_body:
                body+=1
                if p.alignment!=PP_ALIGN.JUSTIFY: issues.append(key+'：非显式两端对齐')
                if not p._p.xpath('./a:pPr/a:lnSpc/a:spcPct[@val="120000"]'): issues.append(key+'：不是原生1.2倍行距')
                if p._p.xpath('./a:br'): review.append(key+'：含手动换行')
            for r in p.runs:
                if not r.text.strip():continue
                if not r.font.size: review.append(key+'：字号继承')
                elif r.font.size.pt not in ((40,) if is_title else (14,16)):issues.append(key+f'：字号 {r.font.size.pt}')
                ea=r._r.xpath('./a:rPr/a:ea/@typeface')
                if r.font.name not in ('Microsoft YaHei','微软雅黑') or not ea or ea[0] not in ('Microsoft YaHei','微软雅黑'):review.append(key+'：字体或东亚字体需核对')
    if not titles and not cover:review.append(f'第{i}页未标记主标题')
    if not body and not cover:review.append(f'第{i}页未标记正文')
    print(f'第{i}页：识别标题 {titles}，正文及导语段落 {body}')
for s in dict.fromkeys(issues):print('不符合',s)
for s in dict.fromkeys(review):print('需核对',s)
print('仅检查已标记正文及识别出的标题。布局、图例、遮挡、阅读主次须实渲核验。')
raise SystemExit(1 if issues else 2 if review else 0)
