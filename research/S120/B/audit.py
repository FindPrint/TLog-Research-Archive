"""Independent deterministic audit of derived data and reconstruct raw synthetic paths."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import argparse,json,hashlib,math,warnings,sys,importlib.util
from pathlib import Path
from collections import Counter
import numpy as np
def main():
    p=argparse.ArgumentParser();p.add_argument('--result',required=True);p.add_argument('--derived',required=True);p.add_argument('--core',required=True);p.add_argument('--output',required=True);p.add_argument('--raw-output');a=p.parse_args()
    r=json.load(open(a.result));d=json.load(open(a.derived));rows=d['rows'];assert len(rows)==150
    assert hashlib.sha256(Path(a.core).read_bytes()).hexdigest()==r['core_sha256']
    spec=importlib.util.spec_from_file_location('coreaudit',a.core);core=importlib.util.module_from_spec(spec);sys.modules[spec.name]=core;spec.loader.exec_module(core)
    modes=('D','R','H','I','N');mechs=('AMP','ORDER','AR');seed=np.random.default_rng(1200207);cnt=Counter();raw=[]
    def independent_ar(e,change=False):
        x=[];prev=0.
        for i,v in enumerate(e):
            rho=.85 if i>=192 and change else .35;prev=rho*prev+math.sqrt(1-rho*rho)*v;x.append(prev)
        return np.asarray(x,float)
    for g in range(30):
        ex,ey,noise=seed.standard_normal((3,384));xx=independent_ar(ex);yy=independent_ar(ey);z=seed.choice([-1.,1.],384);per=z[seed.permutation(384)]
        x=xx.copy()
        if mechs[g%3]=='AMP':x[192:]=2.5*xx[192:];assert np.allclose(x[192:],2.5*xx[192:],rtol=0,atol=0);cnt['AMP_exact']+=1
        elif mechs[g%3]=='ORDER':
            x[192:]=xx[192:].reshape(4,48)[:,::-1].ravel()
            for i in range(192,384,48):assert np.array_equal(np.sort(x[i:i+48]),np.sort(xx[i:i+48]));cnt['ORDER_exact_marginals']+=1
        else:x=independent_ar(ex,True);cnt['AR_recomputed']+=1
        y=yy.copy();y[240:]+=.9*z[240:]*x[192:336]
        for mode in modes:
            rr=rows[g*5+modes.index(mode)];assert rr['group']==g and rr['mode']==mode
            v,w=(y,x) if mode=='R' else (xx,yy) if mode=='N' else (x,y)
            raw.append(np.column_stack((v,w,z)))
            for cut in (192,240,288,384):
                for f,vv in [('X',v),('Y',w)]:
                    for n in (48,96,192):
                        pre=rr['views'][str(cut)]['base']
                        assert abs(float(np.std(vv[cut-n:cut]))-pre[f+str(n)+'_SD'])<=1e-13
                        cnt['causal_prefix_SD_recomputed']+=1
            if mode in ('H','I'):
                assert rr['views']==rows[g*5]['views'];cnt['alias_exact_all_fields']+=1
        assert rows[g*5]['views']['192']==rows[g*5+4]['views']['192'];cnt['pre_event_alias']+=1
        # Independently invoke actual public battery for a pre/post representative in every mechanism.
        if g in (15,16,17):
            for f,v in [('X',x),('Y',y)]:
                for j in (3,4,5):
                    with warnings.catch_warnings():
                        warnings.simplefilter('ignore');q=core.s57_qualified_battery(v[j*48:(j+1)*48],backend='f3',order='ordered_time',dt=1,clock_provenance='independent audit synthetic prefix')
                    for name,it in q['fields'].items():
                        vv=it['value'] if it['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY') else None
                        assert vv==rows[g*5]['blocks'][f][j][name];cnt['direct_battery_field_match']+=1
    # Independent exact two-sided sign test from integer binomial coefficients,
    # and Holm step-down over all 174 declared tests.
    t=[]
    for k,v in r['why']['tests'].items():
        up,down=v['up'],v['down'];n=up+down
        p=min(1.,2*sum(math.comb(n,j) for j in range(min(up,down)+1))/(2**n)) if n else 1.
        assert abs(p-v['p_sign'])<1e-12;cnt['sign_p_recalculated']+=1;t.append((p,k))
    prev=0.
    for i,(p,k) in enumerate(sorted(t)):
        adj=max(prev,min(1.,p*(174-i)));assert abs(adj-r['why']['tests'][k]['p_Holm'])<1e-12;prev=adj;cnt['Holm_recalculated']+=1
    if a.raw_output:np.savez_compressed(a.raw_output,signals=np.stack(raw),column_names=np.array(['X','Y','Z']))
    o={'checks':dict(cnt),'scope':'independent recurrence reconstruction, prefix SD, alias, actual F3 representative, sign and Holm; no model refit',
       'raw_synthetic_sha256':hashlib.sha256(Path(a.raw_output).read_bytes()).hexdigest() if a.raw_output else None}
    Path(a.output).write_text(json.dumps(o,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
