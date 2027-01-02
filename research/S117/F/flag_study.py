"""Independent held worlds: test exceedance flags without continuous estimator value."""
import argparse,json, hashlib
from pathlib import Path
import numpy as np
import study as s
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import balanced_accuracy_score
P=json.loads((s.HERE/'flag_protocol.json').read_text())
assert hashlib.sha256((s.HERE/'protocol.json').read_bytes()).hexdigest()==P['parent_protocol_sha']

def generate():
    rows=[]
    for split,count in [('dev',P['groups_dev']),('held',P['groups_held'])]:
      for group in range(count):
        rng=np.random.default_rng(P['seed_start']+P['world_seed_offset']+group+(P['split_seed_offset'] if split=='held' else 0))
        n,m=P['n'],P['m']
        R=s.rot(2,m,rng);offset=rng.uniform(0,2*np.pi);stretch=np.exp(rng.uniform(-.4,.4,size=2));width=np.exp(rng.uniform(np.log(.035),np.log(.7)))
        grid=(np.arange(n)+rng.uniform(-.06,.06,n))*2*np.pi/n+offset
        iid=np.sort(rng.uniform(0,2*np.pi,n))+offset
        radius=rng.uniform(1-width/2,1+width/2,n)
        for d in [1,2]:
         for acq in [0,1]:
            a=grid if acq==0 else iid
            rad=np.ones(n) if d==1 else radius
            X=(np.column_stack((rad*np.cos(a),rad*np.sin(a)))*stretch)@R
            meta=dict(split=split,group=group,true_dim=d,acq=acq)
            for backend,W in [('native',0),('f3',P['theiler'])]:
                rows.append(dict(meta=meta,**s.measure(X,backend,W,P['k'],[P['k']])))
    return rows

def feat(row,variant):
    a=s.features(row,'base_ratio' if 'ratio' in variant else 'base')
    if 'flag' in variant:
        tw,lb=row['TwoNN'],row['LevinaBickel'][0]
        a += [float(tw['above_m']),float(tw['raw_above_m']),float(lb['above_m']),float(lb['raw_above_m']),
              float(tw['value'] is not None),float(tw['diag']['counterfactual_raw_unqualified'] is not None),
              float(lb['value'] is not None),float(lb['diag']['counterfactual_raw_unqualified'] is not None)]
    return a

def main(out):
    R=generate();result={};cross={}
    draws=np.random.default_rng(P['seed_start']+P['world_seed_offset']+777777).integers(0,P['groups_held'],size=(P['bootstrap_reps'],P['groups_held']))
    for backend in ['native','f3']:
      rows=[r for r in R if r['backend']==backend];dev=[r for r in rows if r['meta']['split']=='dev'];test=[r for r in rows if r['meta']['split']=='held']
      for d in [1,2]:
       for acq in [0,1]:
        rr=[r for r in test if r['meta']['true_dim']==d and r['meta']['acq']==acq]
        cross[f'{backend}__d{d}__acq{acq}']=dict(n=len(rr),two_above=sum(r['TwoNN']['above_m'] for r in rr),two_available=sum(r['TwoNN']['value'] is not None for r in rr),lb_above=sum(r['LevinaBickel'][0]['above_m'] for r in rr),lb_available=sum(r['LevinaBickel'][0]['value'] is not None for r in rr),two_raw_above=sum(r['TwoNN']['raw_above_m'] for r in rr),lb_raw_above=sum(r['LevinaBickel'][0]['raw_above_m'] for r in rr))
      for target in P['targets']:
        y=lambda r:int(r['meta']['true_dim']==2) if target=='geometry' else r['meta']['acq']
        yd=np.array([y(r) for r in dev]);yt=np.array([y(r) for r in test]);gid=np.array([r['meta']['group'] for r in test])
        for model in P['models']:
            scores={};loss={}
            for variant in P['variants']:
                X=np.array([feat(r,variant) for r in dev]);Z=np.array([feat(r,variant) for r in test])
                imp=SimpleImputer(strategy='median',keep_empty_features=True);a=imp.fit_transform(X);b=imp.transform(Z)
                a=np.column_stack((a,np.isnan(X).astype(float)));b=np.column_stack((b,np.isnan(Z).astype(float)))
                sc=StandardScaler().fit(a);a=sc.transform(a);b=sc.transform(b)
                clf=LogisticRegression(C=1,random_state=P['seed_start'],max_iter=1000) if model.startswith('logistic') else ExtraTreesClassifier(n_estimators=96,min_samples_leaf=4,random_state=P['seed_start'],n_jobs=1,max_features=1.0)
                clf.fit(a,yd);p=clf.predict_proba(b)[:,1];l=(p-yt)**2
                loss[variant]=np.array([l[gid==i].mean() for i in range(P['groups_held'])])
                scores[variant]=dict(brier=float(l.mean()),acc_balanced=float(balanced_accuracy_score(yt,p>=.5)),features=int(X.shape[1]))
            contrasts={}
            for before,after in [('base','base_flag'),('base_ratio','base_ratio_flag')]:
                delta=loss[before]-loss[after];ci=np.quantile(delta[draws].mean(axis=1),[.00625,.99375])
                gain=float(delta.mean()/loss[before].mean())
                contrasts[before+'__'+after]=dict(gain=gain,abs_gain=float(delta.mean()),ci=ci.tolist(),pass_gate=bool(gain>=.05 and ci[0]>0),positive_groups=int((delta>0).sum()))
            result[f'{backend}__{target}__{model}']=dict(scores=scores,contrasts=contrasts)
    data=dict(prediction=result,held_crosstab=cross,measurement_assertions=dict(s.CHECKS),check_count=sum(s.CHECKS.values()),cells=len(R),
              flag_protocol_sha256=hashlib.sha256((s.HERE/'flag_protocol.json').read_bytes()).hexdigest())
    s.save_json(out/'flag_results.json',data)
    import gzip
    encoded=(json.dumps(R,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
    with (out/'flag_cells.json.gz').open('wb') as file:
      with gzip.GzipFile(filename='',mode='wb',fileobj=file,mtime=0) as gz:gz.write(encoded)
    print('cells',len(R),'checks',data['check_count'])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--outdir',default=str(s.HERE));a=p.parse_args()
    out=Path(a.outdir);out.mkdir(exist_ok=True,parents=True);main(out)
