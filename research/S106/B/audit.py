"""Independent recomputation of stored observations and metrics; no alternate physical data."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='1'
import json,gzip,math,hashlib,itertools,sys
from pathlib import Path
import numpy as np
from scipy.spatial.distance import pdist
import study as s
HERE=Path(__file__).resolve().parent
checks=0
def check(x):
    global checks;checks+=1;assert x

def load(p):
    b=Path(p).read_bytes();return json.loads(gzip.decompress(b) if str(p).endswith('.gz') else b)
def near(a,b):return a is not None and b is not None and math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12)
def num(q):return q['value'] if q['status'].startswith('AVAILABLE') and isinstance(q['value'],(int,float)) and math.isfinite(q['value']) else None

def main():
    p=s.P; result=load(HERE/'results.json');cal=load(HERE/'calibration.json');groups={sp:[load(HERE/'worlds'/sp/f'{i:03}.json.gz') for i in range(n)] for sp,n in p['groups'].items()};fields={};geom={};pairs={};av=total=0;alias=0;direction=0
    for sp,gg in groups.items():
        for g in gg:
            check(g['split']==sp);check(g['seed']==p['master_seed']+s.SPLIT[sp]*100000+g['world'])
            zz={a:np.asarray(g['signals'][a]) for a in ('0','1','null')};check(all(x.shape==(144,2) and np.isfinite(x).all() for x in zz.values()))
            for w in p['windows']:
                if g['mechanism']=='LAG':
                    check(sorted(map(tuple,zz['0'][:w]))==sorted(map(tuple,zz['1'][:w])))
                    check(all(g['views']['0'][str(w)][k]==g['views']['1'][str(w)][k] for k in ('linear','nonlinear','geometry')));alias+=1
                    # true lag is externally stipulated; evaluate orientation independent of factory.
                    a=zz['1'][:w];b=zz['0'][:w];k=3
                    forward=np.corrcoef(a[:-k,0],a[k:,1])[0,1]-np.corrcoef(a[:-k,1],a[k:,0])[0,1];reverse=np.corrcoef(b[:-k,0],b[k:,1])[0,1]-np.corrcoef(b[:-k,1],b[k:,0])[0,1]
                    check(near(forward,g['views']['1'][str(w)]['temporal']['joint.signed_lag3']));check(near(reverse,g['views']['0'][str(w)]['temporal']['joint.signed_lag3']));direction+=int(forward>reverse)
                else:
                    for j in range(2):check(np.array_equal(np.sort(zz['0'][:w,j]),np.sort(zz['1'][:w,j])))
                for arm,z in zz.items():
                    q=g['views'][arm][str(w)];a=z[:w];d=pdist(a);ev=np.linalg.eigvalsh(np.cov(a.T));check(near(ev[0]/ev[-1],q['geometry']['direct.cov_ratio']['value']))
                    for name,v in zip(('q10','q50','q90'),np.quantile(d,[.1,.5,.9])):check(near(float(v),q['geometry']['direct.dist.'+name]['value']))
                    for k,o in q['geometry'].items():
                        key=f'{sp}|{g["mechanism"]}|{arm}|{w}|{k}|{o["status"]}';geom[key]=geom.get(key,0)+1
                        check(o['value'] is None or math.isfinite(o['value']))
                    for j in ('0','1'):
                        hist=q['historical'][j];check(set(hist)==set(s.FIELDS));
                        for k,o in hist.items():
                            check(o['family']==result['registry'][k]);check(o['value'] is None or isinstance(o['value'],str) or math.isfinite(o['value']))
                            key=f'{sp}|{g["mechanism"]}|{arm}|{w}|{j}|{k}|{o["status"]}';fields[key]=fields.get(key,0)+1
                            if sp=='HELD' and k!='SpectralRegime':total+=1;av+=num(o) is not None
            for arm in ('0','1','null'):
                for a,b in zip(s.W[:-1],s.W[1:]):
                    x=g['views'][arm][str(a)]['historical'];y=g['views'][arm][str(b)]['historical'];ds={}
                    for j,k in itertools.product(('0','1'),s.FIELDS):
                        u,v=num(x[j][k]),num(y[j][k]);
                        if u is not None and v is not None and math.isfinite(v-u):ds[j,k]=(v>u)-(v<u)
                    for jk,lm in itertools.combinations(ds,2):
                        j,k=jk;l,m=lm
                        if result['registry'][k]==result['registry'][m]:continue
                        for first,second in ((jk,lm),(lm,jk)):
                            key=f'{sp}|{g["mechanism"]}|{arm}|{a}:{b}|{first[0]}|{first[1]}|{second[0]}|{second[1]}';vals=pairs.setdefault(key,[0]*6);vals[0]+=1;u,v=ds[first],ds[second];idx=1 if u==1 and v==-1 else 2 if u==-1 and v==1 else 3 if u==v==1 else 4 if u==v==-1 else 5;vals[idx]+=1
    check(fields==load(HERE/'field_atlas.json.gz'));check(geom==load(HERE/'geometry_atlas.json.gz'));check(pairs==load(HERE/'pairs_atlas.json.gz'));check(result['C8']['historical_numeric_held']=={'available':av,'total':total,'coverage':av/total})
    for sp in ('HELD','NOVEL'):
        rr=result['held_models' if sp=='HELD' else 'novel_models'];gg=groups[sp];target=np.tile([0,1],len(gg))
        for model,o in rr.items():
            pred=np.array(o['predictions']);err=(pred-target)**2;check(near(float(err.mean()),o['Brier']));check(np.allclose(err.reshape(-1,2).mean(1),o['per_world_brier'],rtol=1e-14,atol=1e-15));check(near(float(np.mean((pred>=.5)==target)),o['accuracy']))
            for m in o['by_mechanism']:
                keep=np.repeat([g['mechanism']==m for g in gg],2);check(near(float(err[keep].mean()),o['by_mechanism'][m]['Brier']))
            if sp=='HELD' and model.startswith('U_'):
                for i,g in enumerate(gg):
                    if g['mechanism']=='LAG':check(pred[2*i]==pred[2*i+1])
    def vals(g,a):
        o={}
        for w in s.W:
            q=g['views'][a][str(w)]
            for view in ('linear','nonlinear','temporal'):
                for k,v in q[view].items():
                    if k.startswith('joint.') and v is not None:o[f'{w}|{k}']=v
            for k,v in q['geometry'].items():
                if num(v) is not None:o[f'{w}|geometry|{k}']=num(v)
        return o
    def score(g,a,sc):
        vs=vals(g,a);return max(abs((vs[k]-m)/d) for k,(m,d) in sc.items() if k in vs)
    for mech,c in cal['null'].items():
        for v,g in zip(c['cal_scores'],[g for g in groups['CAL'] if g['mechanism']==mech]):check(near(v,score(g,'null',c['scale'])))
    for rec,g in zip(result['C7']['records'],groups['HELD']):
        check(rec['world']==g['world']);sc=cal['null'][g['mechanism']]
        for arm in ('0','1','null'):
            v=score(g,arm,sc['scale']);p=(1+sum(z>=v for z in sc['cal_scores']))/(1+len(sc['cal_scores']));check(near(v,rec['arms'][arm]['score']));check(p==rec['arms'][arm]['p'])
    # Recompute 8 whole worlds from data generator and frozen engine (2 per split).
    for sp,gg in groups.items():
        for i in (0,1):check(s.compute((sp,i))==gg[i])
    out={'assertions':checks,'exact_cloud_alias_windows':alias,'directional_score_forward_greater_count':direction,'full_world_replays':8,'all_atlases_exact':True,'scope':'independent result reconstruction and deterministic engine spot replay, not external replication'}
    (HERE/'audit.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out),flush=True)
if __name__=='__main__':main()
