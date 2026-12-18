from engine import ROOT
from hashlib import sha256
import json
def approved(a,index):
    if index or not a.name.startswith('Ground / '):return False
    register=json.loads((ROOT/'references/plates.json').read_text('utf8'))
    return register.get(a.name)==sha256(a.image.blob).hexdigest()
