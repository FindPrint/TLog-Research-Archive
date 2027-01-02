"""Held direction/nonequilibrium comparators, signed F3 views and measurement interventions."""
from __future__ import annotations
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,collections,hashlib,itertools,json,math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from generate import MECH,LS,SIGNS
from measure import FLUX,PAIRS
ROWS=None
FAMILIES=None
NAMES=None

def finite(x):return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)
def sgn(x,y):
    floor=32*abs(np.spacing(max(abs(x),abs(y))))
    return 0 if abs(y-x)<=floor else (1 if y>x else -1)
def numeric_field(q):return q['value'] if q['status']=='AVAILABLE_POINT' and finite(q['value']) else None
def rec_fields(r,window,flux,field):
    return r['views'][str(window)]['fields'][flux]['fields'][field]
def feature(r,n,variant_type,fields,fluxes):
    out={};view=r['views'][str(n)]
    use_shape='shape' in variant_type;use_power='power' in variant_type;use_direct='direct' in variant_type;use_signed='signed' in variant_type
    for f in fluxes:
        if use_shape:
            for k,x in view['shape'][f].items():out[f'{f}:shape:{k}']=x
        if use_power:
            for k,x in enumerate(view['power'][f]):
                if x is not None:out[f'{f}:power:{k}']=x
                else:out[f'{f}:category:power_missing:{k}']=1.
        for name in fields:
            q=view['fields'][f]['fields'][name];prefix=f'{f}:field:{name}';out[f'{prefix}:category:status={q["status"]}']=1.
            x=numeric_field(q)
            if x is not None:out[prefix]=x
            elif q['status']=='AVAILABLE_CATEGORY' and q['value'] is not None:
                out[f'{prefix}:category:value={q["value"]}']=1.
    if use_direct:
        # Signed observed currents and their magnitudes; missing physical local phase remains explicit.
        for k in ('mean_dx','mean_dy','local_plaquette_current'):
            x=view['current'][k]
            if x is not None:out['direct:'+k]=x;out['direct:abs:'+k]=abs(x)
            else:out['direct:category:missing:'+k]=1.
        for p,xs in view['cross_phase'].items():
            for i,x in enumerate(xs):
                if x is not None:out[f'cross:{p}:{i}']=x;out[f'cross:abs:{p}:{i}']=abs(x)
                else:out[f'cross:category:missing:{p}:{i}']=1.
    if use_signed:
        # Within-estimand paired flux and adjacent-scale contrasts kept individually.
        for f,g in PAIRS:
            if f not in fluxes or g not in fluxes:continue
            for k in fields:
                q=view['fields'][f]['fields'][k];w=view['fields'][g]['fields'][k]
                x,y=numeric_field(q),numeric_field(w);p=f'signed:pair:{f}:{g}:{k}'
                if x is not None and y is not None and q['unit']==w['unit']:
                    out[p]=y-x;out[p+':sign']=sgn(x,y)
                else:out[p+':category:unavailable']=1.
        if n>64:
            for m,l in ((64,128),(128,256)):
                if l>n:continue
                for f in fluxes:
                    for k in fields:
                        q=rec_fields(r,m,f,k);w=rec_fields(r,l,f,k);x,y=numeric_field(q),numeric_field(w);p=f'signed:scale:{f}:{k}:{m}:{l}'
                        if x is not None and y is not None and q['unit']==w['unit']:
                            out[p]=y-x;out[p+':sign']=sgn(x,y)
                        else:out[p+':category:unavailable']=1.
    return out

def matrix(tr,te):
    keys=sorted({k for r in tr for k in r});A=np.zeros((len(tr),len(keys)));B=np.zeros((len(te),len(keys)));zero=0
    for j,k in enumerate(keys):
        if ':category:' in k or k.endswith(':sign'):
            A[:,j]=[r.get(k,0.) for r in tr];B[:,j]=[r.get(k,0.) for r in te];continue
        x=np.array([r.get(k,np.nan) for r in tr]);y=np.array([r.get(k,np.nan) for r in te]);v=x[np.isfinite(x)]
        if len(v)<2:zero+=1;continue
        m=np.median(v);mad=1.4826*np.median(abs(v-m));floor=32*abs(np.spacing(max(abs(float(v.max())),abs(float(v.min())))))
        if mad<=floor:zero+=1;continue
        A[:,j]=np.clip((np.where(np.isfinite(x),x,m)-m)/mad,-8,8)
        B[:,j]=np.clip((np.where(np.isfinite(y),y,m)-m)/mad,-8,8)
    return A,B,zero
