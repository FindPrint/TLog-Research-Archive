#!/usr/bin/env python3
"""S105-D independent simulation of Gaussian spectral fluctuation integrals."""
import argparse, json, math, pathlib, hashlib
import numpy as np
ROOT = pathlib.Path(__file__).parent
P = json.loads((ROOT/'protocol.json').read_text())
def slope(b, q):
    t = np.log(b)
    return float(np.dot(t-t.mean(),np.log(q))/np.sum((t-t.mean())**2))
def canon(o):
    return json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+'\n'
def shell_sample(rng,D,p,b,n,family):
    # Uniform in log radius; exact Jacobian r^D log 2 for declared k-space measure.
    r=np.exp(rng.uniform(-math.log(b),math.log(2/b),n))
    if family=='anisotropic lattice dispersion':
        g=rng.normal(size=(n,D))
        direction=g/np.linalg.norm(g,axis=1,keepdims=True)
        k=r[:,None]*direction
        # Fixed, known weights, not inferred from held data.
        omega=np.sum(4*np.sin(k/2)**2*np.linspace(.7,1.3,D)[None,:],axis=1)
    else:
        omega=r**2
    stiffness=omega**p
    if family=='mixed stiffness Omega^p + 0.04 Omega, continuum':
        stiffness=stiffness+.04*omega
    x=rng.normal(size=n)/np.sqrt(stiffness)  # independent equilibrium field amplitudes
    weights=r**D*math.log(2)
    q=float(np.mean(weights*x*x))
    if family=='hidden radial measurement filter |k|^-1':
        y=x/r
        return q,float(np.mean(weights*y*y)),float(np.mean(weights*(y*r)**2))
    return q
def generate(name):
    spec=P[name]
    rng=np.random.default_rng(spec['seed'])
    out=[]
    families=spec.get('families',[spec.get('family')])
    for family in families:
      for p in spec['orders']:
        for D in spec['dimensions']:
          for j in range(spec.get('groups_per_dimension_order_family',spec.get('groups_per_dimension_order'))):
            b=spec['scales']
            raw=[shell_sample(rng,D,p,v,P['samples_per_shell'],family) for v in b]
            row={'family':family,'D':D,'p':p,'rep':j,'b':b}
            if name=='challenge':
                q,y,c=np.array(raw).T
                row.update(q=q.tolist(),observed=y.tolist(),corrected=c.tolist(),
                           slope=slope(b,q),observed_slope=slope(b,y),corrected_slope=slope(b,c))
            else:
                row.update(q=raw,slope=slope(b,raw))
            out.append(row)
    return out
def cumulative():
    rows=[]
    for split,seed in [('train',P['cumulative']['seed']),('held',P['cumulative']['seed']+1)]:
      rng=np.random.default_rng(seed)
      b=P[split]['scales']
      for p in P['train']['orders']:
        D=2*p
        for j in range(P['cumulative']['groups_per_order']):
            q=[]
            for v in b:
                n=P['cumulative']['samples_per_integral']
                r=np.exp(rng.uniform(-math.log(v),0,n))
                x=rng.normal(size=n)/r**p
                q.append(float(np.mean(x*x*r**D)*math.log(v)))
            rows.append({'split':split,'D':D,'p':p,'rep':j,'b':b,'q':q})
    return rows
def trainfit(rows):
    fit={}
    for p in P['train']['orders']:
        a=[r for r in rows if r['p']==p]
        x=np.array([r['D'] for r in a]); y=np.array([r['slope'] for r in a])
        fit[str(p)]={'free_R':float(np.mean(x+y)),'affine':np.polyfit(x,y,1).tolist()}
    fit['common_R']=float(np.mean([r['D']+r['slope'] for r in rows]))
    return fit
def bootstrap_gain(ds,gs,seed):
    rng=np.random.default_rng(seed)
    draws=np.zeros(2000)
    for D in sorted(set(ds)):
        v=gs[ds==D]
        draws+=v[rng.integers(0,len(v),size=(2000,len(v)))].sum(axis=1)
    return np.quantile(draws/len(ds),[.005,.995]).tolist()
