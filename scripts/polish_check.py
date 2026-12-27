"""Compare matching PowerPoint exports and check per-slide review coverage."""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageChops


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def manifest(folder):
    meta = read(folder / 'render.json')
    count = meta['pages']
    if type(count) is not int or count < 1:
        raise ValueError('无有效页数')
    expected = {f'slide-{n:03}.png' for n in range(1, count + 1)}
    if {p.name for p in folder.glob('slide-*.png')} != expected:
        raise ValueError(f'{folder}：预览缺页或混有其他批次')
    return count, (meta['width'], meta['height'])


def audit(before, after, review):
    if before.resolve() == after.resolve():
        raise ValueError('两轮必须使用不同目录')
    count, size = manifest(before)
    if manifest(after) != (count, size):
        raise ValueError('两轮页数或尺寸不一致，请先确认对应关系')
    if not isinstance(review, list) or len(review) != count:
        raise ValueError('复审须为每页一条的 JSON 数组')
    rows, issues = [], []
    for n, item in enumerate(review, 1):
        if not isinstance(item, dict) or type(item.get('page')) is not int or item['page'] != n:
            raise ValueError(f'第{n}页：复审页码缺失、重复或错序')
        name = f'slide-{n:03}.png'
        with Image.open(before / name) as a, Image.open(after / name) as b:
            if a.size != size or b.size != size:
                raise ValueError(f'{name} 与导出尺寸不符')
            diff = ImageChops.difference(a.convert('RGB'), b.convert('RGB'))
        bounds = diff.getbbox()
        hist = diff.convert('RGB').getchannel('R')
        for channel in ('G', 'B'):
            hist = ImageChops.lighter(hist, diff.getchannel(channel))
        ratio = 1 - hist.histogram()[0] / (size[0] * size[1])
        for key in ('focus', 'observation', 'decision', 'result'):
            if not isinstance(item.get(key), str) or not item[key].strip():
                issues.append(f'{n}：缺少 {key}')
        if item.get('action') != ('修改' if bounds else '保留'):
            issues.append(f'{n}：修改/保留与实际画面不一致')
        rows.append(dict(page=n, changed=bool(bounds), bbox=bounds, percent=round(100 * ratio, 5)))
    changed = sum(row['changed'] for row in rows)
    attention = []
    if changed <= count / 2:
        attention.append('至少半数页面未变，回看保留理由及各类代表页，不为达标而改动')
    if len({item.get('observation','') for item in review if isinstance(item.get('observation',''),str)}) < count:
        attention.append('观察记录重复，逐页复核是否确实适用')
    return dict(pages=rows, changed=changed, issues=issues, attention=attention)


def main():
    ap = argparse.ArgumentParser(description='核对两轮逐页 PNG 和复审记录，不评价美观')
    ap.add_argument('before', type=Path)
    ap.add_argument('after', type=Path)
    ap.add_argument('--review', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    try:
        report = audit(args.before, args.after, read(args.review))
        if args.out.suffix.lower() != '.json':
            raise ValueError('报告须为新的 JSON 文件')
        with args.out.open('x', encoding='utf8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        ap.error(str(exc))
    print(f"变化 {report['changed']}/{len(report['pages'])} 页", *report['issues'], *report['attention'], sep='\n')
    return 1 if report['issues'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
