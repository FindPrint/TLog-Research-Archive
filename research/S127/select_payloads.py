"""Whitelist public evidence; nested archives preserve large evidence once."""
from pathlib import Path
import json,hashlib,sys,zipfile
R=Path(__file__).resolve().parent.parent

def main():
    pub,ev,priv={},{},{}
    def add(dst,n,p):
        p=p.resolve();assert p.is_file() and p.is_relative_to(R.resolve()) and n not in dst
        dst[n]=p.relative_to(R).as_posix()
    for part in 'ABCDE':
        root=R/part/'public'; pz=list((R/part).glob('*Public.zip')); assert len(pz)==1,pz
        with zipfile.ZipFile(pz[0]) as z:
            for p in sorted(root.glob('*')):
                if not p.is_file():continue
                if p.suffix.lower() in {'.py','.md','.sha256','.txt','.sh','.json','.png','.svg'} or p.name in {'SHA256SUMS','ARCHIVE_SHA256SUMS'}:
                    n=part+'/'+p.name
                    # Explicit inclusion of standalone verified engine in Git, not other large evidence.
                    if p.stat().st_size<220000 or p.name=='TLog_V3_6_4_Universel_Candidate.py':add(pub,n,p)
                    else:
                        found=[k for k in (p.name,'public/'+p.name) if k in z.namelist()]
                        assert len(found)==1 and z.read(found[0])==p.read_bytes(),p
        add(ev,part+'/'+pz[0].name,pz[0])
        bz=list((R/part).glob('*Private.zip'))+list((R/part).glob('*Backup.zip'))
        assert len(bz)==1,bz
        if hashlib.sha256(bz[0].read_bytes()).hexdigest()!=hashlib.sha256(pz[0].read_bytes()).hexdigest():add(priv,part+'/'+bz[0].name,bz[0])
    for n in ['README_S127.md','AUDIT_COORDINATION.json','comparison.png','visualize.py','PROTOCOL_GEOMETRY_FR.md','GEL_GEOMETRY.sha256','README_GEOMETRY_FR.md','SHA256SUMS_GEOMETRY.txt','geometry.py','geometry.png','build_stage.py','select_payloads.py','verify_codeload.py','check_scope.py','prepare_ci.py']:
        add(pub,n,R/'root'/n)
    for n in ['geometry.json','geometry_replay.json']:add(ev,n,R/'root'/n)
    for review in ['review_B','review_D','review_E','review_F','review_C']:
        d=R/'root'/review
        if not d.exists():continue
        for p in sorted(d.glob('*')):
            if p.is_file() and (p.suffix in {'.md','.py','.json','.jsonl','.txt','.sha256'} or p.name=='SHA256SUMS'):
                if review=='review_F' and p.name=='geometry_replay.json':continue
                add(pub if p.stat().st_size<220000 else ev,review+'/'+p.name,p)
    add(pub,'ci_check.json',R/'root/ci_check/unified/candidate_evidence.json')
    assert not set(pub)&set(ev)
    summary=json.loads((R/'root'/'publication_summary.json').read_text())
    Path(sys.argv[1]).write_text(json.dumps(dict(public=pub,evidence_only=ev,private=priv,**summary),sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
