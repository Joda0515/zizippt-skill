"""Local project gates. No network calls, uploads or writes to input slides."""
import argparse
import evidence as proof
import page_review
import editorial
from diagram_check import audit
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlsplit
from zipfile import BadZipFile
from pptx import Presentation
from pptx.exc import PackageNotFoundError
from PIL import Image, ImageDraw
from polish_check import read, manifest
from rhythm_check import inspect, walk
from visual_audit import check, image_blobs

HERE = Path(__file__).resolve().parent
STAGES = ('brief','research','assets','plan','draft','critique','final','accept')


def ensure(test, message):
    if not test:
        raise ValueError(message)


def fields(obj, names, where):
    ensure(isinstance(obj, dict), f'{where} 必须是对象')
    for key in names.split():
        value = obj.get(key)
        ensure(isinstance(value, str) and value.strip() not in ('','TODO','待填','...'), f'{where} 缺少 {key}')


def rows(items, count, label):
    ensure(isinstance(items,list) and len(items)==count and count>0, f'{label} 页数不符')
    for i, item in enumerate(items,1):
        ensure(isinstance(item,dict) and type(item.get('page')) is int and item['page']==i, f'{label} 第{i}页缺失或错序')
        yield i,item


def digest(content):
    return hashlib.sha256(content).hexdigest()


def mark(obj):
    return digest(json.dumps(obj,sort_keys=True,ensure_ascii=False).encode())


def local(root,name):
    ensure(isinstance(name,str) and name.strip(), '素材路径不能为空')
    path=(root/name).resolve()
    ensure(not Path(name).is_absolute() and root in path.parents and path.is_file(), f'素材须位于项目内：{name}')
    return path


def validate(root, stage):
    brief=read(root/'brief.json')
    fields(brief,'audience purpose scope gap mode','brief')
    ensure(brief['mode'] in ('public','local'), 'mode: public 或 local')
    if brief['mode']=='local':
        ensure(brief.get('local_basis') in ('input_only','confidential','offline','format_only','fiction'), 'local 必须注明 local_basis；隔离旧项目不等同于禁止公开研究')
    count=brief.get('pages')
    ensure(type(count) is int and count>0,'pages 须为正整数')
    proof.gaps(brief)
    evidence=[brief]
    if stage=='brief':return evidence
    research=read(root/'research.json')
    fields(research,'decision','research')
    sources={}
    ensure(isinstance(research.get('sources'),list),'sources 须为数组')
    for row in research['sources']:
        fields(row,'id kind title finding','来源')
        ensure(row['id'] not in sources,'重复来源编号')
        ensure(row['kind'] in ('web','input','derived'), '来源类型错误')
        if row['kind']=='web':
            ensure(brief['mode']=='public','只用原稿时不能引用新增外部来源')
            fields(row,'url date publisher','外部来源')
            link=urlsplit(row['url']);ensure(link.scheme in ('http','https') and link.hostname,'无效来源网址')
        sources[row['id']]=row
    ensure(sources,'至少列一条材料来源')
    fingerprints=proof.reading(root,brief,sources,local,digest)
    evidence.append((research,fingerprints))
    if stage=='research':return evidence
    assets=read(root/'assets.json');files=[]
    for i,item in rows(assets,count,'assets'):
        fields(item,'role need search choice',f'素材 {i}')
        proof.visual(item,sources,brief['mode']=='public')
        ensure(item['role'] in ('scene','photo','map','native','text','mixed'),f'{i} 素材角色错误')
        ensure(isinstance(item.get('files'),list),f'{i} files 须为数组')
        if item['role'] in ('scene','photo','map','mixed'):
            ensure(item['files'],f'{i} 已选真实素材但无文件')
        else:
            fields(item,'alternative',f'{i} 不用照片或原图的理由')
        for file in item['files']:
            fields(file,'path source rights use',f'素材 {i}')
            ensure(file['source'] in sources, f'{i} 素材来源未登记')
            f=local(root,file['path'])
            with Image.open(f) as im:im.verify()
            files.append(digest(f.read_bytes()))
    evidence.extend([assets,files])
    if stage=='assets':return evidence
    plan=read(root/'plan.json')
    for i,item in rows(plan,count,'plan'):
        fields(item,'claim first layout background craft anchor benchmark',f'构图 {i}')
        ids=item.get('sources');ensure(isinstance(ids,list) and ids and set(ids)<=sources.keys(),f'{i} 论据来源不全')
        ensure(all(f['source'] in ids for f in assets[i-1]['files']),f'{i} 构图未关联素材来源')
        proof.choice(item,sources,brief['mode']=='public')
        if brief.get('page_review') is True:
            ensure(item.get('proof'),f'第{i}页请登记正文证据 proof')
        page_review.plan_check(item)
    evidence.append(plan)
    return evidence


