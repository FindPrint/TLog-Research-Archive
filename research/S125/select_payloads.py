"""Bounded public selection: synthetic A/B/C data; no raw wind tunnel source (even privately)."""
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
                add(pub if p.stat().st_size<220000 or p.name.startswith('TLog_V3_6_3_') else ev,n,p)
        pz=list((R/part).glob('*Public.zip'))
        assert len(pz)==1,pz
        add(ev,part+'/'+pz[0].name,pz[0])
        bz=list((R/part).glob('*Private.zip'))+list((R/part).glob('*Backup.zip'))
        assert len(bz)==1,bz
        if hashlib.sha256(bz[0].read_bytes()).hexdigest()!=hashlib.sha256(pz[0].read_bytes()).hexdigest():add(priv,part+'/'+bz[0].name,bz[0])
    for n in ['README_S125.md','REPLAY_FR.md','README_MC_FR.md','PROTOCOL_MC_FR.md','GEL_MC.sha256','SHA256SUMS_MC.txt','mc_joint.py','mc_joint.json','mc_joint_replay.json','class_fixture.py','class_fixture_independent.json','class_fixture_synchronized.json','audit_class_mc.py','audit_class_mc.json','visualize.py','comparison.png','AUDIT_COORDINATION.json','build_stage.py','prepare_ci.py','select_payloads.py','verify_codeload.py','check_scope.py']:
        add(pub,n,R/'root'/n)
    for review in ['review_E','review_D','review_ABC']:
        for p in sorted((R/'root'/review).glob('*')):
            if p.is_file() and p.suffix in {'.md','.py','.json','.jsonl','.txt'}:add(pub,review+'/'+p.name,p)
    ci={'.github/workflows/reproduce.yml':'root/ci/reproduce.yml','reproduce/candidate_ci_s125.json':'root/ci/candidate_ci_s125.json','reproduce/verify_s125_candidate.py':'root/ci/verify_s125_candidate.py'}
    for n,p in ci.items():add(ev,'ci/'+Path(p).name,R/p)
    assert not (set(pub)&set(ev))
    summary=json.loads((R/'root'/'publication_summary.json').read_text())
    Path(sys.argv[1]).write_text(json.dumps(dict(public=pub,evidence_only=ev,private=priv,ci=ci,**summary),sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
