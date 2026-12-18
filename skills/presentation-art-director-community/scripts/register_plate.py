"""Run only after human or model inspection of the actual text-free artwork."""
from engine import ROOT
import sys,json
from hashlib import sha256
def register(kind,name):
 if kind not in ('scene','texture','composite'):raise ValueError(kind)
 p=(ROOT/'assets'/name).resolve()
 if p.parent!=(ROOT/'assets').resolve() or p.suffix.lower() not in ('.png','.jpg','.jpeg'):raise ValueError(name)
 path=ROOT/'references/plates.json'
 data=json.loads(path.read_text('utf8')) if path.exists() else {}
 data['Ground / '+kind+' / '+p.name]=sha256(p.read_bytes()).hexdigest()
 path.write_text(json.dumps(data,indent=2),encoding='utf8')
if __name__=='__main__':register(*sys.argv[1:])
