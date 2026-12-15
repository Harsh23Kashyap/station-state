"""Compare a complete independent run with the saved finite census."""
import json,math,sys
from pathlib import Path
root=Path(__file__).resolve().parent
folder=root/sys.argv[1]
tolerance=json.loads((root/'PROTOCOL.json').read_text())['absolute_tolerance']
maximum=0.0;numeric=0

def compare(a,b,path):
 global maximum,numeric
 assert type(a) is type(b),(path,type(a),type(b))
 if isinstance(a,dict):
  assert a.keys()==b.keys(),path
  for k in a:compare(a[k],b[k],path+'/'+k)
 elif isinstance(a,list):
  assert len(a)==len(b),path
  for i,(x,y) in enumerate(zip(a,b)):compare(x,y,path+'/'+str(i))
 elif isinstance(a,float):
  assert math.isfinite(a) and math.isfinite(b),path
  error=abs(a-b);maximum=max(maximum,error);numeric+=1
  assert error<=tolerance,(path,a,b,error)
 else:assert a==b,(path,a,b)

files=['cases.json','summary.json','audit-selection.json','independent-validation.json']
for name in files:compare(json.loads((root/'first-run'/name).read_text()),json.loads((folder/name).read_text()),name)
terminal=json.loads((folder/'terminal.json').read_text());assert terminal['complete'] is True and terminal['cases']==384
report={'passed':True,'files':files,'numeric_leaves':numeric,'maximum_absolute_difference':maximum,'absolute_tolerance':tolerance,'tolerance_source':'Unchanged prospective PROTOCOL.json','scope':'Complete structural/exact categorical and tolerance-bound numeric comparison; fresh terminal and hashes checked by independent checker. Not a byte-equality claim.'}
(folder/'comparison.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
