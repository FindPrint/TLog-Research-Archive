"""S131 explicit scope: checked public ZIPs, source-safe D aggregate, root audits."""
from pathlib import Path
import json,zipfile,sys,hashlib
R=Path(__file__).resolve().parent.parent
pub={};ev={};priv={}
def add(dst,n,p):
    p=p.resolve()
    assert p.is_file() and p.is_relative_to(R.resolve()) and n not in dst
    dst[n]=p.relative_to(R).as_posix()
for part in 'ABCDE':
    root=R/part/'public';archives=list((R/part).glob('*Public.zip'));assert len(archives)==1
    z=zipfile.ZipFile(archives[0]);assert z.testzip() is None
    for p in sorted(root.rglob('*')):
        if not p.is_file() or '__pycache__' in p.parts:continue
        rel=p.relative_to(root).as_posix()
        match=[x for x in (rel,'public/'+rel) if x in z.namelist()]
        assert match and z.read(match[0])==p.read_bytes(),(part,rel)
        # Keep large evidence in nested release, not git.
        if p.stat().st_size<220000:add(pub,part+'/'+rel,p)
    add(ev,part+'/'+archives[0].name,archives[0])
    archives=list((R/part).glob('*Private.zip'))+list((R/part).glob('*Backup.zip'));assert len(archives)==1
    add(priv,part+'/'+archives[0].name,archives[0])
for n in ['README_S131.md','AUDIT_COORDINATION.json','build_stage.py','select_payloads.py','verify_codeload.py','check_scope.py','verify_v365.json']:
    add(pub,n,R/'root'/n)
for part in ['F','review_A','review_B','review_C','review_D','review_F','visuals']:
    for p in sorted((R/'root'/part).glob('*')):
        if not p.is_file() or p.suffix=='.pyc':continue
        add(pub if p.stat().st_size<220000 else ev,part+'/'+p.name,p)
# Includes D metadata selection and source hashes but no individual observations/predictions.
allowed={'CORE.sha256','GEL.sha256','PROTOCOL.md','README_S131_D_FR.md','SELECTION.sha256','SHA256SUMS.txt','aggregate_scores.csv','audit.json','audit.py','fetch_source.py','replay_verification.json','results.json','selection.json','source_digests.json','study.py'}
assert {n.split('/',1)[1] for n in pub if n.startswith('D/')}==allowed
summary=json.loads((R/'root/publication_summary.json').read_text())
Path(sys.argv[1]).write_text(json.dumps(dict(public=pub,evidence_only=ev,private=priv,**summary),indent=2,sort_keys=True)+'\n')
