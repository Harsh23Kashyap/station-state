"""Verify exact runtime inventory, protected research and site data projections."""
import hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parent
manifest=json.loads((root/'WEBSITE_RELEASE.json').read_text())
actual={str(p.relative_to(root)) for p in (root/'site').rglob('*') if p.is_file()}
assert set(manifest)==actual
for name,digest in manifest.items():assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest,name
seal=json.loads((root/'SCIENTIFIC_SEAL.json').read_text())
for name,digest in seal.items():assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest,name
assert not any(p.suffix.lower() in ['.pdf','.bin'] for p in root.rglob('*') if '.git' not in p.parts)
print(json.dumps({'passed':True,'runtime_files':len(actual),'scientific_seals':len(seal)}))
