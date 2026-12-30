"""Cross-check a project's local reading notes, visual candidates and slide choices."""
from pathlib import Path
from urllib.parse import urlsplit
import re

KINDS='heatmap dumbbell quadrant swimlane blueprint process stack tree nested exploded axon layers fishbone sankey waterfall'.split()
RELATIONS='分类 层级 演进 因果 协同 输入输出 比较 聚合 空间 循环 数量 风险'.split()


def meaningful(value):
    return isinstance(value,str) and len(value.strip())>=4 and not re.fullmatch(r'(?:无|暂缺|已查|无需|已核实|无缺口|不需要|同上|不适用|暂无|待补|测试|todo|none|[\W_])+',value.strip(),re.I)


def notes(item,keys,where):
    for key in keys.split():
        if not isinstance(item,dict) or not meaningful(item.get(key)):
            raise ValueError(f'{where} 补充具体记录 {key}')


def gaps(brief):
    rows=brief.get('gaps')
    if not isinstance(rows,list) or len(rows)!=brief['pages']:
        raise ValueError('brief.gaps 按页记录 fact content expression visual')
    for n,item in enumerate(rows,1):
        notes(item,'fact content expression visual',f'第{n}页缺口')
        if item.get('page')!=n or len({item[k].strip() for k in ('fact','content','expression','visual')})!=4:
            raise ValueError(f'第{n}页须分开判断四类缺口并按页编号')


def reading(root,brief,sources,local,digest):
    if brief['mode']=='local':return []
    web=[row for row in sources.values() if row['kind']=='web']
    if not web:raise ValueError('公开项目须有实际打开的来源和摘录，不能用 no_web_reason 放行')
    hashes=[]
    for row in web:
        notes(row,'query finding excerpt use rights',row['id'])
        locator=row.get('locator')
        if not isinstance(locator,str) or not locator.strip() or locator.strip() in ('待填','TODO','无','...'):
            raise ValueError(f"{row['id']} 缺原文定位 locator")
        host=urlsplit(row['url']).hostname or ''
        if '.' not in host or host.endswith(('.invalid','.example','.test','.local')) or host in ('example.com','example.org','example.net'):
            raise ValueError('请登记真实原文地址')
        path=local(root,row.get('record'))
        body=path.read_bytes()
        text=''.join(body.decode('utf-8-sig').split())
        quote=''.join(row['excerpt'].split())
        if len(quote)<8 or quote not in text or row['url'] not in text or ''.join(row['locator'].split()) not in text:
            raise ValueError(f'{path.name} 应含原文网址、定位和至少8字符的逐字短摘')
        hashes.append(digest(body))
    return hashes


def visual(item,sources,public):
    where=f"第{item['page']}页素材"
    notes(item,'search choice',where)
    if public:
        notes(item,'visual_query assessment',where)
        if item.get('candidate') not in {k for k,v in sources.items() if v['kind']=='web'}:
            raise ValueError(f'{where} candidate 关联实际查看的公开候选来源，评估后可以不用')


def choice(item,sources,public):
    where=f"第{item['page']}页构图"
    notes(item,'why recheck',where)
    if item.get('relation') not in RELATIONS or item.get('diagram') not in KINDS+['original','table','text','custom']:
        raise ValueError(f'{where} 选择 diagram-selection.md 中的 relation 和 diagram')
    check=item.get('followup')
    if check not in ('covered','researched','fallback'):
        raise ValueError(f'{where} followup 需为 covered/researched/fallback')
    if check=='researched':
        rows=[sources[k] for k in item['sources'] if sources[k].get('round')==2]
        if not any(not public or r['kind']=='web' for r in rows):
            raise ValueError(f'{where} 缺少关联的二次研究来源 round=2')
    if check=='fallback':notes(item,'limit',where)
    if item['diagram'] in KINDS:
        notes(item,'encoding',where)
        if not (Path(__file__).resolve().parents[1]/'references'/'diagram-benchmarks'/(item['diagram']+'.png')).exists():
            raise ValueError(f'{where} 缺少对应图解标杆，检查完整安装包')
