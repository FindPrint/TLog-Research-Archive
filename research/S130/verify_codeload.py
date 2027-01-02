import json,hashlib,zipfile,sys
from pathlib import Path
p=Path(__file__).resolve().parent;e=json.loads((p/'expected.json').read_text())
with zipfile.ZipFile(sys.argv[1]) as z:
 pre=z.namelist()[0];assert pre.endswith('/');f={n[len(pre):]:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if not n.endswith('/')}
 assert f==e
print(json.dumps(dict(files=len(f),all_byte_exact=True,manifest_sha256=f['MANIFEST_PUBLICATION.sha256'])))
