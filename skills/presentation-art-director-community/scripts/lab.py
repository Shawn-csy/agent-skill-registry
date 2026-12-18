from plates import approved
from layers import *
from hashlib import sha256
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE
from reportlab.pdfgen.canvas import Canvas
from PIL import ImageStat
import json,sys,re,itertools
def check(v,reason):
 if not v:raise ValueError(reason)
def inspect(p):
 seen=set();pics=texts=tables=0
 for n,s in enumerate(p.slides,1):
  check(s.has_notes_slide and s.notes_slide.notes_text_frame.text.strip(),'notes')
  check(len(s._element.xpath('.//a:fld[@type="slidenum"]'))==int(n>1),'folio')
  boxes=[];frames=[];count=0
  for idx,a in enumerate(s.shapes):
   x,y,w,h=[v.pt for v in (a.left,a.top,a.width,a.height)]
   check(min(x,y)>=0 and x+w<=960.1 and y+h<=540.1,('bounds',n,a.name))
   if a.shape_type==13:
    pics+=1
    if not a.name.startswith('Ground / '):frames.append((x,y,w,h))
    check(w*h<960*540*.96 or approved(a,idx),'flatten')
   if a.has_table:tables+=1
   if a.name=="Folio" or not a.has_text_frame or not a.text:continue
   texts+=1;count+=1
   r=a.text_frame.paragraphs[0].runs[0];z=r.font.size.pt
   k=next(k for k,(name,_) in F.items() if name==r.font.name and (k=='i')==bool(r.font.italic) and (k in 'hb')==bool(r.font.bold))
   font=ImageFont.truetype(str(Path(os.getenv('PAD_FONTS','C:/Windows/Fonts'))/F[k][1]),round(z*4))
   width=font.getlength(a.text)/4+len(a.text)*int(r._r.rPr.get('spc','0'))/100
   check(width<=w+1,('overflow',n,a.text))
   boxes.append((x,y+.19*z,x+width,y+1.02*z,a.text))
  check(count>=2,'native')
  for a,b in itertools.combinations(boxes,2):
   dx=min(a[2],b[2])-max(a[0],b[0]);dy=min(a[3],b[3])-max(a[1],b[1])
   check(dx<=-4 or dy<=1,('spacing',n,a[4],b[4]))
  key=tuple(frames)
  if key:check(key not in seen,'repeat');seen.add(key)
 return dict(pages=len(p.slides),pictures=pics,text=texts,tables=tables)
def signature(file):
 with zipfile.ZipFile(file) as z:
  check(not z.testzip(),'CRC')
  result={}
  for k in z.namelist():
   check(not k.endswith(('.bin','.exe')) and 'activeX' not in k,'active content')
   if not k.startswith('ppt/'):continue
   d=z.read(k)
   if k.endswith('.rels'):check(b'TargetMode="External"' not in d,'external')
   if k.endswith('.xml'):d=re.sub(rb'id="\{[a-fA-F0-9-]{36}\}"',b'id="field"',d)
   result[k]=sha256(d).hexdigest()
  return result
def replay(p):
 buf=io.BytesIO();p.save(buf);buf.seek(0);return Presentation(buf)
def chart():
 p=Presentation();s=p.slides.add_slide(p.slide_layouts[6])
 def data(v):
  d=CategoryChartData();d.categories=['A','B'];d.add_series('Lab',v);return d
 s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED,0,0,Pt(400),Pt(300),data([2,4]))
 p=replay(p);p.slides[0].shapes[0].chart.replace_data(data([3,6]))
 a=replay(p).slides[0].shapes[0].chart
 check(list(a.series[0].values)==[3,6] and a.part.chart_workbook.xlsx_part is not None,'chart')
def main():
 lock=OUT/'design-lock.json';baseline={};report={}
 for f in sorted(OUT.glob('*.pptx')):
  sig=signature(f);stats=inspect(Presentation(f));print(f.name,stats)
  canvas=Canvas(str(f.with_suffix('.pdf')),pagesize=(960,540))
  for j in range(1,stats['pages']+1):
   path=f.with_suffix('')/f'{j}.png'
   with Image.open(path) as im:
    check(im.size==(1920,1080) and max(ImageStat.Stat(im).stddev)>16,'blank or size')
    sig[str(j)]=sha256(im.convert('RGB').tobytes()).hexdigest()
   canvas.drawImage(str(path),0,0,960,540);canvas.showPage()
  canvas.save();baseline[f.stem]=sig;report[f.stem]=dict(stats,sha256=sha256(f.read_bytes()).hexdigest())
 check(len(report)>0,'empty')
 if '--freeze' in sys.argv:
  with lock.open('x') as fp:json.dump(baseline,fp,indent=1)
 else:
  old=json.loads(lock.read_text())
  check(old==baseline,[(k,n) for k,v in baseline.items() for n,h in v.items() if old.get(k,{}).get(n)!=h])
 print('LOCK PASS');(OUT/'lab.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':main()



