"""Independent calculation of causal decomposition, model application, metrics."""
from __future__ import annotations
import argparse,hashlib,itertools,json,math,sys
from pathlib import Path
import numpy as np
from scipy.io import loadmat
ROOT=Path(__file__).resolve().parent
CHANNELS=['smcAC','smcDC','vib_table','vib_spindle','AE_table','AE_spindle']
F3_CHANNELS=['smcAC','AE_table']
tests=0
def read(p):return json.loads(Path(p).read_text())
def ck(e,msg):
    global tests;tests+=1
    if not e:raise AssertionError(msg)
def close(x,y,tol=1e-9):
    if x is None or y is None:return x is y
    return bool(np.allclose(x,y,rtol=tol,atol=tol))
def sha(x):return hashlib.sha256(x).hexdigest()
def scalar(v):
    a=np.asarray(v)
    return float(a.item()) if a.size==1 and np.isfinite(a.item()) else None
def altstats(a):
    n=len(a);m=math.fsum(float(v) for v in a)/n;d=np.array(a)-m;ss=math.fsum(float(v*v) for v in d)
    lag=math.fsum(float(x*y) for x,y in zip(d[1:],d[:-1]))/ss if ss>0 else 0
    t=np.arange(n,dtype=float)
    slope=np.linalg.lstsq(np.column_stack([np.ones(n),t-t.mean()]),d,rcond=None)[0][1]
    return [m,math.sqrt(ss/n),math.sqrt(math.fsum(float(v*v) for v in a)/n),np.median(a),np.quantile(a,.75)-np.quantile(a,.25),float(slope),math.fsum(abs(float(x-y)) for x,y in zip(a[1:],a[:-1]))/(n-1),lag]
def independent_decomp(a):
    v=np.lib.stride_tricks.sliding_window_view(a,128)
    t=np.arange(-128,0,dtype=float)
    X=np.column_stack([np.ones(128),t])
    # Fit each independent historical segment as RHS. Intercept predicts the next sample.
    b=np.linalg.lstsq(X,v[:256].T,rcond=None)[0][0]
    return a[128:],b,a[128:]-b
def vfeatures(r,group,branch):
    if r['status']!='OK':return None
    b=list(r['base']);s=r['simple']
    if group=='macro':
        if r['macro_status']!='OK':return None
        m=r['macro']
        x={'BASE':[],'RAW_CUR':s['raw'],'RAW_HISTORY':m['history']+s['raw'],'MACRO_RESID':m['resid'],'MACRO_TREND':m['trend'],'MACRO_PAIR':m['trend']+m['resid']}[branch]
        return b+x
    t={'BASE':[],'RAW':s['raw'],'RAW_HIST':s['hist']+s['raw'],'RESID':s['resid'],'TREND':s['trend'],'PAIR':s['trend']+s['resid'],'RAW_RESID':s['raw']+s['resid']}
    if branch in t:return b+t[branch]
    def f3v(name):
        out=[]
        for ch in F3_CHANNELS:
            for field,val in sorted(r['f3'][ch][name]['fields'].items()):
                v=val['value']
                if field=='SpectralRegime':out +=[None,None] if v is None else [int(v=='powerlaw_fbm'),int(v=='nonqualified_spectrum')]
                else:out.append(v if isinstance(v,(float,int)) else None)
        return out
    if branch=='RAW29':return b+t['RAW']+f3v('raw')
    if branch=='RESID29':return b+t['RESID']+f3v('resid')
    if branch=='PAIR29':return b+t['PAIR']+f3v('raw')+f3v('resid')
    raise ValueError(branch)
def transform_alt(v,fields):
    result=[];missing=0;oor=0
    for rec in fields:
        if rec['status']!='OK':continue
        a=v[rec['index']];absent=a is None or not math.isfinite(a)
        missing+=absent
        if absent:y=0.0
        else:
            oor+=(a<rec['minimum'] or a>rec['maximum']);y=(a-rec['median'])/rec['std']
        result.append(y)
        if rec['mask_feature']:result.append(float(absent))
    return result,missing,oor
def predict_alt(v,spec):
    if spec['kind']=='ridge':return spec['intercept']+math.fsum(a*b for a,b in zip(v,spec['coef']))
    x=np.array(v,np.float32);vs=[]
    for tr in spec['trees']:
        idx=0
        while tr['left'][idx]!=tr['right'][idx]:
            j=int(tr['feature'][idx]);idx=int(tr['right'][idx] if x[j]>tr['threshold'][idx] else tr['left'][idx])
        vs.append(float(tr['value'][idx]))
    return math.fsum(vs)/len(vs)
