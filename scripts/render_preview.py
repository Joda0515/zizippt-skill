"""Export native PNGs using desktop PowerPoint, without changing the source."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
from PIL import Image, ImageDraw

EXPORT = r'''
$ErrorActionPreference='Stop'
$app=New-Object -ComObject PowerPoint.Application
$deck=$null
try {
    $deck=$app.Presentations.Open($env:ZIZI_INPUT,-1,0,0)
    $width=1600
    $height=[int][Math]::Round($width*$deck.PageSetup.SlideHeight/$deck.PageSetup.SlideWidth)
    $warnings=@()
    for($n=1; $n -le $deck.Slides.Count; $n++){
        $slide=$deck.Slides.Item($n)
        $slide.Export((Join-Path $env:ZIZI_OUTPUT ('slide-{0:000}.png' -f $n)),'PNG',$width,$height)
        foreach($s in $slide.Shapes){
            if($s.HasTextFrame -and $s.TextFrame.HasText){
                $t=$s.TextFrame.TextRange
                if($t.BoundWidth -gt $s.Width+2 -or $t.BoundHeight -gt $s.Height+2){
                    $warnings+=@{page=$n;shape=$s.Id;name=$s.Name;widthDeltaPt=($t.BoundWidth-$s.Width);heightDeltaPt=($t.BoundHeight-$s.Height)}
                }
            }
        }
    }
    $r=@{pages=$deck.Slides.Count;width=$width;height=$height;warnings=$warnings}
    [IO.File]::WriteAllText((Join-Path $env:ZIZI_OUTPUT 'render.json'),($r | ConvertTo-Json -Depth 4),[Text.Encoding]::UTF8)
} finally {
    if($deck){$deck.Close()}
    [void][Runtime.InteropServices.Marshal]::ReleaseComObject($app)
}
'''


def main():
    parser=argparse.ArgumentParser(description='导出 PowerPoint 成稿原页 PNG 和总览')
    parser.add_argument('pptx',type=Path)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    source=args.pptx.resolve(); dest=args.out.resolve()
    if os.name!='nt':parser.error('此导出路径需要 Windows 和桌面 PowerPoint')
    if not source.is_file() or source.suffix.lower()!='.pptx':parser.error('请选择现有的 PPTX')
    dest.mkdir(parents=True,exist_ok=True)
    if any(dest.iterdir()):parser.error('请指定空的预览目录，避免覆盖旧稿')
    original=hashlib.sha256(source.read_bytes()).hexdigest()
    env=dict(os.environ,ZIZI_INPUT=str(source),ZIZI_OUTPUT=str(dest))
    subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',EXPORT],env=env,check=True)
    report=json.loads((dest/'render.json').read_text(encoding='utf-8-sig'))
    if hashlib.sha256(source.read_bytes()).hexdigest()!=original:
        parser.error('渲染期间文稿已变化，请另用新目录重新导出')
    report['source_sha256']=original
    report['png_sha256']={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in dest.glob('slide-*.png')}
    (dest/'render.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    n=report['pages']; cols=1 if n<=3 else 2 if n<=10 else 3
    w=900 if cols==1 else 640 if cols==2 else 480
    h=round(w*report['height']/report['width'])
    for first in range(0,n,24):
        count=min(24,n-first); board=Image.new('RGB',((w+16)*cols,((count+cols-1)//cols)*(h+36)),'#E5F0FA')
        draw=ImageDraw.Draw(board)
        for j in range(count):
            i=first+j+1; x=j%cols*(w+16)+8; y=j//cols*(h+36)
            with Image.open(dest/f'slide-{i:03}.png') as im:
                if im.size!=(report['width'],report['height']):raise ValueError('预览分辨率不一致')
                board.paste(im.convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(x,y+24))
            draw.text((x,y+5),f'{i:02} / {n:02}',fill='#123B68')
        board.save(dest/('总览.png' if n<=24 else f'总览-{first//24+1:02}.png'))
    print(f"{n} 页；外层文字框尺寸提示 {len(report['warnings'])} 项；输出：{dest}")


if __name__=='__main__':main()
