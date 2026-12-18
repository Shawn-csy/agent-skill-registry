"""Art direction inputs come from the brief and visual review, not a filename."""
from dataclasses import dataclass
from engine import ROOT,Pt,rgb,Image
@dataclass(frozen=True)
class Brief:
    purpose:str='' # material, setting, light, story, or empty
    locked:bool=False
    effective:bool=False
    problem:str=''
    dense:bool=False
    busy:bool=False
    clear_zone:bool=True
    asset_ready:bool=False

def choose(b):
    if b.locked:
        return ('review' if b.problem else 'keep','locked reference')
    if b.effective and not b.problem.strip():
        return 'keep','no defect identified'
    if b.dense or b.busy or not b.purpose:
        return 'solid','protect hierarchy'
    if not b.clear_zone:
        return 'review','revise focal point or contrast before applying'
    if b.purpose=='light':
        return 'gradient','direct the eye without adding subject matter'
    kind={'material':'texture','setting':'scene','story':'composite'}[b.purpose]
    if not b.asset_ready:
        return 'source','find or generate a text-free '+kind
    return kind,'support '+b.purpose

def apply(book,brief,*,asset=None,colors=(),focus=(.5,.5),angle=0):
    kind,reason=choose(brief)
    s=book.s
    if kind=='keep':return kind
    if kind in ('review','source'):raise ValueError(reason)
    if any(a.name.startswith('Ground / ') for a in s.shapes):
        raise ValueError('use a fresh page copy, never stack background plates')
    if kind in ('solid','gradient'):
        f=s.background.fill
        if kind=='solid':
            c=rgb(colors[0]);f.solid();f.fore_color.rgb=c
        else:
            a,b=map(rgb,colors);f.gradient();f.gradient_angle=angle
            for stop,c in zip(f.gradient_stops,[a,b]):stop.color.rgb=c
        return kind
    if not asset or not all(0<=u<=1 for u in focus):raise ValueError('asset or focus')
    root=(ROOT/'assets').resolve();path=(root/asset).resolve()
    if path.parent!=root or path.suffix.lower() not in ('.png','.jpg','.jpeg'):raise ValueError('local raster assets only')
    with Image.open(path) as im:r=im.width/im.height
    a=s.shapes.add_picture(str(path),0,0,Pt(960),Pt(540))
    a.name='Ground / '+kind+' / '+path.name
    delta=1-min(r/(16/9),(16/9)/r)
    if r>16/9:a.crop_left=delta*focus[0];a.crop_right=delta*(1-focus[0])
    else:a.crop_top=delta*focus[1];a.crop_bottom=delta*(1-focus[1])
    s.shapes._spTree.insert(2,a._element)
    return kind
