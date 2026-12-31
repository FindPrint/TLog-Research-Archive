"""Package bounded synthetic-only evidence; do not include refused path witnesses."""
from pathlib import Path
import hashlib,json,zipfile
P=Path(__file__).resolve().parent
R=P/'R2'
def digest(data):return hashlib.sha256(data).hexdigest()
audit=json.loads((R/'SVG_AUDIT.json').read_text())
assert audit['candidate_sha256']=='45a3bcef40910374855a9bab8c056e0fe4353e393354a05bf5f39878288d8880'
assert hashlib.sha256((R/'TLog_V3_4_5_Universel_Candidate.py').read_bytes()).hexdigest()==audit['candidate_sha256']
files={}
def add(src,dst=None):
    assert src.is_file() and not src.is_symlink(),src
    key=dst or str(src.relative_to(P))
    assert key not in files
    files[key]=src.read_bytes()
for n in ['README_S103_A.md','GUIDE_FR.md','PROTOCOL.md','PROTOCOL_R1.md','PROTOCOL_R2.md','PRE_EXECUTION.sha256','PRE_R1.sha256','PRE_R2.sha256','PRE_R2_FINAL_TEST.sha256','build_candidate.py','svg_fragment.py','test_svg_export.py','package.py','FIXTURE_JOINT.json']:
    add(P/n)
for n in ['TLog_V3_4_5_Universel_Candidate.py','VERIFY.json','UNIFIED.json','UNIFIED.log','SELFTEST.json','SELFTEST.log','SVG_AUDIT.json','AUDIT_FINAL.log','AST_AUDIT.json']:
    add(R/n,n)
for stem in ['single','joint']:
    for n in [f'{stem}_request.json',f'{stem}_json.json']:
        add(R/'evidence_final'/n,f'evidence/{n}')
    for dirname in [stem+'_figures',stem+'_replay']:
        for p in sorted((R/'evidence_final'/dirname).iterdir()):
            add(p,f'evidence/{dirname}/{p.name}')
for filename in ['refused_scale.json','refused_joint.json']:
    add(R/'evidence_final'/filename, 'evidence/'+filename)
for dirname in ['refused_scale_figures','refused_joint_figures']:
    for p in sorted((R/'evidence_final'/dirname).iterdir()):
        add(p,f'evidence/{dirname}/{p.name}')
for n in ['001_support.png','002_champs.png','006_nuls.png','012_signes.png','016_echelles.png']:
    add(R/'previews'/n,'previews/'+n)
for p in sorted((P/'revisions').iterdir()):
    add(p)
for n in ['R0/UNIFIED.json','R0/SELFTEST_INTERRUPTED.log','R0/AUDIT_INTERRUPTED.log','R1/UNIFIED.json','R1/VERIFY.json','R1/SELFTEST.log','R1/AUDIT.log']:
    add(P/n)
manifest=''.join(f'{digest(v)}  {n}\n' for n,v in sorted(files.items())).encode()
(P/'MANIFEST.sha256').write_bytes(manifest)
archive=P/'S103_A_H8_SVG_Export_Public.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for n,b in sorted({**files,'MANIFEST.sha256':manifest}.items()):
        item=zipfile.ZipInfo(n,(2026,12,31,0,0,0));item.compress_type=zipfile.ZIP_DEFLATED;z.writestr(item,b)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert set(z.namelist())==set(files)|{'MANIFEST.sha256'}
    for n,b in files.items():assert digest(z.read(n))==digest(b)
print(json.dumps({'payloads':len(files),'bytes':archive.stat().st_size,'sha256':digest(archive.read_bytes())}))
