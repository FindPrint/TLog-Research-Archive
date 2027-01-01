from __future__ import annotations
import argparse, json, hashlib
from pathlib import Path
import numpy as np
import study
P=Path(__file__).resolve().parent
def union(v,t):
    ds=[d for d in range(1,11) if study.geometry(v['ranges'],v['geom_bound'],d)]
    y,s0,s1=(study.sl(t,np.array(v[k])) for k in ('y0','z0','z1'))
    radius=2*study.err(t,v['response_bound'])
    ps=[p for p in (-1,1) if abs(s1-s0-p)<=radius+1e-12]
    candidate=[[d,r] for d in ds for r in (2,4,6) if any(abs(d-r-(y-s0)/p)<=radius+1e-12 for p in ps)]
    return {'ds':ds,'ps':ps,'candidates':candidate,'radius':radius,'status':'UNIQUE' if len(candidate)==1 else 'AMBIGUOUS' if candidate else 'INCOMPATIBLE'}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',default='results_R1.json');a=ap.parse_args()
    cfg=json.loads((P/'protocol_R1.json').read_text());t=np.array(cfg['t'])
    specs=[(arm,d,r,i) for arm in cfg['arms'] for d in cfg['dimensions'] for r in cfg['refs'] for i in range(cfg['replicates'])]
    rows=[]
    for spec,seed in zip(specs,np.random.SeedSequence(cfg['seed']).spawn(len(specs))):
        arm,d,r,rep=spec
        v=study.simulate(d,r,arm,rep,int(seed.generate_state(1,dtype=np.uint64)[0]),t)
        v['union']=union(v,t);rows.append(v)
    summary={}
    for arm in cfg['arms']:
        vs=[v for v in rows if v['arm']==arm];n=len(vs);ss={}
        for label in ('R0_rule','R1_union'):
            cs=[list(map(list,v['outcomes']['JOINT']['candidates'])) if label=='R0_rule' else v['union']['candidates'] for v in vs]
            truth=[[v['d'],v['r']] for v in vs]
            ss[label]=dict(n=n,true_retained=sum(x in c for x,c in zip(truth,cs)),unique_true=sum(c==[x] for x,c in zip(truth,cs)),
                unique_wrong=sum(len(c)==1 and c[0]!=x for x,c in zip(truth,cs)),ambiguous=sum(len(c)>1 for c in cs),empty=sum(not c for c in cs))
        ss['new_nonempty_from_polarity_refusal']=sum(v['outcomes']['JOINT']['status']=='POLARITY_UNRESOLVED' and bool(v['union']['candidates']) for v in vs)
        ss['equal_sets']=sum(list(map(list,v['outcomes']['JOINT']['candidates']))==v['union']['candidates'] for v in vs)
        summary[arm]=ss
    co=summary['COARSE_DECLARED'];nom=summary['NOMINAL'];hi=summary['HIDDEN_STANDARD_BIAS'];c=co['R1_union']
    gates=dict(R1_G1=c['true_retained']==c['n'] and c['unique_wrong']==0,R1_G2=co['new_nonempty_from_polarity_refusal']>0,
        R1_G3=nom['equal_sets']==nom['R1_union']['n'],R1_G4=hi['R1_union']['unique_wrong']==0)
    result=dict(n_worlds=len(rows),protocol_sha256=study.digest(P/'protocol_R1.json'),source_sha256=study.digest(P/'study_R1.py'),parent_source_sha256=study.digest(P/'study.py'),scales_t=t.tolist(),summary=summary,gates=gates,rows=rows)
    Path(a.output).write_text(json.dumps(result,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
    print(json.dumps(dict(n_worlds=len(rows),summary=summary,gates=gates),indent=2))
if __name__=='__main__':main()
