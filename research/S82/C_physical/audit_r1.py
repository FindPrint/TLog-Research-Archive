"""Independent replay of selected operations; no refitting the held reserve."""
import argparse, hashlib, json, math, struct
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
def read(p):return json.loads(Path(p).read_text())
def check(cond,name):
    global tests; tests+=1
    if not cond:raise AssertionError(name)
def parse_alt(raw):
    offsets=struct.unpack_from('<24I',raw,32)
    out=[];xy=[]
    for off in offsets:
        length=int.from_bytes(raw[off+2:off+4],'little')
        text=raw[off+32:off+length].decode('ascii',errors='ignore')
        import re
        # Independent pointer walk and metadata extraction.
        rx=float(re.search(r'RECEIVER_LOCATION ([0-9.]+)',text).group(1))
        sc=float(re.search(r'DESCALING_FACTOR ([0-9.E+-]+)',text).group(1))
        vals=struct.unpack_from('<1500f',raw,off+length)
        out.append([v*sc for v in vals]);xy.append(rx)
    return np.array(out),np.array(xy)
def phase_calc(y,f):
    # Explicit real sine/cosine, Tukey formula independent of SciPy.
    n=y.shape[1];j=np.arange(n,dtype=float);z=j/(n-1);w=np.ones(n)
    ix=z<.05;w[ix]=.5*(1+np.cos(np.pi*(20*z[ix]-1)))
    ix=z>.95;w[ix]=.5*(1+np.cos(np.pi*(20*z[ix]-19)))
    t=j*.001;v=(y-y.mean(axis=1,keepdims=True))*w
    return (v@np.cos(2*np.pi*f*t)-1j*(v@np.sin(2*np.pi*f*t)))/w.sum()
def recompute_record(raw,r,source):
    yy,x=parse_alt(raw);distance=np.abs(x-source)
    X=phase_calc(yy[:,500:],r['f_hz']); N=phase_calc(yy[:,:500],r['f_hz'])
    s=float(np.median(np.abs(X)/np.maximum(np.abs(N),1e-100)))
    K=np.array([i*.0025 for i in range(10,581)])
    phi=np.angle(X)
    d=phi[:,None]+distance[:,None]*K[None,:]
    curve=np.hypot(np.mean(np.cos(d),axis=0),np.mean(np.sin(d),axis=0))
    j=int(np.argmax(curve)); k=K[j];c=curve[j]
    r2=max(curve[abs(K-k)>.18])
    d=phi[:,None]-distance[:,None]*K[None,:]
    reverse=max(np.hypot(np.mean(np.cos(d),axis=0),np.mean(np.sin(d),axis=0)))
    vals=[k,c,s,r2,reverse]
    logged=[r[k] for k in ['k_rad_m','coherence','snr','runner','opposite_coherence']]
    error=float(max(abs(a-b) for a,b in zip(vals,logged)))
    check(np.allclose(vals,logged,rtol=2e-11,atol=2e-10),'phase independent')
    reasons=[]
    if s<2:reasons.append('SNR')
    if c<.6:reasons.append('coherence')
    if k<.05 or k>1.425:reasons.append('boundary')
    if c-r2<.05:reasons.append('ambiguous_peak')
    check(reasons==r['reasons'] and (not reasons)==r['eligible'],'guard')
    return error
def verify_fit(dev,fit):
    model=fit['models']; configs=sorted({s['config'] for s in dev})
    groups={g:[s for s in dev if s['config']==g and s['valid_n']>=4] for g in configs}
    xx=[];yy=[];ww=[]
    for g,shots in groups.items():
        for s in shots:
            rows=[r for r in s['rows'] if r['eligible']]
            for r in rows:
                xx.append(math.log(r['f_hz']));yy.append(math.log(r['k_rad_m']));ww.append(1/(len(configs)*len(shots)*len(rows)))
    x,y,w=np.array(xx),np.array(yy),np.array(ww)
    for p in [1,2,3,4,5,8]:
        a=math.fsum(w*(y-2/p*x))/math.fsum(w)
        check(abs(a-model[f'p{p}']['coef'][0])<1e-12,'fixed fit')
    for m,d in [('free_power',1),('quadratic',2)]:
        cols=np.array([x**i for i in range(d+1)])
        beta=np.linalg.solve((cols*w)@cols.T,(cols*w)@y)
        check(np.allclose(beta,model[m]['coef'][:d+1],rtol=1e-7,atol=1e-8),'free fit')
def verify_scores(shots,preds,fit,summary):
    for m,spec in fit['models'].items():
        a,b,c=spec['coef']; mlog=preds[m]
        groups={}
        for shot,log in zip(shots,mlog['shots']):
            check(log['id']==shot['id'],'shot alignment')
            errors=[]
            for r,x in zip(shot['rows'],log['points']):
                p=math.exp(a+b*math.log(r['f_hz'])+c*math.log(r['f_hz'])**2)
                e=abs(math.log(p/r['k_rad_m']))
                check(abs(p-x['pred_k_rad_m'])<1e-12 and abs(e-x['log_error'])<1e-12,'pred/error')
                use=shot['valid_n']>=4 and r['eligible'];check(use==x['used'],'eligibility frozen')
                if use:errors.append(e)
            med=math.fsum(errors)/len(errors) if errors else None
            check((med is None and log['mae'] is None) or (med is not None and abs(med-log['mae'])<1e-12),'shot mae')
            if med is not None:groups.setdefault(str(shot['config']),[]).append(med)
        agg=[]
        for g,entry in mlog['groups'].items():
            vals=groups.get(g,[]);ok=len(vals)>=3
            check(entry['admissible']==ok and entry['shot_n']==len(vals),'config count')
            if ok:
                v=math.fsum(vals)/len(vals);check(abs(v-entry['mae'])<1e-12,'group mae');agg.append(v)
            else:check(entry['mae'] is None,'missing group')
        if len(agg)==len(mlog['groups']):
            v=math.fsum(agg)/len(agg)
            check(abs(v-mlog['balanced_mae'])<1e-12 and abs(v-summary['mae'][m])<1e-12,'balanced mae')
        else:check(mlog['balanced_mae'] is None,'missing summary')
def main():
    global tests;tests=0
    fit=read(ROOT/'dev/fit.json');dev=read(ROOT/'dev/readings.json')
    verify_fit(dev,fit)
    maxerr=0; nv=0
    for split in ['dev','held']:
        shots=read(ROOT/split/'readings.json');pred=read(ROOT/split/'predictions.json');summary=read(ROOT/split/'summary.json')
        for shot in shots:
            raw=(ROOT/f'raw_{split}'/f"{shot['id']}.dat").read_bytes()
            check(hashlib.sha256(raw).hexdigest()==shot['sha256'],'raw binding')
            for r in shot['rows']:
                maxerr=max(maxerr,recompute_record(raw,r,shot['source_m']));nv+=1
        verify_scores(shots,pred,fit,summary)
    obj={'checks':tests,'phase_cells':nv,'max_abs_phase_recalculation_error':maxerr,'fit_recomputed':True,'scores_recomputed':True}
    (ROOT/'audit.json').write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n');print(obj)
if __name__=='__main__':main()
