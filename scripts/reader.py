"""Unlabelled real-size and reduced slide views for an independent reader."""
from hashlib import sha256
from pathlib import Path
import json
from PIL import Image, ImageDraw
from pptx import Presentation
from page_review import body_text, contains


def compare(root, page, proof):
    folder = root / '.studio' / 'reader'
    folder.mkdir(parents=True, exist_ok=True)
    sources = [root/'final'/f'slide-{page:03}.png', root/'alternative/slide-001.png']
    views = []
    for path in sources:
        with Image.open(path) as im:
            pic = im.convert('RGB')
            views.append((sha256(pic.tobytes()).hexdigest(), pic))
    if views[0][1].size != views[1][1].size or views[0][0] == views[1][0]:
        raise ValueError('两张实渲需要等大且内容不同')
    order = sorted(range(2), key=lambda i: views[i][0])
    labels = 'AB'
    w,h = views[0][1].size
    tile = (min(w,480),max(1,round(min(w,480)*h/w)))
    board = Image.new('RGB',(2*tile[0]+36,tile[1]+52),'#E8EEF4')
    for i,idx in enumerate(order):
        img = views[idx][1]
        img.save(folder/(labels[i]+'.png'))
        x = 12+i*(tile[0]+12)
        ImageDraw.Draw(board).text((x,6),labels[i],font_size=21,fill='#16364A')
        board.paste(img.resize(tile, Image.Resampling.LANCZOS),(x,40))
    board.save(folder/'small.png')
    alt=Presentation(root/'alternative.pptx')
    texts=list(body_text(alt.slides[0].shapes,alt))
    missing=[p['text'] for p in proof if not any(contains(p['text'],t) for t in texts)]
    return dict(final_label=labels[order.index(0)],images=[views[i][0] for i in order],alternative_unmatched=missing)


def check_choice(choice, pair):
    if not isinstance(choice,dict):raise ValueError('在 verdict.json 中补充 reader，格式见 references/reader.md')
    keys=('A','B','reason','remaining')
    for key in keys:
        if not isinstance(choice.get(key),str) or len(choice[key].strip())<4:
            raise ValueError('审图缺少具体说明 reader.'+key)
    if choice['A'].strip()==choice['B'].strip():raise ValueError('请分别说明两版的第一眼信息和位置')
    if choice.get('pick') not in ('A','B','revise'):raise ValueError('reader.pick 选 A、B 或 revise')
    if choice['pick']=='revise':return '审图指出两版均需返工，修订后重新实渲'
    if choice['pick']!=pair['final_label'] and (not isinstance(choice.get('override'),str) or len(choice['override'].strip())<10):
        return '读者更认可另一版，请采用后复验，或说明保留现稿的具体事实或误读风险 override'
    return None


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project',type=Path)
    root=parser.parse_args().project.resolve()
    page=json.loads((root/'trial.json').read_text(encoding='utf-8-sig'))['page']
    plan=json.loads((root/'plan.json').read_text(encoding='utf-8-sig'))
    pair=compare(root,page,plan[page-1].get('proof',[]))
    (root/'.studio/reader-key.json').write_text(json.dumps(pair,ensure_ascii=False,indent=2),encoding='utf8')
    print('已生成 .studio/reader/ 下的 small.png、A.png、B.png。独立复核后再看 .studio/reader-key.json。')