def deck_info(root,version,assets,plan):
    path=root/(version+'.pptx'); deck=Presentation(path)
    ensure(len(deck.slides)==len(plan),f'{version} 页数与计划不符')
    for i,(slide,goal,asset) in enumerate(zip(deck.slides,plan,assets),1):
        shapes=list(walk(slide.shapes));texts=[o.text for o in shapes if o.has_text_frame]
        ensure(any(goal['anchor'] in t for t in texts),f'{version} 第{i}页缺可编辑锚点：{goal["anchor"]}')
        actual=Counter(map(digest,image_blobs(slide)))
        wanted=Counter(digest(local(root,f['path']).read_bytes()) for f in asset['files'])
        ensure(not wanted-actual,f'{version} 第{i}页缺计划图片或嵌入版本不一致')
        ensure(not actual-wanted,f'{version} 第{i}页存在未登记图像，补充来源和用途')
    delivery=page_review.inspect(deck,plan)
    (root/'.studio'/f'{version}-evidence.json').write_text(json.dumps(delivery,ensure_ascii=False,indent=2),encoding='utf8')
    if version=='final' and delivery['errors']:raise ValueError('；'.join(delivery['errors']))
    findings=audit(deck,plan)
    (root/'.studio'/f'{version}-geometry.json').write_text(json.dumps(findings,ensure_ascii=False,indent=2),encoding='utf8')
    if findings['errors']:raise ValueError('；'.join(findings['errors']))
    return path


def render(root,version,path):
    folder=root/version
    if not (folder/'render.json').exists():
        subprocess.run([sys.executable,str(HERE/'render_preview.py'),str(path),'--out',str(folder)],check=True)
    report=read(folder/'render.json');n,_=manifest(folder)
    ensure(report.get('source_sha256')==digest(path.read_bytes()), f'{version} 预览不属于当前文稿；先移走原预览，再重新渲染')
    hashes={p.name:digest(p.read_bytes()) for p in folder.glob('slide-*.png')}
    ensure(hashes==report.get('png_sha256') and n==len(Presentation(path).slides), f'{version} 图片与导出清单不匹配')
    return report


def compare_pages(root,n):
    target=root/'compare';target.mkdir(exist_ok=True)
    for i in range(1,n+1):
        name=f'slide-{i:03}.png'
        with Image.open(root/'draft'/name) as a, Image.open(root/'final'/name) as b:
            w,h=a.size;im=Image.new('RGB',(2*w+18,h+34),'#E6EFF6');d=ImageDraw.Draw(im)
            for x,pic,title in [(0,a,'DRAFT'),(w+18,b,'FINAL')]:
                im.paste(pic,(x,34));d.text((x+10,7),f'{title}  {i:02}',fill='#123B68',font_size=18)
            im.save(target/name)


