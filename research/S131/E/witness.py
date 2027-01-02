"""Additional preplanned witness: identical measured H8 prefix under conflicting external declarations."""
import argparse,copy,json,subprocess,sys
from pathlib import Path
import numpy as np
import run
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--core',required=True,type=Path);ap.add_argument('--out',required=True,type=Path);a=ap.parse_args();m=run.load(a.core)
    rng=np.random.default_rng(13105000);x=rng.normal(size=64);_ar=rng.normal(size=64);refs=[rng.normal(size=64) for _ in range(3)]
    req=run.mono(x);req['nulls']=[run.null_packet(refs,True)]
    cases={}
    for sym in ('NOMINAL','HIDDEN_TRANSFER','DECLARED_TRANSFER'):
        q=copy.deepcopy(req);q['observability']=dict(schema='tlog-h8-observability-v1',inverse_catalog=run.inverse_request(5,sym)[0])
        z=m.h8_analyze(q);base={k:v for k,v in z.items() if k!='observability'};i=z['observability']['inverse_catalog']
        cases[sym]=dict(base_sha=run.sha(base),C7_sha=run.sha([w['representations']['raw']['classes']['C7'] for w in base['windows']]),legacy=i['views']['all']['not_excluded_ids'],uncertainty=i['uncertainty']['views']['all']['possible_ids'],class_mc_status=i['class_mc']['queries']['q_all']['status'],acquisition=i['acquisition_diagnostic']['views']['all']['candidates'])
    assert len({z['base_sha'] for z in cases.values()})==len({z['C7_sha'] for z in cases.values()})==1
    # C7 across all-role scope. Two role nulls with same target/control (known duplicate not independent).
    mf=run.multiflux(13105888)
    for mem in mf['members']:
        if mem['name'] in ('target','control'):mem['nulls']=[dict(model='permutation',hypothesis='declared marginal ordering null only',B=3,seed=13105)]
    z=m.h8_analyze(mf);j=z['C7_multiplicity'];assert j['family_size']==112 and j['pair_profile_nulls']=='NOT_CALIBRATED'
    fields=[]
    for r in z['role_reports'].values():
        for w in r['analysis']['windows']:
            for f in w['representations']['raw']['classes']['C7']['families']:
                fields.extend(v for v in f['fields'].values() if v['status']!='CATEGORY_NO_RANK_TEST')
    assert len(fields)==112
    order=sorted(fields,key=lambda v:v['p_rank'] if v['p_rank'] is not None else 1)
    p=0;checks=0
    for ix,v in enumerate(order):
        p=max(p,min(1,(len(order)-ix)*(v['p_rank'] if v['p_rank'] is not None else 1)))
        assert v['p_holm_joint']==(None if v['p_rank'] is None else p);checks+=1
    q=subprocess.run([sys.executable,str(a.core),'--capabilities'],capture_output=True,text=True);assert q.returncode==0,q.stderr
    cap=json.loads(q.stdout)
    # Top-level sections may be nested historically; extract exact entries recursively.
    def find(t,key):
        if isinstance(t,dict):
            if key in t:return t[key]
            for v in t.values():
                f=find(v,key)
                if f is not None:return f
        elif isinstance(t,list):
            for v in t:
                f=find(v,key)
                if f is not None:return f
    h8=find(cap,'primary_h8');inverse=find(cap,'finite_inverse_catalog')
    assert h8 and inverse
    run.dump(a.out,dict(alias_case=cases,joint_C7=j,joint_Holm_checks=checks,capabilities={'H8':h8['entrypoints'],'multiflux':h8['optional_multiflux_contract'],'observability':h8['optional_observability'],'inverse':inverse['entrypoints'],'class_mc':inverse['class_mc'],'uncertainty_contract':inverse['uncertainty_contract']}))
if __name__=='__main__':main()
