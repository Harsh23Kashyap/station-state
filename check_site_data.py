"""Independently compare every released projection against sealed evidence."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
original = json.loads((root / 'first-run/cases.json').read_text())
index = json.loads((root / 'site/data/index.json').read_text())
assert len(index['cases']) == len(original) == 384
assert len({row['id'] for row in index['cases']}) == 384
for source, row in zip(original, index['cases']):
    body = (root / 'site/data' / row['path']).read_bytes()
    assert hashlib.sha256(body).hexdigest() == row['sha256']
    assert json.loads(body) == source
    for key in ('id', 'layout', 'model', 'amplitude', 'beta', 'mean_absolute_error'):
        assert row[key] == source[key]
    assert row['audit'] == ('conditional_audit' in source)
assert index['summary'] == json.loads((root / 'first-run/summary.json').read_text())
assert index['audit_selection'] == json.loads((root / 'first-run/audit-selection.json').read_text())
assert index['default_case'] == index['audit_selection'][0]
print('PASS: all 384 case bodies, index fields, hashes, summary and 12 audit flags match saved evidence.')