def run(root,stage):
    state=root/'.studio';state.mkdir(exist_ok=True)
    def record(k,obj):
        p=state/(k+'.json')
        if stage==k:
            p.write_text(json.dumps({'signature':mark(obj)},indent=2),encoding='utf8')
        else:
            ensure(p.exists() and read(p).get('signature')==mark(obj), f'缺少或已更改 {k}，请先运行该阶段')
    for step in STAGES[:4]:
        inputs=validate(root,step)
        if step=='research':
            candidates=editorial.shortlist(root,inputs[1][0])
            editorial.save(root,'candidates.json',candidates)
            if stage==step:print('请阅读 .studio/candidates.json 选择对判断有帮助的材料',len(candidates))
        record(step,inputs)
        if stage==step:return 0
    brief,research,assets,files,plan=inputs
    path=deck_info(root,'draft',assets,plan);export=render(root,'draft',path)
    inputs.append(export);record('draft',inputs)
    if stage=='draft':
        evidence_check=read(state/'draft-evidence.json')
        details=editorial.analyse(Presentation(path),plan,candidates)
        editorial.save(root,'draft-focus.json',details)
        print('初稿证据复核',evidence_check['errors']+evidence_check['review']+details['review'])
        print('可能未用的读数，按需核对，不要求全部上页',list(dict.fromkeys(x['measure'] for x in details['unmatched']))[:16])
        print('初稿尺寸提示',export['warnings']);return 0
    critique=read(root/'critique.json')
    for i,item in rows(critique,len(plan),'critique'):
        fields(item,'location observation request',f'初稿复审 {i}')
        ensure(item.get('decision') in ('rework','keep'),f'{i} 明确 rework 或 keep')
    inputs.append(critique);record('critique',inputs)
    if stage=='critique':return 0
    path=deck_info(root,'final',assets,plan);export=render(root,'final',path)
    fmt=subprocess.run([sys.executable,'-X','utf8',str(HERE/'check_pptx.py'),str(path)],capture_output=True,encoding='utf8')
    (state/'format.txt').write_text(fmt.stdout+fmt.stderr,encoding='utf8')
    ensure(fmt.returncode in (0,2) and not fmt.stderr.strip(), '格式错误，见 .studio/format.txt')
    rhythm=inspect(path);flags=list(rhythm['review'])
    delivery=read(state/'final-evidence.json')
    details=editorial.analyse(Presentation(path),plan,candidates)
    editorial.save(root,'final-focus.json',details)
    flags.extend(details['review'])
    flags.extend(delivery['review'])
    flags.extend(read(state/'final-geometry.json')['review'])
    if fmt.returncode==2:flags.append('核对 .studio/format.txt 中的标签、字号或继承属性')
    if export['warnings']:flags.append('检查 final/render.json 尺寸警告')
    if any(a['role']=='native' for a in assets):
        from pptx.enum.shapes import MSO_SHAPE_TYPE as K
        for i,(slide,asset) in enumerate(zip(Presentation(path).slides,assets),1):
            if asset['role']!='native':continue
            art=[o for o in walk(slide.shapes) if o.shape_type in (K.FREEFORM,K.CHART,K.TABLE,K.LINE) or o._element.xpath('.//a:custGeom')]
            if not any(o.has_chart or o.has_table or o.shape_type==K.FREEFORM or o._element.xpath('.//a:custGeom') for o in art) and len(art)<4:
                flags.append(f'第{i}页原生表达主要是文字与基础形状：若需要解释空间或机制，状态索引是否足够？核对实渲和标尺，不能靠多画一条线放行。')
    inputs.extend([export,flags]);record('final',inputs)
    if stage=='final':
        compare_pages(root,len(plan));print('成稿复核提示',flags);return 0
    review=root/'review.json'
    report=check(root/'draft.pptx',path,root/'draft',root/'final',review)
    for i,(item,change) in enumerate(zip(critique,report['pages']),1):
        if item['decision']=='rework' and not change['changed']:report['issues'].append(f'{i} 要求返工但未变')
        if change['category']=='样式调整':report['attention'].append(f'{i} 仅样式变化，核查是否解决原问题')
    report['attention'].extend(flags)
    report['evidence']=delivery['pages']
    report['focus']=details
    def save(status):
        report['status']=status
        (root/'audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    stamp=mark([inputs,read(review),report['attention']]);report['revision']=stamp
    if report['issues']:
        save('记录与画面矛盾');print(report['issues']);return 1
    from second_look import require_trial
    candidates=require_trial(report)
    priority=[n for n,p in enumerate(plan,1) if p.get('trial') is True or p['diagram'] in ('swimlane','blueprint','sankey','fishbone','exploded','layers')]
    if priority or delivery['trial']:candidates=sorted(set(priority+delivery['trial']))
    if not candidates and (brief.get('page_review') is True or brief.get('reader_review') is True):
        candidates=[i for i,r in enumerate(plan,1) if r['diagram']!='text'] or [1]
    if candidates:
        from second_look import inspect_trial
        report['trial_candidates']=candidates
        save('需实渲备选页')
        if not (root/'alternative.pptx').exists() or not (root/'trial.json').exists():
            print('请先试排一个代表页，见 references/second-look.md；可选页',candidates)
            return 3
        trial=inspect_trial(root,plan,candidates,path,render)
        geometry=audit(Presentation(root/'alternative.pptx'))
        (state/'alternative-geometry.json').write_text(json.dumps(geometry,ensure_ascii=False,indent=2),encoding='utf8')
        if geometry['errors']:raise ValueError('；'.join(geometry['errors']))
        report['attention'].extend('备选页 '+v for v in geometry['review'])
        if brief.get('reader_review') is True:
            import reader
            pair=reader.compare(root,trial['page'],plan[trial['page']-1].get('proof',[]))
            trial['reader']=pair
            print('请先让独立读者看 .studio/reader/small.png、A.png、B.png，填写 verdict.reader')
            if pair['alternative_unmatched']:
                report['attention'].append('备选以下短语未逐字匹配，请核实是否保留相同事实和限定：'+'、'.join(pair['alternative_unmatched']))
        report['trial']=trial
        report['attention'].append(f"第{trial['page']}页：查看 trial-compare.png，说明取舍。备选更好时先回到成稿修订。")
        stamp=mark([stamp,trial]);report['revision']=stamp
    response=root/'verdict.json'
    save('等待核对复审记录')
    if not response.exists() or read(response).get('revision')!=stamp:
        save('待独立复审');print('请逐项看图，按 audit.json 填写 verdict.json',report['attention']);return 3
    verdict=read(response);fields(verdict,'reviewer edit_test','复核')
    for i,reviewed in rows(verdict.get('pages'),len(plan),'最终复核'):
        fields(reviewed,'location evidence',f'最终复核 {i}')
        proof.notes(reviewed,'accuracy benefit',f'第{i}页语义及阅读收益')
        if reviewed.get('pass') is not True:report['issues'].append(f'{i} 审图要求返工')
    answers=verdict.get('answers')
    ensure(isinstance(answers,list) and len(answers)==len(report['attention']) and all(isinstance(x,str) and x.strip() for x in answers),'逐条回答核查提示')
    if 'reader' in report.get('trial',{}):
        issue=reader.check_choice(verdict.get('reader'),report['trial']['reader'])
        if issue:report['issues'].append(issue)
    report['verdict']=verdict
    if report['issues']:save('需返工');return 1
    save('检查完成；审美与事实以复审者判断为准');return 0


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=STAGES);parser.add_argument('project',type=Path)
    args=parser.parse_args()
    try:
        ensure(args.project.is_dir(),'请先建立单独项目目录')
        code=run(args.project.resolve(),args.stage)
        print(args.stage,'OK' if not code else '尚未放行');sys.exit(code)
    except (KeyError,TypeError,ValueError,OSError,BadZipFile,PackageNotFoundError,subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
