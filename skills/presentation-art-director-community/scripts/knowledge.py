"""Read the local Markdown snapshot or a freshly retrieved PAD_Design_Library.md."""
from pathlib import Path
import re,sys
DEFAULT=Path(__file__).resolve().parents[1]/'references/PAD_Design_Library.md'
def parse(text):
    entries={};seen=set()
    for line in text.splitlines():
        if not line.startswith('|') or line.startswith(('| 代碼','|---')):continue
        cells=[s.strip() for s in line.strip('|').split('|')]
        if len(cells)!=7 or not all(cells):raise ValueError('incomplete entry')
        key,kind,status,tags,rule,avoid,origin=cells
        if not re.fullmatch('[AST][0-9]{3}',key) or {'A':'美學','T':'模板','S':'風格'}[key[0]]!=kind:raise ValueError('category')
        if status not in ('已驗證','參考','停用'):raise ValueError('status')
        canonical=re.sub(r'\s','',rule.casefold())
        if key in entries or canonical in seen:raise ValueError('duplicate')
        entries[key]=cells;seen.add(canonical)
    if not entries:raise ValueError('empty')
    return entries
def rank(text,tags):
    hits=[]
    for row in parse(text).values():
        key,kind,status,topics,*rest=row
        if status=='停用':continue
        terms={s.strip() for s in topics.split(',')}
        overlap=len(terms.intersection(tags))
        if overlap or '全部' in terms:hits.append((overlap,status=='已驗證',row))
    return [item[-1] for item in sorted(hits,reverse=True)]
def validate_update(old,new):
    a,b=parse(old),parse(new)
    if old.split('## 已確認偏好')[1].split('## 可重用')[0]!=new.split('## 已確認偏好')[1].split('## 可重用')[0]:raise ValueError('preference changed')
    if any(b.get(k)!=v for k,v in a.items()):raise ValueError('history changed')
    delta=[b[k] for k in b if k not in a]
    if len({r[1] for r in delta})!=len(delta):raise ValueError('limit')
    if any(r[2]!='參考' or not r[-1].startswith('https://') for r in delta):raise ValueError('unverified status or source')
    return delta
if __name__=='__main__':
    path=Path(sys.argv[1]) if len(sys.argv)>1 else DEFAULT
    for r in rank(path.read_text(encoding='utf-8-sig'),sys.argv[2:]):print(' | '.join(r))