def pre_audit(rows,fit):
    for group,branches in fit.items():
        for branch,entry in branches.items():
            if entry['status']!='FIT':continue
            pairs=[(r,vfeatures(r,group,branch)) for r in rows if r['vb_mm'] is not None]
            pairs=[(r,v) for r,v in pairs if v is not None]
            ck([[r['case'],r['run']] for r,_ in pairs]==entry['train_ids'],'training IDs')
            X=np.array([v for r,v in pairs],float);groups=np.array([r['case'] for r,v in pairs])
            for f in entry['preprocessing']:
                a=X[:,f['index']];ok=np.isfinite(a);n=int(ok.sum());g=len(set(groups[ok]))
                ck(n==f['n_fit_finite'] and g==f['groups_fit_finite'],'training qualification counts')
                if f['status']=='OK':
                    v=a[ok];ck(close(np.median(v),f['median']) and close(np.std(v),f['std']) and close(v.min(),f['minimum']) and close(v.max(),f['maximum']),'training standardization')
                    ck((n<len(a))==f['mask_feature'],'missing-only indicator')
                elif f['status']=='REJECT_SUPPORT':ck(n<8 or g<4,'support reject')
                elif f['status']=='REJECT_DISPERSION':ck(np.std(a[ok])<=f['resolution_floor'],'resolution reject')
def score_alt(rr):
    by={}
    for case in sorted(set(r['case'] for r in rr)):
        vv=[abs(r['vb_mm']-r['pred_mm']) for r in rr if r['case']==case and r['pred_mm'] is not None and r['vb_mm'] is not None]
        by[str(case)]={'n':len(vv),'mae':math.fsum(vv)/len(vv) if len(vv)>=3 else None}
    return by
def contrast_alt(ref,cand,comparison,primary=False):
    cases=sorted(set(r['case'] for r in ref));d=[]
    for case in cases:
        d1={r['run']:r for r in ref if r['case']==case and r['vb_mm'] is not None and r['pred_mm'] is not None};d2={r['run']:r for r in cand if r['case']==case and r['vb_mm'] is not None and r['pred_mm'] is not None}
        ix=sorted(set(d1)&set(d2));n=len(ix)
        a=math.fsum(abs(d1[i]['vb_mm']-d1[i]['pred_mm']) for i in ix)/n if n>=3 else None
        b=math.fsum(abs(d2[i]['vb_mm']-d2[i]['pred_mm']) for i in ix)/n if n>=3 else None
        rr=comparison['by_case'][str(case)]
        ck(rr['common_n']==n and rr['ref_n']==len(d1) and rr['cand_n']==len(d2) and close(rr['ref_mae'],a) and close(rr['cand_mae'],b),'paired case score')
        if a is not None:d.append((a,b))
    ck(comparison['n_groups']==len(d),'paired groups')
    if len(d)!=8:
        ck(comparison['gain_mm'] is None and comparison['ci95'] is None and comparison['p'] is None,'global missing')
        return
    a,b=map(np.array,zip(*d));gap=a-b;gain=math.fsum(gap)/len(gap);r=np.mean(a);c=np.mean(b)
    ck(close(comparison['gain_mm'],gain) and close(comparison['ref_balanced_mae'],r) and close(comparison['cand_balanced_mae'],c),'balanced paired contrast')
    if primary:
        rng=np.random.default_rng(83003);idx=rng.integers(0,8,size=(20000,8));ci=np.quantile(gap[idx].mean(axis=1),[.025,.975])
        p=sum(math.fsum(v*s for v,s in zip(gap,sgn))/8>=gain-1e-14 for sgn in itertools.product([-1,1],repeat=8))/256
        ck(close(ci,comparison['ci95']) and close(p,comparison['p']),'independent CI and exact signs')
