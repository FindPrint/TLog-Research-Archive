"""Bounded public selection: synthetic A/B/C/E and aggregates only D; no individual or third-party raw data."""
from pathlib import Path
import json,hashlib,sys,zipfile
R=Path(__file__).resolve().parent.parent
def main():
    pub,ev,priv={},{},{}
    def add(dst,n,p):
        p=p.resolve();assert p.is_file() and p.is_relative_to(R.resolve()) and n not in dst
        dst[n]=p.relative_to(R).as_posix()
    # Nested archives contain complete replay evidence. Keep the main Git tree lightweight.
    for part in 'ABCDE':
        root=R/part/'public'
        pz=list((R/part).glob('*Public.zip'))
        assert len(pz)==1,pz
        z=zipfile.ZipFile(pz[0])
        for p in sorted(root.glob('*')):
            if not p.is_file():continue
            # Include docs, code, small JSON, manifests, and candidate monolith. Move large evidence into ZIP only.
            n=part+'/'+p.name
            if p.suffix.lower() in {'.py','.md','.sha256','.txt','.sh','.json','.png','.svg'} or p.name in {'SHA256SUMS','ARCHIVE_SHA256SUMS'}:
                if p.stat().st_size<220000:add(pub,n,p)
                else:
                    # Store large evidence once inside the verified complete nested ZIP.
                    found=[k for k in (p.name,'public/'+p.name) if k in z.namelist()]
                    assert len(found)==1 and z.read(found[0])==p.read_bytes(),p
        z.close()
        add(ev,part+'/'+pz[0].name,pz[0])
        bz=list((R/part).glob('*Private.zip'))+list((R/part).glob('*Backup.zip'))
        assert len(bz)==1,bz
        if hashlib.sha256(bz[0].read_bytes()).hexdigest()!=hashlib.sha256(pz[0].read_bytes()).hexdigest():add(priv,part+'/'+bz[0].name,bz[0])
    for n in ['README_S126.md','REPLAY_FR.md','README_ROOT_FR.md','PROTOCOL_ROOT_FR.md','GEL_ROOT.sha256','SHA256SUMS_ROOT.txt','group_rank.py','group_rank.json','group_rank_replay.json','README_MARGIN_FR.md','PROTOCOL_MARGIN_FR.md','GEL_MARGIN.sha256','SHA256SUMS_MARGIN.txt','uncertainty_margin_exact.py','uncertainty_margin_exact.json','uncertainty_margin_exact_replay.json','PROTOCOL_A_POSTHOC_FR.md','GEL_A_POSTHOC.sha256','group_catalogue.py','group_catalogue.json','group_catalogue_replay.json','margin_catalogue.py','margin_catalogue.json','margin_catalogue_replay.json','visualize.py','comparison.png','AUDIT_COORDINATION.json','build_stage.py','select_payloads.py','verify_codeload.py','check_scope.py']:
        add(pub,n,R/'root'/n)
    for review in ['review_A','review_BC','review_D','review_E','review_scope']:
        for p in sorted((R/'root'/review).glob('*')):
            if p.is_file() and (p.suffix in {'.md','.py','.json','.jsonl','.txt'} or p.name=='SHA256SUMS'):add(pub,review+'/'+p.name,p)
    assert not (set(pub)&set(ev))
    summary=json.loads((R/'root'/'publication_summary.json').read_text())
    Path(sys.argv[1]).write_text(json.dumps(dict(public=pub,evidence_only=ev,private=priv,**summary),sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