def assess(data):
    fit=data['fit']
    res={}
    gates={k:True for k in P['gates']}
    inds=0
    for fam in P['held']['families']:
      res[fam]={}
      for p in P['held']['orders']:
        rr=[r for r in data['held'] if r['family']==fam and r['p']==p]
        D=np.array([r['D'] for r in rr]); y=np.array([r['slope'] for r in rr])
        errs={str(R):np.abs(y-(R-D)) for R in [2,4,6]}
        correct=errs[str(2*p)]
        x=fit[str(p)]
        ma={k:float(np.mean(v)) for k,v in errs.items()}
        ma.update(free_R=float(np.mean(abs(y-(x['free_R']-D)))),
                  affine=float(np.mean(abs(y-np.polyval(x['affine'],D)))),
                  common_R=float(np.mean(abs(y-(fit['common_R']-D)))))
        gains={}
        for R in [2,4,6]:
            if R==2*p: continue
            v=errs[str(R)]-correct
            inds+=1
            ci=bootstrap_gain(D,v,1054117+inds)
            gains[str(R)]={'gain':float(v.mean()),'CI99':ci}
            gates['G1'] &= bool(v.mean()>=.5 and ci[0]>0)
        marginal=float(np.max(correct[D==2*p]))
        gates['G2'] &= bool(abs(x['free_R']-2*p)<=.25 and ma['free_R']<=.25)
        gates['G3'] &= bool(ma[str(2*p)]<=.25 and marginal<=.25)
        res[fam][str(p)]={'N':len(rr),'MAE':ma,'fixed_gain':gains,'max_marginal_abs_slope':marginal}
    ch={}
    for p in P['challenge']['orders']:
        rr=[r for r in data['challenge'] if r['p']==p]
        d=np.array([r['D'] for r in rr]); y=np.array([r['observed_slope'] for r in rr])
        c=np.array([r['corrected_slope'] for r in rr])
        true=float(np.mean(abs(y-(2*p-d)))); wrong=float(np.mean(abs(y-(2*(p+1)-d))))
        corrected=float(np.mean(abs(c-(2*p-d))))
        gates['G4'] &= bool(true-wrong>=.5 and corrected<=.25)
        ch[str(p)]={'observed_true_R_mae':true,'observed_wrong_R_mae':wrong,'corrected_true_R_mae':corrected}
    mix={}
    for p in P['crossover']['orders']:
        rr=[r for r in data['crossover'] if r['p']==p]
        d=np.array([r['D'] for r in rr]); y=np.array([r['slope'] for r in rr])
        e=float(np.mean(abs(y-(2*p-d))))
        gates['G5'] &= bool(e>.25)
        mix[str(p)]={'declared_high_order_mae':e,'lower_order_R2_mae':float(np.mean(abs(y-(2-d))))}
    cum={}
    for p in P['train']['orders']:
        tr=[r for r in data['cumulative'] if r['split']=='train' and r['p']==p]
        he=[r for r in data['cumulative'] if r['split']=='held' and r['p']==p]
        b=np.array(tr[0]['b']); q=np.mean([r['q'] for r in tr],axis=0)
        b2=np.array(he[0]['b']); q2=np.array([r['q'] for r in he])
        preds={'log':np.polyval(np.polyfit(np.log(b),q,1),np.log(b2)),
               'power':np.exp(np.polyval(np.polyfit(np.log(b),np.log(q),1),np.log(b2))),
               'linear':np.polyval(np.polyfit(b,q,1),b2)}
        errors={m:float(np.mean(abs(np.log(pred)-np.log(q2)))) if np.all(pred>0) else None for m,pred in preds.items()}
        gates['G6'] &= bool(all(errors[k] is not None and errors[k]-errors['log']>=.005 for k in ['power','linear']))
        cum[str(p)]={'mae_log_Q':errors,'held_predictions':{m:v.tolist() for m,v in preds.items()}}
    return {'held':res,'challenge':ch,'crossover':mix,'cumulative':cum,'gates':gates}
def main():
    a=argparse.ArgumentParser(); a.add_argument('--phase',choices=['train','held'],required=True); a.add_argument('--train',default='train.json'); a.add_argument('--output',required=True); args=a.parse_args()
    if args.phase=='train':
        tr=generate('train')
        data={'train':tr,'fit':trainfit(tr)}
    else:
        t=pathlib.Path(args.train).read_bytes()
        data=json.loads(t)
        data['train_sha256']=hashlib.sha256(t).hexdigest()
        for name in ['held','challenge','crossover']:
            data[name]=generate(name)
        data['cumulative']=cumulative()
        data['assessment']=assess(data)
    pathlib.Path(args.output).write_text(canon(data))
if __name__=='__main__': main()
