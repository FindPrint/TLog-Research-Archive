"""Bounded public selection: synthetic B data, no BROAD raw (even privately)."""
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
        for p in sorted(root.glob('*')):
            if not p.is_file():continue
            # Include docs, code, small JSON, manifests, and candidate monolith. Move large evidence into ZIP only.
            n=part+'/'+p.name
            if p.suffix.lower() in {'.py','.md','.sha256','.txt','.sh','.json','.png','.svg'}:
                add(pub if p.stat().st_size<220000 or p.name.startswith('TLog_V3_6_2_') else ev,n,p)
        pz=list((R/part).glob('*Public.zip'))
        assert len(pz)==1,pz
        add(ev,part+'/'+pz[0].name,pz[0])
        bz=list((R/part).glob('*Private.zip'))+list((R/part).glob('*Backup.zip'))
        assert len(bz)==1,bz
        if hashlib.sha256(bz[0].read_bytes()).hexdigest()!=hashlib.sha256(pz[0].read_bytes()).hexdigest():add(priv,part+'/'+bz[0].name,bz[0])
    for n in ['README_S124.md','REPLAY_FR.md','README_ROOT_FR.md','PROTOCOL_ROOT_FR.md','GEL_ROOT.sha256','SHA256SUMS_ROOT.txt','reference_loss_exact.py','reference_loss_results.json','reference_loss_replay.json','visualize.py','comparison.png','AUDIT_COORDINATION.json','audit_candidate.py','audit_candidate_final.json','audit_cli_final.py','audit_cli_final.json','build_stage.py','prepare_ci.py','select_payloads.py','verify_codeload.py','check_scope.py']:
        add(pub,n,R/'root'/n)
    for review in ['review_AB','review_ACD']:
        for p in sorted((R/'root'/review).glob('*')):
            if p.is_file() and p.suffix in {'.md','.py','.json','.txt'}:add(pub,review+'/'+p.name,p)
    ci={'.github/workflows/reproduce.yml':'root/ci/reproduce.yml','reproduce/candidate_ci_s124.json':'root/ci/candidate_ci_s124.json','reproduce/verify_s124_candidate.py':'root/ci/verify_s124_candidate.py'}
    for n,p in ci.items():add(ev,'ci/'+Path(p).name,R/p)
    assert not (set(pub)&set(ev))
    summary=json.loads((R/'root'/'publication_summary.json').read_text())
    Path(sys.argv[1]).write_text(json.dumps(dict(public=pub,evidence_only=ev,private=priv,ci=ci,**summary),sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