def label(r,task):return int(r['key'][4]==2) if task=='Qdir' else int(r['key'][4]!=1)
def keep(r,i,task,split,variant):
    key=r['key'];return key[0]==i and key[2]==split and r['variant']==variant and (task=='Qnoneq' or key[4]!=1)
def perf(p,y,te):
    by=[]
    for L,k in itertools.product(range(2),range(8)):
        ii=[n for n,r in enumerate(te) if r['key'][1]==L and r['key'][3]==k]
        assert len(ii)>0
        by.append(float(np.mean((p[ii]-y[ii])**2)))
    return {'brier':float(np.mean((p-y)**2)),'accuracy':float(np.mean((p>=.5)==y)),'n_samples':len(p),'n_independent_L_block_groups':16,'block_brier':by}
def init(r,fs):
    global ROWS,FAMILIES,NAMES
    ROWS=r;FAMILIES=fs;NAMES=sorted({v for ls in fs.values() for v in ls})
def score(job):
    i,n,task=job;tr=[r for r in ROWS if keep(r,i,task,0,'clean')];te=[r for r in ROWS if keep(r,i,task,1,'clean')]
    variants={'shape':('shape',[]),'power':('power',[]),'shape_power':('shape_power',[]),
        'direct_phase':('direct',[]),'all29':('shape_power',NAMES),'all29_signed':('shape_power_signed',NAMES),
        **{f'field:{f}':('shape_power',[f]) for f in NAMES},
        **{f'family:{k}':('shape_power',v) for k,v in FAMILIES.items()},
        **{f'pair:{u}+{v}':('shape_power',FAMILIES[u]+FAMILIES[v]) for u,v in itertools.combinations(sorted(FAMILIES),2)}}
    projection_flux=('cos_y','sin_y') if i==0 else ('cos_x','sin_x')
    variants.update({'projection_shape':('shape',[]),'projection_power':('power',[]),'projection_all29':('shape_power',NAMES)})
    yt=np.array([label(r,task) for r in tr]);y=np.array([label(r,task) for r in te]);out={}
    for name,(kind,fields) in variants.items():
        fl=projection_flux if name.startswith('projection') else FLUX
        T=[feature(r,n,kind,fields,fl) for r in tr];V=[feature(r,n,kind,fields,fl) for r in te]
        # Add intervention evaluation only to predeclared long frozen models.
        interventions={}
        if n==256 and name in ('shape_power','all29','all29_signed','direct_phase','projection_all29'):
            for variant in ('noise','coarse','reflected'):
                uu=[r for r in ROWS if keep(r,i,task,1,variant)]
                assert [r['key'] for r in uu]==[r['key'] for r in te]
                interventions[variant]=(uu,[feature(r,n,kind,fields,fl) for r in uu])
            if name=='projection_all29':
                assert V==interventions['reflected'][1]
        lengths=[len(V)]+[len(v) for _,v in interventions.values()]
        allV=V+[r for _,vv in interventions.values() for r in vv]
        A,B,zero=matrix(T,allV)
        mods={'LR':LogisticRegression(C=1,max_iter=1000,random_state=1225),'ET':ExtraTreesClassifier(n_estimators=64,min_samples_leaf=2,random_state=1225,n_jobs=1)}
        values={}
        for m,model in mods.items():
            model.fit(A,yt);p=model.predict_proba(B)[:,1];row={'clean':perf(p[:len(V)],y,te)}
            cursor=len(V)
            for vv,(uu,_) in interventions.items():
                seg=p[cursor:cursor+len(uu)];cursor+=len(uu);row[vv]=perf(seg,y,uu)
                if name=='projection_all29' and vv=='reflected':assert np.array_equal(seg,p[:len(V)])
            values[m]=row
        out[name]={'models':values,'n_features':A.shape[1],'unresolved_numeric_zeroed':zero}
    return f'{MECH[i]}:{n}:{task}',out

