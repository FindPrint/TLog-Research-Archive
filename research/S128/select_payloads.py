"""Whitelist public evidence; nested archives preserve large synthetic results once."""
from pathlib import Path
import json,hashlib,sys,zipfile
R=Path(__file__).resolve().parent.parent

def main():
 pub,ev,priv={},{},{}
 def add(dst,n,p):
    p=p.resolve();assert p.is_file() and p.is_relative_to(R.resolve()) and n not in dst
    dst[n]=p.relative_to(R).as_posix()
 for part in 'ABCDEH':
    root=R/part/'public';pz=list((R/part).glob('*Public.zip'));assert len(pz)==1,pz
    with zipfile.ZipFile(pz[0]) as z:
        for p in sorted(root.glob('*')):
            if not p.is_file():continue
            if p.suffix.lower() in {'.py','.md','.sha256','.txt','.sh','.json','.png','.svg'} or p.name in {'SHA256SUMS','ARCHIVE_SHA256SUMS'}:
                n=part+'/'+p.name
                if p.stat().st_size<220000:add(pub,n,p)
                else:
                    found=[k for k in (p.name,'public/'+p.name) if k in z.namelist()]
                    assert len(found)==1 and z.read(found[0])==p.read_bytes(),p
    add(ev,part+'/'+pz[0].name,pz[0])
    bz=list((R/part).glob('*Private.zip'))+list((R/part).glob('*Backup.zip'));assert len(bz)==1,bz
    if hashlib.sha256(bz[0].read_bytes()).hexdigest()!=hashlib.sha256(pz[0].read_bytes()).hexdigest():add(priv,part+'/'+bz[0].name,bz[0])
 for n in ['README_S128.md','AUDIT_COORDINATION.json','comparison.png','visualize.py','embedding_comparison.png','plot_embedding.py','PROTOCOL_AR_FR.md','GEL_AR.sha256','README_AR_FR.md','SHA256SUMS_AR.txt','ar_identifiability.py','ar_identifiability.png','plot_ar.py','PROTOCOL_AR_F3_FR.md','GEL_AR_F3.sha256','README_AR_F3_FR.md','SHA256SUMS_AR_F3.txt','ar_f3_alias.py','PROTOCOL_EMBEDDING_FR.md','GEL_EMBEDDING.sha256','embedding.py','README_EMBEDDING_FR.md','SHA256SUMS_EMBEDDING.txt','build_stage.py','select_payloads.py','verify_codeload.py','check_scope.py']:
    add(pub,n,R/'root'/n)
 for n in ['ar_identifiability.json','ar_identifiability_replay.json','embedding.json','embedding_replay.json']:
    p=R/'root'/n;add(pub if p.stat().st_size<220000 else ev,n,p)
 for phase in ['ar_f3_first','ar_f3_replay']:
    for n in ['input.json','measurements.json','ledger.json','summary.json']:
        p=R/'root'/phase/n;add(pub if p.stat().st_size<220000 else ev,phase+'/'+n,p)
 for review in ['review_AB','review_C','review_D','review_E','review_FG','review_I','review_H']:
    d=R/'root'/review
    if not d.exists():continue
    for p in sorted(d.glob('*')):
        if p.is_file() and (p.suffix in {'.md','.py','.json','.jsonl','.txt','.sha256'} or p.name=='SHA256SUMS'):
            add(pub if p.stat().st_size<220000 else ev,review+'/'+p.name,p)
 assert not set(pub)&set(ev)
 summary=json.loads((R/'root'/'publication_summary.json').read_text())
 Path(sys.argv[1]).write_text(json.dumps(dict(public=pub,evidence_only=ev,private=priv,**summary),sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
