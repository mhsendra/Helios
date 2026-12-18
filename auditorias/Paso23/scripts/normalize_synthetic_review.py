import json
from pathlib import Path
R=Path(__file__).parents[1]
for p in (R/'synthetic_dataset/annotations').glob('*.json'):
 s=json.loads(p.read_text(encoding='utf-8'));changed=False
 for group in ('facets','elements','uncertainties'):
  for x in s.get(group,[]):
   if 'status' not in x.get('review_status',{}):x['review_status']={'status':'not_reviewed'};changed=True
 if changed:p.write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
