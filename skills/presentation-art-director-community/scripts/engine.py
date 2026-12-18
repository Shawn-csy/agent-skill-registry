from pathlib import Path
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR,MSO_AUTO_SIZE
from pptx.oxml.xmlchemy import OxmlElement
from pptx.oxml.ns import qn
from PIL import Image,ImageFont
from lxml import etree as E
from uuid import uuid4
import os,io,zipfile
ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.getenv('PAD_OUT','outputs'))
OUT.mkdir(exist_ok=True,parents=True)
rgb=RGBColor.from_string
F={'g':('Georgia','georgia.ttf'),'i':('Georgia','georgiai.ttf'),'d':('Impact','impact.ttf'),'a':('Arial','arial.ttf'),'b':('Arial','arialbd.ttf'),'c':('Microsoft JhengHei','msjh.ttc'),'h':('Microsoft JhengHei','msjhbd.ttc')}
class Book:
 def __init__(self,name,key,palette,head):
  if any(not v or not all(c.isalnum() or c in '-_ ' for c in v) for v in (name,key)):raise ValueError('unsafe file name')
  self.name,self.key,self.palette,self.head=name,key,palette,head
  self.p=Presentation()
  self.p.slide_width,self.p.slide_height=Pt(960),Pt(540)
  self.p.slide_master._element.cSld.set('name',name)
  self.p.slide_layouts[6].name=name+' / Editorial'
  self.p.core_properties.title=name.replace('_',' ')
  self.p.core_properties.author='Presentation Art Director'
 def page(self,bg,note,folio=None):
  self.s=s=self.p.slides.add_slide(self.p.slide_layouts[6])
  f=s.background.fill; f.solid();f.fore_color.rgb=rgb(bg)
  s.notes_slide.notes_text_frame.text=note
  if folio:
   x,y,col=folio
   a=self.t(str(len(self.p.slides)),x,y,11,col,'b')
   r=a.text_frame.paragraphs[0].runs[0]._r
   r.tag=qn('a:fld');r.set('type','slidenum');r.set('id','{'+str(uuid4()).upper()+'}');a.name='Folio'
 def t(self,v,x,y,z,col,k='c',limit=None):
  face,file=F[k];font=ImageFont.truetype(str(Path(os.getenv('PAD_FONTS','C:/Windows/Fonts'))/file),round(z*4))
  ink=font.getlength(v)/4
  cap=min(960-x,limit or 960)
  if ink>cap+1:raise ValueError((v,ink,cap))
  a=self.s.shapes.add_textbox(Pt(x),Pt(y),Pt(min(cap,ink*1.04+6)),Pt(z*1.28))
  a.name=('Headline ' if z>=30 else 'Copy ')+v[:18]
  f=a.text_frame;f.margin_left=f.margin_right=f.margin_top=f.margin_bottom=0
  f.word_wrap=False;f.auto_size=MSO_AUTO_SIZE.NONE;f.vertical_anchor=MSO_ANCHOR.TOP
  p=f.paragraphs[0];p.space_before=p.space_after=Pt(0)
  r=p.add_run();r.text=v;r.font.name=face;r.font.size=Pt(z);r.font.bold=k in 'bh';r.font.italic=k=='i';r.font.color.rgb=rgb(col)
  ea=OxmlElement('a:ea');ea.set('typeface','Microsoft JhengHei');r._r.rPr.append(ea)
  return a
 def pic(self,i,x,y,w,h,focus=.5):
  path=ROOT/'assets'/f'{self.key}{i}.png'
  with Image.open(path) as im:ratio=im.width/im.height
  a=self.s.shapes.add_picture(str(path),Pt(x),Pt(y),Pt(w),Pt(h))
  a.name=f'Photo {self.key} {i}'
  cut=1-min(w/h/ratio,ratio*h/w)
  if w/h<ratio:a.crop_left=cut*focus;a.crop_right=cut*(1-focus)
  else:a.crop_top=cut*focus;a.crop_bottom=cut*(1-focus)
 def save(self):
  b=io.BytesIO();self.p.save(b)
  with zipfile.ZipFile(b) as src,zipfile.ZipFile(OUT/(self.name+'.pptx'),'w',8) as out:
   for n in src.namelist():
    if n.startswith('ppt/printerSettings/'):continue
    data=src.read(n)
    if n in ('[Content_Types].xml','ppt/_rels/presentation.xml.rels'):
     root=E.fromstring(data)
     for child in list(root):
      if 'printerSettings' in str(child.attrib):root.remove(child)
     data=E.tostring(root,encoding='UTF-8',xml_declaration=True)
    if n=='ppt/theme/theme1.xml':
     root=E.fromstring(data);root.set('name',self.name)
     for j,c in enumerate(self.palette,1):root.find('.//'+qn('a:accent'+str(j)))[0].set('val',c)
     for kind,k in [('majorFont',self.head),('minorFont','a')]:
      obj=root.find('.//'+qn('a:'+kind));obj.find(qn('a:latin')).set('typeface',F[k][0])
      for a in obj:
       if a.get('script')=='Hant':a.set('typeface','Microsoft JhengHei')
     data=E.tostring(root,encoding='UTF-8',xml_declaration=True)
    out.writestr(n,data)