def current_summary(rows):
    result={}
    for i,variant,n in itertools.product(range(2),('clean','noise','coarse','reflected'),(64,128,256)):
        if variant!='clean' and n!=256:continue
        r=[q for q in rows if q['key'][0]==i and q['key'][2]==1 and q['variant']==variant];key='mean_dx' if i==0 else 'local_plaquette_current'
        values=collections.defaultdict(list)
        for q in r:values[SIGNS[q['key'][4]]].append(q['views'][str(n)]['current'][key])
        correct=nonzero=eligible=total=0
        for sign in (-1,1):
            for x in values[sign]:
                total+=1
                if finite(x):
                    eligible+=1
                    if x!=0:nonzero+=1;correct+=int(np.sign(x)==sign)
        result[f'{MECH[i]}:{variant}:{n}']={'direction_total':total,'current_available':eligible,'nonzero_direction_calls':nonzero,'correct_oriented_calls':correct,
             'per_sign_mean':{str(k):float(np.mean([x for x in v if finite(x)])) if any(finite(x) for x in v) else None for k,v in values.items()},
             'reversible_nonzero_observed':sum(finite(x) and x!=0 for x in values[0]),'reversible_samples':len(values[0])}
    return result

def reversal(rows):
    index={(tuple(r['key']),r['variant']):r for r in rows};counts=collections.defaultdict(collections.Counter);maximum=collections.Counter();paired=0;alg_checks=0;alg_error=0.
    for r in rows:
        if r['variant']!='reversed':continue
        a=index[(tuple(r['key']),'clean')]['views']['256'];b=r['views']['256'];paired+=1
        for f in FLUX:
            for k,x in a['shape'][f].items():maximum['shape_abs']=max(maximum['shape_abs'],abs(x-b['shape'][f][k]))
            for x,y in zip(a['power'][f],b['power'][f]):
                assert (x is None)==(y is None)
                if x is not None:maximum['power_abs']=max(maximum['power_abs'],abs(x-y))
            for name,q in a['fields'][f]['fields'].items():
                w=b['fields'][f]['fields'][name];key=MECH[r['key'][0]]+'|'+name
                x,y=numeric_field(q),numeric_field(w)
                if x is not None and y is not None:counts[key]['equal_32ulp' if sgn(x,y)==0 else 'changed_numeric']+=1
                elif q['status']==w['status']=='AVAILABLE_CATEGORY':counts[key]['equal_category' if q['value']==w['value'] else 'changed_category']+=1
                else:counts[key]['unavailable_or_status_change']+=1
            for v in (a,b):
                q=v['fields'][f]['fields'];x,y=numeric_field(q['SpectralBeta']),numeric_field(q['SpectralDimensionBruteInfo'])
                if x is not None and y is not None:alg_checks+=1;alg_error=max(alg_error,abs(y-(5-x)/2))
        for k,xs in a['cross_phase'].items():
            for x,y in zip(xs,b['cross_phase'][k]):
                assert (x is None)==(y is None)
                if x is not None:maximum['cross_phase_sign_reversal_abs']=max(maximum['cross_phase_sign_reversal_abs'],abs(x+y))
        for k in ('mean_dx','mean_dy','local_plaquette_current'):
            x=a['current'][k];y=b['current'][k]
            if x is not None and y is not None:maximum['current_sign_reversal_abs']=max(maximum['current_sign_reversal_abs'],abs(x+y))
    assert maximum['shape_abs']<1e-12 and maximum['power_abs']<1e-12 and maximum['cross_phase_sign_reversal_abs']<1e-12 and maximum['current_sign_reversal_abs']<1e-12
    return {'paired_reversals':paired,'maxima':dict(maximum),'per_field':{k:dict(v) for k,v in counts.items()},'spectral_algebraic_pair_checks':alg_checks,'spectral_algebraic_max_abs_error':alg_error}
def main():
    p=argparse.ArgumentParser();p.add_argument('measurements',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--workers',type=int,default=3);a=p.parse_args()
    rows=json.loads(a.measurements.read_text());families=collections.defaultdict(list)
    for f,q in rows[0]['views']['64']['fields']['cos_x']['fields'].items():families[q['class']].append(f)
    families={k:sorted(v) for k,v in families.items()};assert sum(map(len,families.values()))==29 and len(families)==4
    jobs=list(itertools.product(range(2),(64,128,256),('Qdir','Qnoneq')));out={}
    with ProcessPoolExecutor(max_workers=a.workers,initializer=init,initargs=(rows,families)) as ex:
        for key,v in ex.map(score,jobs):out[key]=v;print(key,flush=True)
    result={'measurements_sha256':hashlib.sha256(a.measurements.read_bytes()).hexdigest(),'families':families,'prediction':out,
      'n_model_fits':sum(len(v)*2 for v in out.values()),'direct_current':current_summary(rows),'reversal':reversal(rows),
      'projection_reflection_features_and_predictions_equal':True,'physical_direction_under_unknown_orientation':'NOT_IDENTIFIABLE',
      'reference4':'NOT_TESTED_FOR_DIRECTION','real_validation':False}
    a.out.write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':main()
