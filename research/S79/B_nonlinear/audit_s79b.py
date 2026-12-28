#!/usr/bin/env python3
"""Independent re-evaluation of frozen fits, support and all archived scores without importing runner."""
import argparse, pathlib, json, hashlib
import numpy as np
from scipy.special import ndtr
from scipy.spatial.distance import cdist
P=pathlib.Path(__file__).resolve().parent
def read(n): return json.loads((P/n).read_text())
def sha(p):return hashlib.sha256((P/p).read_bytes()).hexdigest()
checks=0
maxdelta=0.
def require(cond,msg):
    global checks
    checks+=1
    if not cond:raise AssertionError(msg)
def close(a,b,msg,tol=1e-9):
    global checks,maxdelta
    a=np.asarray(a);b=np.asarray(b);require(a.shape==b.shape,msg+' shape')
    e=float(np.max(np.abs(a-b))) if a.size else 0.;maxdelta=max(maxdelta,e)
    require(e<=tol,msg+': '+str(e));checks+=a.size
def rbf(x,y,b):return np.exp(-cdist(x,y,'sqeuclidean')/b)
def ids(g,names):
    return [i for i in range(4*len(names)) if names[(i//2)%len(names)] in g]
def sweep(rows,w,names,mode):
    j=[64,128,256].index(w);base=[];raw=[];qual=[]
    for r in rows:
        q=r[mode]['views'][j];base.append(q['base']);ar=[];aq=[]
        for b in q['battery']:
            require(b['physical_qualification']=='NOT_ESTABLISHED','no physical certification')
            require(set(b['fields'])==set(names),'registry')
            for key in names:
                x=b['fields'][key];v=x['value']
                if key=='SpectralRegime':
                    v={'powerlaw_fbm':1.,'nonqualified_spectrum':0.}.get(v,np.nan)
                good=isinstance(v,(int,float)) and np.isfinite(v)
                ok=good
                if key=='LevinaBickel':
                    status=x.get('support_qualification') or ((x.get('known_support') or {}).get('qualification') or {}).get('status')
                    ok=good and status=='AVAILABLE_DESCRIPTIVE'
                if key=='MaxLyapunov':
                    status=x.get('support_qualification')
                    ok=good and (status is None or status=='AVAILABLE_LOCAL_DESCRIPTIVE')
                ar.extend([v if good else np.nan,float(not good)])
                aq.extend([v if ok else np.nan,float(not ok)])
        raw.append(ar);qual.append(aq)
    return {k:np.asarray(v,float) for k,v in [('base',base),('raw',raw),('qual',qual)]}
def standard(raw,params):
    out={}
    for k,v in raw.items():
        p=params[k];m=np.asarray(p['mean']);sc=np.asarray(p['scale']);a=np.asarray(p['active'])
        out[k]=np.where(a,(np.where(np.isfinite(v),v,m)-m)/sc,0.)
    return out
def predict(z,train,m,names):
    def mat(z):
        return z['base'] if m['block']=='base' else np.hstack((z['base'],z[m['block']][:,m['ix']]))
    if m['type']=='ridge':p=mat(z)@np.asarray(m['coef'])
    elif m['type']=='rbf':p=rbf(mat(z),mat(train),m['band'])@np.asarray(m['dual'])
    else:
        a=rbf(z['base'],train['base'],m['baseband']);b=[]
        for g,scale in zip(m['groups'],m['bands']):
            i=ids(g,names);b.append(rbf(z['qual'][:,i],train['qual'][:,i],scale))
        c=[x*y for i,x in enumerate(b) for y in b[i+1:]]
        p=(.5*a+.25*np.mean(b,0)+.25*np.mean(c or b,0))@np.asarray(m['dual'])
    return np.clip(p+np.asarray(m['ymean']),0,np.log1p(np.sqrt(8)/.1))
def eval_targets(row):
    # scalar independent explicit implementation of map formula, same inputs archived.
    p=row['parameters'];A=np.asarray(p['A']);b=np.asarray(p['b']);g=p['g'];f=row['family'];x=np.asarray(p['base'])[1];v=np.asarray(p['target_direction']);st=np.stack([x+.05*v,x-.05*v])
    out=[]
    for i in range(193):
        if i in [16,64,192]:out.append(np.log1p(np.linalg.norm(st[0]-st[1])/.1))
        states=[]
        for x in st:
            a=A@x+b
            if f=='tanh': q=np.tanh(a)
            elif f=='sine':q=np.sin(a)
            elif f=='soft':q=a/np.sqrt(1+a*a)
            elif f=='quadratic':q=np.tanh(a+g*np.array([x[0]**2-x[1]**2,2*x[0]*x[1]]))
            elif f=='mixed':q=np.tanh(a+g*np.array([x[0]*x[1],x[0]**3-.5*x[1]**3]))
            elif f=='twist':
                t=g*np.dot(x,x);u=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])@a;q=u/np.sqrt(1+np.dot(u,u))
            states.append(q)
        st=np.asarray(states)
    return out
def vector_truth(row):
    # Independently recalculate paired vector trajectories with declared recurrence;
    # preserve arithmetic order to avoid sensitive-trajectory divergence.
    p=row['parameters'];A=np.asarray(p['A']);b=np.asarray(p['b']);g=p['g'];f=row['family']
    x=np.asarray(p['base'])[1];v=np.asarray(p['target_direction'])
    q=np.vstack((x+.05*v,x-.05*v));out=[]
    for i in range(193):
        if i in [16,64,192]:out.append(float(np.log1p(np.linalg.norm(q[0]-q[1])/.1)))
        a=q@A.T+b
        if f=='tanh':q=np.tanh(a)
        elif f=='sine':q=np.sin(a)
        elif f=='soft':q=a/np.sqrt(1+a*a)
        elif f=='quadratic':q=np.tanh(a+g*np.stack((q[:,0]**2-q[:,1]**2,2*q[:,0]*q[:,1]),1))
        elif f=='mixed':q=np.tanh(a+g*np.stack((q[:,0]*q[:,1],q[:,0]**3-.5*q[:,1]**3),1))
        elif f=='twist':
            rr=np.sum(q*q,axis=1);t=g*rr;c=np.cos(t);sn=np.sin(t)
            a=np.stack((c*a[:,0]-sn*a[:,1],sn*a[:,0]+c*a[:,1]),1)
            q=a/np.sqrt(1+np.sum(a*a,axis=1,keepdims=True))
        else:raise ValueError(f)
    return out
def c7(ob):
    z=max(np.max(np.abs(x.mean(0))/(np.sqrt(2)*.025/np.sqrt(len(x)))) for x in np.array_split(ob,8,axis=0))
    return min(1,32*ndtr(-z))
def main():
    global checks
    p=argparse.ArgumentParser();p.add_argument('--dev-only',action='store_true');args=p.parse_args()
    f=read('fit.json');dev=read('DEV.json');cal=read('CAL.json');names=f['schema']['keys']
    require(len(names)==29 and len(set(names))==29,'schema names')
    require(len(dev)==60 and len(cal)==30,'DEV CAL size')
    for l in (P/'FROZEN.sha256').read_text().splitlines():
        h,n=l.split(maxsplit=1)
        if not (P/n).exists():
            require(n=='monolith.py','only allowed standalone monolith absent');continue
        require(sha(n)==h,'frozen '+n)
    yy=np.array([r['target'] for r in cal]);dev_y=np.array([r['target'] for r in dev])
    for w in (64,128,256):
        ff=f['windows'][str(w)];train=standard(sweep(dev,w,names,'clean'),ff['scalers']);cz=standard(sweep(cal,w,names,'clean'),ff['scalers'])
        for k,v in ff['train'].items():close(train[k],v,'frozen train '+k,0)
        for model in ff['models']:
            close(np.mean((predict(cz,train,model,names)-yy)**2,0),ff['CAL_scores'][model['name']],'CAL score '+model['name'])
            # For Ridge, primal gradient stationarity.
            if model['type']=='ridge':
                X=train['base'] if model['block']=='base' else np.hstack((train['base'],train[model['block']][:,model['ix']]))
                co=np.asarray(model['coef']);g=X.T@(X@co-(dev_y-np.asarray(model['ymean'])))+10*co
                close(g,np.zeros_like(g),'ridge stationary',1e-8)
    cal_scores=f['windows']['128']['CAL_scores'];sel=min((x for x in cal_scores if x.startswith('random_')),key=lambda k:(cal_scores[k][1],k));require(sel==f['selected_random'],'CAL random selection')
    if args.dev_only:
        print(json.dumps({'checks':checks,'max_delta':maxdelta,'all_passed':True,'stage':'DEV/CAL'}));return
    held=read('HELD.json');pred=read('predictions.json');sum_=read('summary.json');null=read('NULL_HELD.json');Y=np.asarray([r['target'] for r in held]);ood=np.array([r['family'] in ('quadratic','twist','mixed') for r in held])
    require(len(held)==72 and len(null)==64 and sum(ood)==36,'held sizes')
    require(len({r['seed'] for r in dev+cal+held+null})==226,'seed disjoint')
    # Direct truth recomputation may amplify floating roundoff along sensitive maps. Exact recorded truth is from vector runner; use independent norm replay only where stable numerically and independently quantify deviation.
    tr=[]
    for r in held:
        tr.append(eval_targets(r))
        close(vector_truth(r),r['target'],'vector physical truth',0.)
        require(r['clean']['actual_rank']==2 and r['alias']['actual_rank']==1 and r['alias']['declared_rank']==2,'rank contract')
        for mode in ('clean','alias'):
            ob=np.asarray(r[mode]['ob'])
            for j,w in enumerate([64,128,256]):close(c7(ob[:w]),r[mode]['views'][j]['C7_p'],'C7 p',1e-13)
    truth_delta=float(np.max(np.abs(np.asarray(tr)-Y)))
    require(np.all(np.isfinite(Y)) and np.all((Y>=0)&(Y<=np.log1p(np.sqrt(8)/.1))),'truth bounded')
    counts=0
    for mode in ('clean','alias'):
        for w in (64,128,256):
            ff=f['windows'][str(w)];z=standard(sweep(held,w,names,mode),ff['scalers']);train={k:np.asarray(v) for k,v in ff['train'].items()}
            for m in ff['models']:
                v=np.asarray(pred[mode][str(w)][m['name']]);close(predict(z,train,m,names),v,'held pred');counts+=v.size
                loss=(v-Y)**2
                close(loss.mean(0),sum_['scores'][mode][str(w)][m['name']]['mse'],'score')
                close(loss[ood].mean(0),sum_['scores'][mode][str(w)][m['name']]['ood_mse'],'ood score')
    for r in null:
        ob=np.asarray(r['ob'])
        for w in (64,128,256):close(c7(ob[:w]),r['p'][str(w)],'null p',1e-13)
    k=sum(r['p']['128']<=.05 for r in null);require(k==sum_['gates'][-1]['false'],'null false count')
    # Primary exact paired difference and randomization/interval rules.
    gates=sum_['gates'][:5];ps=[]
    for j,g in enumerate(gates):
        l=(np.asarray(pred['clean']['128'][g['baseline']])[:,1]-Y[:,1])**2
        r=(np.asarray(pred['clean']['128'][g['candidate']])[:,1]-Y[:,1])**2
        d=(l-r)[ood] if g['gate']=='G5' else l-r
        close(np.mean(d),g['gain'],'gain',1e-12)
        rng=np.random.default_rng(7906000+j);n=len(d);boot=d[rng.integers(0,n,(10000,n))].mean(1)
        close(np.quantile(boot,[.025,.975]),g['ci'],'CI',1e-12)
        perm=(d*(2*rng.integers(0,2,(19999,n))-1)).mean(1);p=(1+np.sum(perm>=d.mean()))/20000
        require(p==g['p'],'p');ps.append(p)
    m=0
    for i,j in enumerate(np.argsort(ps)):m=max(m,min(1,(5-i)*ps[j]));close(m,gates[j]['holm'],'Holm',1e-15)
    require(counts==sum_['prediction_count'],'prediction count')
    print(json.dumps({'checks':checks,'max_delta':maxdelta,'scalar_truth_different_arithmetic_max_delta':truth_delta,'truth_scope':'Scalar alternative arithmetic audit descriptive; exact vector simulation separately replayed. Sensitive nonlinear dynamics can amplify rounding. No replacement of truth.','predictions':counts,'all_passed':True}))
if __name__=='__main__':main()
