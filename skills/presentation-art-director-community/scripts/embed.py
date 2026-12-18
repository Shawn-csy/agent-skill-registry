"""Embed only fonts used by the ArtBook generator, into new files."""
from winfont import font,validate,check
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from lxml import etree as E
from collections import defaultdict
import re,io
P='{http://schemas.openxmlformats.org/presentationml/2006/main}'
A='{http://schemas.openxmlformats.org/drawingml/2006/main}'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
ID='{'+R+'}id'
PR='ppt/presentation.xml';REL='ppt/_rels/presentation.xml.rels';CT='[Content_Types].xml'
def parts(z):return [E.fromstring(z.read(k)) for k in [PR,REL,CT]]
def used(z):
 found=defaultdict(set)
 for n in z.namelist():
  if not re.fullmatch(r'ppt/slides/slide[0-9]+\.xml',n):continue
  for r in E.fromstring(z.read(n)).iter(A+'rPr'):
   b=r.get('b') in ('1','true');i=r.get('i') in ('1','true')
   style=('regular','italic','bold','boldItalic')[2*b+i]
   for role in ['latin','ea']:
    f=r.find(A+role)
    if f is None:continue
    name=f.get('typeface')
    if role=='ea' and i and not re.search('[一-鿿]',r.getparent().findtext(A+'t','')):continue
    check(name and not name.startswith('+'),'resolve theme first')
    found[name].update(('regular',style))
 # This engine uses Arial and JhengHei for bilingual notes.
 found['Arial'].add('regular');found['Microsoft JhengHei'].add('regular')
 return found
def verify(data,expected):
 with ZipFile(io.BytesIO(data)) as z:
  check(z.testzip() is None,'zip')
  p,r,c=parts(z)
  check(p.get('embedTrueTypeFonts')=='1' and p.get('saveSubsetFonts')=='0','flags')
  check(any(i.get('Extension')=='fntdata' and i.get('ContentType')=='application/x-fontdata' for i in c),'mime')
  ids={x.get('Id'):x.get('Target') for x in r if x.get('Type')==R+'/font'}
  got=defaultdict(set)
  for item in p.find(P+'embeddedFontLst'):
   face=item[0].get('typeface')
   for entry in item[1:]:
    style=E.QName(entry).localname
    payload=z.read('ppt/'+ids.pop(entry.get(ID)))
    check(payload==font(face,style),'wrong font')
    validate(payload);got[face].add(style)
  check(not ids and got==expected,'coverage')
 return {f:sorted(s) for f,s in got.items()}
def embed(src,dest):
 dest=Path(dest);check(not dest.exists(),'use a new destination')
 buf=io.BytesIO()
 with ZipFile(src) as z,ZipFile(buf,'w',ZIP_DEFLATED,compresslevel=4) as out:
  p,r,c=parts(z);expected=used(z)
  check(p.find(P+'embeddedFontLst') is None and not any(k.startswith('ppt/fonts/') for k in z.namelist()),'already embedded')
  p.set('embedTrueTypeFonts','1');p.set('saveSubsetFonts','0')
  root=E.Element(P+'embeddedFontLst')
  p.insert(p.index(p.find(P+'notesSz'))+1,root)
  c.insert(0,E.Element(E.QName(c).namespace and '{'+E.QName(c).namespace+'}Default',Extension='fntdata',ContentType='application/x-fontdata'))
  count=0
  for face in sorted(expected):
   item=E.SubElement(root,P+'embeddedFont')
   E.SubElement(item,P+'font',typeface=face)
   for style in ('regular','bold','italic','boldItalic'):
    if style not in expected[face]:continue
    count+=1;rid='rFont'+str(count);target='fonts/font%d.fntdata'%count
    check(all(x.get('Id')!=rid for x in r),'id collision')
    E.SubElement(item,P+style,{ID:rid})
    E.SubElement(r,r[0].tag,Id=rid,Type=R+'/font',Target=target)
    out.writestr('ppt/'+target,font(face,style))
  for n in z.namelist():
   if n not in (PR,REL,CT):out.writestr(n,z.read(n))
  for n,x in zip([PR,REL,CT],[p,r,c]):out.writestr(n,E.tostring(x,encoding='UTF-8',xml_declaration=True,standalone=True))
 data=buf.getvalue();record=verify(data,expected)
 dest.parent.mkdir(parents=True,exist_ok=True)
 with dest.open('xb') as f:f.write(data)
 return record
if __name__=='__main__':
 import sys
 print(embed(*sys.argv[1:]))
