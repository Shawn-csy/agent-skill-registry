from engine import *
class ArtBook(Book):
 def art(self,id,x,y,w,angle=0):
  if not id or not all(c.isalnum() or c in '_-' for c in id):raise ValueError('asset id')
  path=ROOT/'assets'/(id+'.png')
  with Image.open(path) as im:
   if ('A' not in im.getbands() or im.getchannel('A').getextrema()[0]!=0):raise ValueError('Expected transparent foreground')
  a=self.s.shapes.add_picture(str(path),Pt(x),Pt(y),Pt(w),None)
  a.name='Cutout / '+id
  a.rotation=angle
  return a
 def roundphoto(self,i,x,y,d):
  self.pic(i,x,y,d,d)
  a=self.s.shapes[-1]
  a._element.spPr.find(qn('a:prstGeom')).set('prst','ellipse')
  return a
 def save(self):
  for s in self.p.slides:
   for a in list(s.shapes):
    if a.name=='Folio':s.shapes._spTree.append(a._element)
  super().save()

 def label(self,v,x,y,z,col,space=1.8,k='b'):
  a=self.t(v,x,y,z,col,k)
  a.width=min(Pt(960-x),a.width+Pt(len(v)*space))
  a.text_frame.paragraphs[0].runs[0]._r.rPr.set('spc',str(round(space*100)))
  return a
 def window(self,i,x,y,w,h,focus=.5,mask='round2SameRect'):
  self.pic(i,x,y,w,h,focus)
  a=self.s.shapes[-1]
  geo=a._element.spPr.find(qn('a:prstGeom'));geo.set('prst',mask)
  if mask=='round2SameRect':
   for key,val in [('adj1',50000),('adj2',0)]:
    g=OxmlElement('a:gd');g.set('name',key);g.set('fmla','val '+str(val));geo[0].append(g)
  return a
