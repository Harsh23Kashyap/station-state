"""Publish a minimal index and hash-bound, unchanged saved case bodies."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'site' / 'data'

def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False) + '\n').encode()

def build():
    cases = json.loads((ROOT / 'first-run/cases.json').read_text())
    audits = json.loads((ROOT / 'first-run/audit-selection.json').read_text())
    DATA.mkdir(parents=True, exist_ok=True)
    rows = []
    for case in cases:
        body = encode(case)
        path = 'cases/' + case['id'] + '.json'
        destination = DATA / path
        destination.parent.mkdir(exist_ok=True)
        destination.write_bytes(body)
        rows.append({key: case[key] for key in ('id', 'layout', 'model', 'amplitude', 'beta', 'mean_absolute_error')})
        rows[-1].update(path=path, sha256=hashlib.sha256(body).hexdigest(), audit=case['id'] in audits)
    summary = json.loads((ROOT / 'first-run/summary.json').read_text())
    index = dict(cases=rows, summary=summary, audit_selection=audits,
                 default_case=next(identifier for identifier in audits if next(c for c in cases if c['id'] == identifier)['amplitude'] > 0),
                 source='https://sites.insead.edu/facultyresearch/research/doc.cfm?did=55916',
                 source_version='INSEAD working paper 2015/08/TOM, January 26, 2015',
                 scope='Authored finite census; not fitted field data or a replication of empirical ridership.')
    (DATA / 'index.json').write_bytes(encode(index))
    print(f'Built {len(rows)} saved cases, {len(audits)} prospective conditional audits.')

if __name__ == '__main__':
    build()