def audit_split(raw,rows,fit,preds,summ):
    maxstats=0.;nb=0;maxpred=0.
    rows_by={(r['case'],r['run']):r for r in rows}
    ids=set(rows_by)
    for q in raw:
        id=(int(q['case']),int(q['run']))
        if id not in ids:continue
        r=rows_by[id];vb=scalar(q['VB'])
        if vb is not None and vb<0:vb=None
        ck(close(vb,r['vb_mm']),'source target and missingness')
        if r['status']!='OK':continue
        for j,ch in enumerate(CHANNELS):
            a=np.asarray(q[ch],float)[2872:3256]
            ck(sha(np.asarray(a,dtype='<f8').tobytes())==r['diagnostics'][ch]['sha256_acquired_float64_le'],'common temporal support')
            x,b,res=independent_decomp(a)
            for key,arr in [('raw',x),('trend',b),('resid',res),('hist',a[:128])]:
                a0=altstats(arr);a1=r['simple'][key][8*j:8*j+8]
                # constant and nearly constant channels can have unstable lag normalization; compare with explicit float resolution.
                err=max(abs(float(x)-float(y)) for x,y in zip(a0[:7],a1[:7]));maxstats=max(maxstats,err)
                ck(close(a0[:7],a1[:7],tol=1e-8),'independent causal/statistics')
                if np.std(arr)>1e-10:ck(close(a0[7],a1[7],tol=1e-7),'lag statistic')
                else:ck(abs(a1[7])<=1+1e-12,'near constant lag bounded')
            if ch in F3_CHANNELS:
                for view in ['raw','resid']:
                    z=r['f3'][ch][view];ck(len(z['fields'])==29,'all typed F3 fields');nb+=1
        if r['macro_status']=='OK':
            h=[rows_by[(r['case'],r['run']-j)]['simple']['raw'] for j in [3,2,1]]
            b=np.linalg.lstsq(np.column_stack([np.ones(3),[-3,-2,-1]]),np.array(h),rcond=None)[0][0];res=np.array(r['simple']['raw'])-b
            ck(close(b,r['macro']['trend']) and close(res,r['macro']['resid']) and close(np.ravel(h),r['macro']['history']),'causal macro')
    for group,bs in preds.items():
        for branch,learners in bs.items():
            for learner,rr in learners.items():
                entry=fit[group][branch]
                for r,p in zip(rows,rr):
                    ck(r['case']==p['case'] and r['run']==p['run'] and close(r['vb_mm'],p['vb_mm']),'targets and group alignment')
                    v=vfeatures(r,group,branch)
                    if v is None or entry['status']!='FIT':ck(p['pred_mm'] is None,'unavailable')
                    else:
                        x,miss,oor=transform_alt(v,entry['preprocessing'])
                        pred=predict_alt(x,entry['models'][learner]);maxpred=max(maxpred,abs(pred-p['pred_mm']))
                        ck(close(pred,p['pred_mm']) and miss==p['missing_features'] and oor==p['ood_feature_count'],'independent frozen prediction')
                by=score_alt(rr);logged=summ['scores'][group][branch][learner]['by_case']
                for case,v in by.items():ck(logged[case]['n']==v['n'] and close(logged[case]['mae'],v['mae']),'independent grouped score')
    for key,v in summ['primary'].items():
        l,comparison=key.split(':');cand,ref=comparison.split('_vs_')
        contrast_alt(preds['micro'][ref][l],preds['micro'][cand][l],v,True)
    for group,comp in summ['secondary'].items():
        for key,v in comp.items():
            l,comparison=key.split(':');cand,ref=comparison.split('_vs_')
            contrast_alt(preds[group][ref][l],preds[group][cand][l],v)
    # Holm independently over ordered p, missing treated as p=1, no hidden missing contrast.
    ordered=sorted(summ['primary'].items(),key=lambda x:(1 if x[1]['p'] is None else x[1]['p'], list(summ['primary']).index(x[0])))
    prev=0.
    for i,(k,q) in enumerate(ordered):
        p=1 if q['p'] is None else q['p'];prev=max(prev,min(1,(len(ordered)-i)*p))
        if q['p'] is None:ck(q['p_holm'] is None and not q['criterion'],'global missing gate')
        else:
            ck(close(prev,q['p_holm']),'Holm')
            gate=q['gain_mm']>=.01 and q['relative_gain'] is not None and q['relative_gain']>=.10 and q['ci95'][0]>0 and prev<=.05
            ck(bool(gate)==q['criterion'],'criterion')
    return {'f3_batteries_structurally_audited':nb,'max_absolute_simple_stat_error':maxstats,'max_absolute_frozen_pred_error':maxpred}
def main():
    p=argparse.ArgumentParser();p.add_argument('--split',choices=['dev','held','both'],default='both');a=p.parse_args()
    raw=loadmat(ROOT/'raw/mill.mat',simplify_cells=True)['mill'];fit=read(ROOT/'dev/fit.json');dev=read(ROOT/'dev/measurements.json');pre_audit(dev,fit)
    out={}
    for split in ['dev','held'] if a.split=='both' else [a.split]:
        z=ROOT/split;rows=read(z/'measurements.json');out[split]=audit_split(raw,rows,fit,read(z/'predictions.json'),read(z/'summary.json'))
    out['assertions']=tests
    if a.split=='both':(ROOT/'audit.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
    print(out)
if __name__=='__main__':main()
