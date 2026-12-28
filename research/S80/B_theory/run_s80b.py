#!/usr/bin/env python3
"""S80-B synthetic scale-law bank; DEV fit then frozen HELD evaluation."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from scipy.special import expit

HERE=Path(__file__).resolve().parent
P=json.loads((HERE/'protocol.json').read_text())
X=np.asarray(P['support_t_log_L_over_L0']); Y=np.asarray(P['target_t_log_L_over_L0'])
I=np.asarray(P['interval_index_pairs'])
MODELS=['LOG_INTEGRAL','LENGTH_POLY','POWER','SATURATING','SPLINE','CONSTANT']
ALPHAS=[0.,.0001,.001,.01,.1,1.]
SL=.04; SD=.09
def digest(x): return hashlib.sha256(x.read_bytes()).hexdigest()
def dump(obj,p): p.write_text(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def draw(family,seed):
    rng=np.random.default_rng(seed)
    r=float(rng.choice([2,4,6])); b=float(rng.uniform(-.4,.4)); br=float(rng.uniform(-.4,.4)); l0=float(rng.choice([.125,.5,1,4,16]))
    # All profiles have independent, bounded amplitudes, no use of model selection.
    a,c,e=rng.uniform(-.4,.4,3)
    freq=float(rng.uniform(2.2,4.2)); k=float(rng.uniform(.65,1.8)); knot=float(rng.uniform(.1,1.4)); phase=float(rng.uniform(-1.,1.))
    def curve(t):
        l=np.exp(t)
        if family=='log_flow':
            f=a*t+c*t*t/2+e*t*t*t/3; d=a+c*t+e*t*t
        elif family=='length_power':
            f=a*t+c*(np.exp(.55*t)-1)+e*(np.exp(-.55*t)-1); d=a+.55*c*np.exp(.55*t)-.55*e*np.exp(-.55*t)
        elif family=='saturating':
            f=a*t+c*(l/(.6+l)-1/1.6)+e*(l/(3+l)-.25); d=a+c*.6*l/(.6+l)**2+e*3*l/(3+l)**2
        elif family=='log_periodic':
            f=a*t+(.25+c*.3)*(np.sin(freq*t+phase)-np.sin(phase))+e*t*t/6; d=a+(.25+c*.3)*freq*np.cos(freq*t+phase)+e*t/3
        elif family=='smooth_crossover':
            # Smooth slope crossover from negative to positive or reversed, not assumed physical.
            f=a*t+(c+.35)*(np.logaddexp(0,4*k*(t-knot))-np.logaddexp(0,-4*k*knot))/(4*k)+e*t*t/4
            d=a+(c+.35)*expit(4*k*(t-knot))+e*t/2
        elif family=='two_crossover':
            v1=4*k*(t-knot); v2=5*k*(t-knot-.6)
            f=a*t+(c+.45)*(np.logaddexp(0,v1)-np.logaddexp(0,-4*k*knot))/(4*k)-(e+.45)*(np.logaddexp(0,v2)-np.logaddexp(0,-5*k*(knot+.6)))/(5*k)
            d=a+(c+.45)*expit(v1)-(e+.45)*expit(v2)
        else: raise ValueError(family)
        return b+f,d
    fx,dx=curve(X); fy,dy=curve(Y)
    # Distinct measured channels at support, and independent withheld endpoints.
    rq=br+r*X
    lq=rq+fx+rng.normal(0,SL,len(X)); lr=rq+rng.normal(0,SL,len(X))
    dq=r+dx+rng.normal(0,SD,len(X)); dr=r+rng.normal(0,SD,len(X))
    lr_true=br+r*Y; lq_true=lr_true+fy
    target_q=lq_true+rng.normal(0,SL,len(Y)); target_r=lr_true+rng.normal(0,SL,len(Y))
    return dict(seed=seed,family=family,r=r,L0=l0,parameters=[a,c,e,b,br,freq,k,knot,phase],
                support_log_q=lq.tolist(),support_log_r=lr.tolist(),support_dq=dq.tolist(),support_dr=dr.tolist(),
                target_log_q=target_q.tolist(),target_log_r=target_r.tolist(),
                true_f_target=fy.tolist(),true_d_target=dy.tolist())
def groups(split):
    v=P['groups'][split]
    return [draw(f,v['seed_start']+i*v['per_family']+j) for i,f in enumerate(v['families']) for j in range(v['per_family'])]
def basis(name,t):
    o=np.ones_like(t); z=np.zeros_like(t); l=np.exp(t); u=l-1
    if name=='LOG_INTEGRAL': arr=[o,t,t*t/2,t*t*t/3]; der=[z,o,t,t*t]
    elif name=='LENGTH_POLY': arr=[o,u,u*u/2,u*u*u/3]; der=[z,l,l*u,l*u*u]
    elif name=='POWER':
        p=np.exp(.55*t); q=np.exp(-.55*t); arr=[o,t,p-1,q-1]; der=[z,o,.55*p,-.55*q]
    elif name=='SATURATING': arr=[o,t,l/(.6+l)-1/1.6,l/(3+l)-.25]; der=[z,o,.6*l/(.6+l)**2,3*l/(3+l)**2]
    elif name=='SPLINE':
        c=np.maximum(t,0); d=np.maximum(t-.65,0); arr=[o,t,c*c/2,d*d/2]; der=[z,o,c,d]
    elif name=='CONSTANT': arr=[o,t]; der=[z,o]
    else: raise ValueError(name)
    return np.column_stack(arr),np.column_stack(der)
def contrast(values):
    return values[I[:,1]]-values[I[:,0]]
def measured(g):return contrast(np.asarray(g['target_log_q'])-np.asarray(g['target_log_r']))
def true_target(g):return contrast(np.asarray(g['true_f_target']))
def predictor(g,name,alpha):
    x,d=basis(name,X); B=np.vstack([x/(SL*np.sqrt(2)),d/(SD*np.sqrt(2))])
    y=np.r_[np.asarray(g['support_log_q'])-g['support_log_r'], np.zeros(6)]
    y[:6]/=SL*np.sqrt(2)
    y[6:]=(np.asarray(g['support_dq'])-g['support_dr'])/(SD*np.sqrt(2))
    scale=np.sqrt(np.mean(B**2,axis=0)); design=B/scale
    pen=np.eye(B.shape[1]); pen[0,0]=0
    c=np.linalg.lstsq(np.vstack([design,np.sqrt(alpha*len(B))*pen]),np.r_[y,np.zeros(B.shape[1])],rcond=None)[0]/scale
    v=basis(name,Y)[0]@c
    return c,contrast(v)
def mseloss(g,v): return float(np.mean((v-measured(g))**2))
def optimize(dev):
    rows={}; selection={}
    for name in MODELS:
        batch=[]
        for alpha in ALPHAS:
            rec=[]
            for g in dev:
                coef,v=predictor(g,name,alpha)
                rec.append({'seed':g['seed'],'coef':coef.tolist(),'pred':v.tolist(),'mse':mseloss(g,v)})
            batch.append({'alpha':alpha,'mse':float(np.mean([r['mse'] for r in rec])),'fits':rec})
        rows[name]=batch
        best=min(batch,key=lambda r:r['mse'])
        selection[name]={'alpha':best['alpha'],'mse':best['mse']}
    comp=min([m for m in MODELS if m not in {'LOG_INTEGRAL','CONSTANT'}],key=lambda x:selection[x]['mse'])
    return {'protocol_sha':digest(HERE/'protocol.json'),'source_sha':digest(HERE/'run_s80b.py'),'dev_rows':rows,'selected':selection,'best_matched_alternative':comp}
def inference(x,seed):
    rng=np.random.default_rng(seed); x=np.asarray(x)
    boot=np.mean(rng.choice(x,(20000,len(x)),replace=True),axis=1)
    z=(rng.integers(2,size=(19999,len(x)))*2-1)*x
    p=(1+int(np.count_nonzero(z.mean(axis=1)>=x.mean())))/20000
    return dict(n=len(x),gain=float(x.mean()),ci95=np.quantile(boot,[.025,.975]).tolist(),p=p)
def holm(rows):
    order=sorted(range(len(rows)),key=lambda i:rows[i]['p']); cur=0.
    for rank,k in enumerate(order):
        cur=max(cur,min(1.,rows[k]['p']*(len(rows)-rank)));rows[k]['holm']=cur
        rows[k]['pass']=cur<=.05 and rows[k]['ci95'][0]>.0025
def evaluation(held,fit):
    preds={m:[] for m in MODELS}; losses={}
    for g in held:
        for m in MODELS:
            c,v=predictor(g,m,fit['selected'][m]['alpha'])
            err=(v-measured(g))**2; true_err=(v-true_target(g))**2
            preds[m].append(dict(seed=g['seed'],family=g['family'],coef=c.tolist(),pred=v.tolist(),error_measured=err.tolist(),error_true=true_err.tolist()))
    fam=np.asarray([g['family'] for g in held]); unseen=~np.isin(fam,P['groups']['DEV']['families'])
    parts={'all':np.ones(len(held),bool),'unseen':unseen,**{k:fam==k for k in sorted(set(fam))}}
    for m,recs in preds.items():
        e=np.asarray([r['error_measured'] for r in recs]); et=np.asarray([r['error_true'] for r in recs])
        losses[m]={k:dict(groups=int(mask.sum()),mse=float(e[mask].mean()),true_mse=float(et[mask].mean()),interpolation=float(e[mask,:2].mean()),extrapolation=float(e[mask,2:].mean())) for k,mask in parts.items()}
    comp=fit['best_matched_alternative']; e={m:np.asarray([r['error_measured'] for r in rs]).mean(axis=1) for m,rs in preds.items()}
    gates=[dict(gate='G1',left='CONSTANT',**inference(e['CONSTANT']-e['LOG_INTEGRAL'],8002911)),
           dict(gate='G2',left=comp,**inference(e[comp]-e['LOG_INTEGRAL'],8002912)),
           dict(gate='G3',left=comp,**inference((e[comp]-e['LOG_INTEGRAL'])[unseen],8002913))]
    holm(gates)
    penalties={f:losses['LOG_INTEGRAL'][f]['mse']-losses[comp][f]['mse'] for f in sorted(set(fam))}
    gates.append(dict(gate='G4',coverage=1.0,penalties=penalties,**{'pass':bool(max(penalties.values())<=.01)}))
    return preds,dict(groups=len(held),selected=fit['selected'],best_matched_alternative=comp,losses=losses,gates=gates,adoption=all(x['pass'] for x in gates),interpretation='synthetic conditional prediction, not universal law or reference validation')
def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['dev','held']);p.add_argument('--out',type=Path,required=True);p.add_argument('--fit',type=Path);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    if a.mode=='dev':
        g=groups('DEV'); dump(g,a.out/'groups.json');fit=optimize(g);dump(fit,a.out/'fit.json')
    else:
        if a.fit is None:raise ValueError('frozen fit required')
        fit=json.loads(a.fit.read_text())
        assert fit['protocol_sha']==digest(HERE/'protocol.json') and fit['source_sha']==digest(HERE/'run_s80b.py')
        g=groups('HELD');dump(g,a.out/'groups.json')
        pred,res=evaluation(g,fit);dump(pred,a.out/'predictions.json');dump(res,a.out/'summary.json')
if __name__=='__main__':main()
