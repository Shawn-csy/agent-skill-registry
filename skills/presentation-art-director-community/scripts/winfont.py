"""Full editable document embedding via Microsoft T2Embed. Windows only."""
import ctypes as c,struct,io
from ctypes import wintypes as w
from functools import lru_cache
g=c.WinDLL('gdi32',winmode=0x800)
dll=c.WinDLL('t2embed',winmode=0x800)
H=c.c_void_p; U=c.c_uint32
for name in ['CreateCompatibleDC','CreateFontW','SelectObject']:getattr(g,name).restype=H
callback=c.WINFUNCTYPE(U,H,H,U)
def check(ok,msg):
 if not ok:raise ValueError(msg)
def validate(data):
 check(len(data)>82 and struct.unpack_from('<I',data)[0]==len(data) and data[34:36]==b'LP','EOT header')
 check(struct.unpack_from('<H',data,32)[0]&0xF in (0,8),'non-editable fsType')
 stream=io.BytesIO(data)
 @callback
 def read(_,ptr,n):
  chunk=stream.read(n);c.memmove(ptr,chunk,len(chunk));return len(chunk)
 priv,status=U(),U()
 rc=dll.TTGetEmbeddedFontInfo(0,c.byref(priv),8,c.byref(status),read,None,None)
 check(rc in (0,270) and priv.value in (2,3),('readback',rc,priv.value))
 return priv.value
@lru_cache(maxsize=12)
def font(face,style):
 dc=H(g.CreateCompatibleDC(None));bold=style in ('bold','boldItalic');italic=style in ('italic','boldItalic')
 hf=H(g.CreateFontW(-32,0,0,0,700 if bold else 400,int(italic),0,0,1,4,0,0,0,c.c_wchar_p(face)))
 old=H(g.SelectObject(dc,hf))
 try:
  name=c.create_unicode_buffer(128);g.GetTextFaceW(dc,128,name)
  check(name.value.casefold()==face.casefold() or (face=='Microsoft JhengHei' and name.value=='微軟正黑體'),('substitution',face,name.value))
  priv,status=U(),U()
  rc=dll.TTGetEmbeddingType(dc,c.byref(priv))
  check(rc==0 and priv.value in (2,3),(face,'permission',rc,priv.value))
  buf=io.BytesIO()
  @callback
  def write(_,ptr,n):return buf.write(c.string_at(ptr,n))
  rc=dll.TTEmbedFont(dc,0,1,c.byref(priv),c.byref(status),write,None,None,0,0,None)
  check(rc==0,(face,'embed',rc,priv.value))
  data=buf.getvalue()
  # Match the EOT wrapper to the existing English family in the font.
  # Do not modify the protected payload or the font permissions.
  if face=='Microsoft JhengHei' and data[8:12]==struct.pack('<I',0x20002):
   size=struct.unpack_from('<H',data,82)[0]
   if data[84:84+size].decode('utf-16-le').rstrip(chr(0))=='微軟正黑體':
    label=(face+chr(0)).encode('utf-16-le')
    check(face.encode('utf-16-le') in data[84+size:300],'missing English alias')
    data=struct.pack('<I',len(data)-size+len(label))+data[4:82]+struct.pack('<H',len(label))+label+data[84+size:]
  check((int.from_bytes(data[28:32],'little')>=600)==bold and bool(data[27])==italic,(face,'synthesized style',style))
  validate(data)
  return data
 finally:
  g.SelectObject(dc,old);g.DeleteObject(hf);g.DeleteDC(dc)




