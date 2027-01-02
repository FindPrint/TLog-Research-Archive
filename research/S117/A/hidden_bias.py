#!/usr/bin/env python3
"""S117-A2 adversarial exact aliases under shared hidden biases."""
from pathlib import Path
import argparse,itertools,json
import numpy as np
import inverse as b
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=Path(__file__).resolve().parent/'hidden_bias.json');args=ap.parse_args()
    catalogue=list(itertools.product(b.MVAL,b.LVAL,b.ACQ,b.DVAL,b.AVAL,b.LAM,b.KAP,b.CVAL,b.DIF))
    excluded=set(map(int,np.random.default_rng(11700017).choice(b.N,320,replace=False)))
    available=[i for i,t in enumerate(catalogue) if i not in excluded and t[0]=='SINGLE' and t[2]=='UNIFORM' and t[5]==.32 and t[7]==0 and t[3]<=9]
    rng=np.random.default_rng(11700061)
    sampled=rng.choice(available,48,replace=False)
    mat=np.stack([b.predict(t) for t in catalogue])
    counts={'primary_nominal_true_retained':0,'shared_hidden_has_nonempty':0,'shared_hidden_wrong_lambda_singleton':0,'shared_hidden_truth_excluded':0,'shared_hidden_refuted_by_independent_lambda':0,'clean_geom_D_correct_singleton':0,'biased_geom_nonempty':0,'biased_geom_wrong_D_singleton':0,'biased_geom_refuted_by_second_clean_geom':0}
    checks=0; rows=[];maxdiff=0.
    for idx in sampled:
        t=catalogue[idx]
        y=mat[idx]+rng.uniform(-1,1,len(b.EPS))*b.EPS
        other=list(t);other[5]=.08
        bias=np.tile(.24*(b.TIMES-1),2)
        diff=float(np.max(np.abs(mat[idx,:16]+bias-b.predict(tuple(other))[:16])))
        maxdiff=max(diff,maxdiff);assert diff<1e-12;checks+=1
        good=np.all(np.abs(mat[:,:16]-y[:16])<=b.EPS[:16]+1e-11,axis=1)
        hidden=np.all(np.abs(mat[:,:16]-(y[:16]+bias))<=b.EPS[:16]+1e-11,axis=1)
        assert good[idx];checks+=1
        counts['primary_nominal_true_retained']+=int(good[idx])
        counts['shared_hidden_has_nonempty']+=int(hidden.any())
        lams=set(catalogue[j][5] for j in np.where(hidden)[0])
        counts['shared_hidden_wrong_lambda_singleton']+=int(len(lams)==1 and t[5] not in lams)
        counts['shared_hidden_truth_excluded']+=int(not hidden[idx])
        lamok=np.abs(mat[:,16]-y[16])<=b.EPS[16]+1e-11
        counts['shared_hidden_refuted_by_independent_lambda']+=int(not np.any(hidden&lamok))
        geom=np.abs(mat[:,18]-y[18])<=b.EPS[18]+1e-11
        geom_bad=np.abs(mat[:,18]-(y[18]+1.))<=b.EPS[18]+1e-11
        geom2=np.abs(mat[:,18]-(t[3]+rng.uniform(-1,1)*b.EPS[18]))<=b.EPS[18]+1e-11
        good_d=set(catalogue[j][3] for j in np.where(good&geom)[0]);bad_d=set(catalogue[j][3] for j in np.where(good&geom_bad)[0])
        counts['clean_geom_D_correct_singleton']+=int(good_d=={t[3]})
        counts['biased_geom_nonempty']+=int(np.any(good&geom_bad))
        counts['biased_geom_wrong_D_singleton']+=int(len(bad_d)==1 and t[3] not in bad_d)
        counts['biased_geom_refuted_by_second_clean_geom']+=int(not np.any(good&geom_bad&geom2))
        assert good_d=={t[3]};checks+=1
        rows.append({'theta':t,'shared_hidden_lambda_candidates':sorted(lams),'hidden_plus_lambda_candidates':int(np.sum(hidden&lamok)),'nominal_D_candidates':sorted(set(catalogue[j][3] for j in np.where(good)[0])),'clean_geometry_D':sorted(good_d),'biased_geometry_D':sorted(bad_d),'biased_geom_plus_independent_geom2_candidates':int(np.sum(good&geom_bad&geom2))})
    o={'worlds':len(sampled),'counts':counts,'checks':checks,'max_exact_alias_float_error':maxdiff,'rows':rows,'primary_reserve_disjoint':True,'status':'DESIGNED_ADVERSARIAL_NON_EMPIRICAL'}
    args.output.write_text(json.dumps(o,sort_keys=True,allow_nan=False,separators=(',',':'))+'\n')
    print(json.dumps({k:v for k,v in o.items() if k!='rows'},indent=2))
if __name__=='__main__':main()
