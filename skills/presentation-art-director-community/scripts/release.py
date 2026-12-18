"""Build in a fresh private directory. Publish only PowerPoint and PDF."""
import os,sys,subprocess,json,tempfile,shutil
from pathlib import Path
from PIL import Image
from hashlib import sha256
from embed import embed,check
BASE=Path(__file__).resolve().parent
def release(source,destination,locked=False):
 source=Path(source).resolve();destination=Path(destination).resolve()
 files=sorted(source.glob('*.pptx'))
 check(files and source!=destination,'separate staging from delivery')
 destination.mkdir(parents=True,exist_ok=True)
 for f in files:
  for ext in ('.pptx','.pdf'):check(not (destination/(f.stem+ext)).exists(),'use an empty release directory')
 with tempfile.TemporaryDirectory(dir=source) as tmp:
  tmp=Path(tmp)
  records={f.stem:embed(f,tmp/f.name) for f in files}
  env=dict(os.environ,PAD_OUT=str(tmp))
  subprocess.run(['node',str(BASE/'render.mjs')],check=True,env=env)
  from reportlab.pdfgen.canvas import Canvas
  from pptx import Presentation
  for f in files:
   n=len(Presentation(tmp/f.name).slides)
   pdf=Canvas(str(tmp/(f.stem+'.pdf')),pagesize=(960,540))
   for j in range(1,n+1):
    png=tmp/f.stem/(str(j)+'.png')
    with Image.open(png) as im:
     check(im.size==(1920,1080),'render dimensions')
     if locked:
      with Image.open(source/f.stem/png.name) as old:
       check(old.convert('RGB').tobytes()==im.convert('RGB').tobytes(),(f.stem,j,'pixel drift'))
    pdf.drawImage(str(png),0,0,960,540);pdf.showPage()
   pdf.save()
   print(f.stem,'pages',n,records[f.stem],'PPTX SHA256',sha256((tmp/f.name).read_bytes()).hexdigest())
  for f in files:
   for ext in ('.pptx','.pdf'):
    path=tmp/(f.stem+ext);shutil.copyfile(path,destination/path.name)
if __name__=='__main__':release(sys.argv[1],sys.argv[2],'--locked' in sys.argv)
