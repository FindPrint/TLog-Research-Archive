"""S118-B Q1-Q4: held-comparator assessment and physical reference-chain diagnostics."""
from __future__ import annotations
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,collections,hashlib,itertools,json,math
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier

SYSTEMS=('classical','TFIM')
SPLITS=('DEV','HELD')
ACQ={'FAST':{'RED':('A128',),'COMP_AB':('A64','B64'),'COMP_AC':('A64','C64')},
     'ROBUST':{'RED':('A256',),'COMP_AB':('A128','B128'),'COMP_AC':('A128','C128')}}
rows_global=None
families_global=None
def dump(p,o):p.write_text(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+'\n')
def ess(x):
    x=np.asarray(x);d=x-x.mean();v=np.dot(d,d)
    if v==0:return 0.
    rho=np.array([np.dot(d[:-k],d[k:])/v for k in range(1,min(len(x)//2,64)+1)])
    total=0.
    for i in range(0,len(rho)-1,2):
        pair=rho[i]+rho[i+1]
        if pair<=0:break
        total+=pair
    return float(min(len(x),len(x)/(1+2*total)))
def reference(X):
    out={};records=[]
    for i,j,k,l in np.ndindex(X.shape[:4]):
        beta=([.30,.44068679350977147,.60][l] if i==0 else 2.)
        L=16 if i==0 else 8
        for role in (0,1):
            x=X[i,j,k,l,role];m=x[:,3];a=x[:,0];b=x[:,1];c=x[:,2]
            m2=np.mean(m*m);m4=np.mean(m**4)
            E=[ess(a),ess(b),ess(c)];qualified=(E[0]>=16 and E[1]>=16)
            discrepancy=[abs(np.mean(v[:128])-np.mean(v[128:]))/np.std(v) if np.std(v)>0 else None for v in (a,b,c)]
            records.append({'key':[i,j,k,l,role],'qualified':bool(qualified),'ESS':E,'split_discrepancy_SD':discrepancy,
                     'abs_m':float(np.mean(a)),'bond':float(np.mean(b)),'low_mode':float(np.mean(c)),
                     'binder':float(1-m4/(3*m2*m2)) if m2>0 else None,
                     'chi_abs_proxy':float(beta*L*L*(m2-np.mean(a)**2))})
    for i,j,l,role in itertools.product(range(2),range(2),range(3),range(2)):
        v=[r for r in records if r['key'][0]==i and r['key'][1]==j and r['key'][3]==l and r['key'][4]==role]
        q=[r for r in v if r['qualified']]
        info={'n_chains':len(v),'n_qualified':len(q),'minimum_ESS':[min(r['ESS'][n] for r in v) for n in range(3)],
              'median_ESS':[float(np.median([r['ESS'][n] for r in v])) for n in range(3)],
              'median_split_discrepancy_SD':[float(np.median([r['split_discrepancy_SD'][n] for r in v if r['split_discrepancy_SD'][n] is not None])) for n in range(3)]}
        for label in ('abs_m','bond','low_mode','binder','chi_abs_proxy'):
            arr=[r[label] for r in q if r[label] is not None]
            info[label]={'mean_qualified':float(np.mean(arr)),'range_qualified':[min(arr),max(arr)]} if arr else None
        out[f'{SYSTEMS[i]}:{SPLITS[j]}:{l}:{role}']=info
    return out,records
def build_record(r,views,fields):
    d={}
    for view in views:
        # name each flux; acquisition budget itself is fixed separately.
        prefix=view[0];data=r['views'][view]
        for k,v in data['simple'].items():d[f'{prefix}:simple:{k}']=float(v)
        for f in fields:
            q=data['fields'][f];base=f'{prefix}:field:{f}'
            d[f'{base}:category:status={q["status"]}']=1.
            if q['status']=='AVAILABLE_POINT' and isinstance(q['value'],(float,int)) and not isinstance(q['value'],bool):
                d[base]=float(q['value'])
            elif q['status']=='AVAILABLE_CATEGORY' and q['value'] is not None:
                d[f'{base}:category:value={q["value"]}']=1.
    return d
def matrix(tr,te):
    keys=sorted({k for r in tr for k in r})
    A=np.zeros((len(tr),len(keys)));B=np.zeros((len(te),len(keys)));discarded=0
    for j,k in enumerate(keys):
        if ':category:' in k:
            A[:,j]=[r.get(k,0.) for r in tr];B[:,j]=[r.get(k,0.) for r in te];continue
        s=np.array([r.get(k,np.nan) for r in tr]);t=np.array([r.get(k,np.nan) for r in te])
        finite=s[np.isfinite(s)]
        if len(finite)<2:discarded+=1;continue
        m=np.median(finite);mad=1.4826*np.median(np.abs(finite-m))
        # Deterministic resolution guard; no enormous z-scores for nearly constant fields.
        floor=32*abs(np.spacing(max(abs(float(np.max(finite))),abs(float(np.min(finite))))))
        if mad<=floor:discarded+=1;continue
        A[:,j]=np.clip((np.where(np.isfinite(s),s,m)-m)/mad,-8,8)
        B[:,j]=np.clip((np.where(np.isfinite(t),t,m)-m)/mad,-8,8)
    return A,B,discarded
def init_score(r,fs):
    global rows_global,families_global
    rows_global=r;families_global=fs
def score(job):
    i,tier,acq,task=job;views=ACQ[tier][acq]
    rows=[r for r in rows_global if r['key'][0]==i and (task=='Q2' or r['key'][3] in (0,2))]
    tr=[r for r in rows if r['key'][1]==0];te=[r for r in rows if r['key'][1]==1]
    y=np.array([int(r['key'][3]==(2 if task=='Q1' else 1)) for r in tr]);yt=np.array([int(r['key'][3]==(2 if task=='Q1' else 1)) for r in te])
    fam=families_global;allfields=sorted({f for ls in fam.values() for f in ls})
    variants={'simple':[],'all29':allfields,**{f'field:{f}':[f] for f in allfields},**{f'family:{k}':v for k,v in fam.items()},
              **{f'pair:{a}+{b}':fam[a]+fam[b] for a,b in itertools.combinations(sorted(fam),2)}}
    out={}
    for name,fields in variants.items():
        trd=[build_record(r,views,fields) for r in tr];ted=[build_record(r,views,fields) for r in te]
        A,B,discarded=matrix(trd,ted)
        models={'LR':LogisticRegression(C=1,max_iter=1000,random_state=1185),
                'ET':ExtraTreesClassifier(n_estimators=64,min_samples_leaf=2,random_state=1185,n_jobs=1)}
        scores={}
        for label,model in models.items():
            model.fit(A,y);q=model.predict_proba(B)[:,1];pr=(q>=.5).astype(int)
            # Mean of squared errors over blocks is same here because every HELD block has same number controls.
            by_block=[]
            for k in range(12):
                ix=[n for n,r in enumerate(te) if r['key'][2]==k];by_block.append(float(np.mean((q[ix]-yt[ix])**2)))
            scores[label]={'brier':float(np.mean((q-yt)**2)),'accuracy':float(np.mean(pr==yt)),
                           'n_held':len(q),'n_independent_held_blocks':12,'block_brier':by_block}
        out[name]={'models':scores,'n_features':A.shape[1],'unresolved_numeric_columns_zeroed':discarded}
    return f'{SYSTEMS[i]}:{tier}:{acq}:{task}',out
def sign_status(f,g):
    if f['status']!='AVAILABLE_POINT' or g['status']!='AVAILABLE_POINT':return 'category_or_unavailable'
    x,y=f['value'],g['value']
    if not all(isinstance(v,(float,int)) and not isinstance(v,bool) for v in (x,y)):return 'category_or_unavailable'
    floor=32*abs(np.spacing(max(abs(x),abs(y))))
    return 'equal_at_resolution' if abs(y-x)<=floor else 'up' if y>x else 'down'
def signed(rows,fam):
    rec={tuple(r['key']):r for r in rows};counts=collections.defaultdict(collections.Counter);opposition=collections.Counter()
    for i,j,k,l in itertools.product(range(2),range(2),range(12),range(2)):
        a=rec[i,j,k,l];b=rec[i,j,k,l+1]
        for view in a['views']:
            f,g=a['views'][view]['fields'],b['views'][view]['fields']
            for cls,names in fam.items():
                signs=[]
                for name in names:
                    sign=sign_status(f[name],g[name]);signs.append(sign)
                    counts[(i,j,l,view,name)][sign]+=1
                if 'up' in signs and 'down' in signs:opposition[(i,j,l,view,cls)]+=1
    return {'per_field':{'|'.join(map(str,k)):dict(v) for k,v in counts.items()},
            'within_family_up_down_same_matched_block':{'|'.join(map(str,k)):v for k,v in opposition.items()},
            'orientation':'0→1 and 1→2; independent chains at matched block, no actual dynamical trajectory'}
def main():
    p=argparse.ArgumentParser();p.add_argument('data',type=Path);p.add_argument('measurements',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--private',type=Path,required=True);p.add_argument('--workers',type=int,default=2);a=p.parse_args()
    X=np.load(a.data,allow_pickle=False)['X'];rows=json.loads(a.measurements.read_text())
    fam=collections.defaultdict(list)
    for f,v in rows[0]['views']['A128']['fields'].items():fam[v['class']].append(f)
    fam={k:sorted(v) for k,v in fam.items()};assert sum(map(len,fam.values()))==29 and len(fam)==4
    phys,detail=reference(X);dump(a.private,detail)
    jobs=list(itertools.product(range(2),ACQ,('RED','COMP_AB','COMP_AC'),('Q1','Q2')))
    results={}
    with ProcessPoolExecutor(max_workers=a.workers,initializer=init_score,initargs=(rows,fam)) as ex:
        for key,out in ex.map(score,jobs):results[key]=out;print(key,flush=True)
    result={'data_sha256':hashlib.sha256(a.data.read_bytes()).hexdigest(),'measurements_sha256':hashlib.sha256(a.measurements.read_bytes()).hexdigest(),'families':fam,'physical_reference':phys,
            'prediction':results,'signed_Q4':signed(rows,fam),'n_model_fits':sum(2*len(x) for x in results.values()),'n_independent_blocks_each_system_split':12,
            'C7':'NO_VALID_PHYSICAL_TIME_NULL','C8':'FINITE_SIZE/TROTTER_AND_ALGORITHMIC_ORDER_NOT_PHYSICAL','C9':'NO_INDEPENDENT_INSTRUMENT_CALIBRATION','C10':'SCALAR_COUNT_EQUAL_NOT_PHYSICAL_COST','reference4':'NOT_TESTED'}
    dump(a.out,result)
if __name__=='__main__':main()
