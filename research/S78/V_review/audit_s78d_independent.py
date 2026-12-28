#!/usr/bin/env python3
"""S78-D independent checks. No import of runner, no fitted HELD transforms."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
from pathlib import Path
import argparse,json,hashlib,math
from collections import Counter
import numpy as np
from scipy.spatial import cKDTree

FIELDS=["Higuchi","Katz","Petrosian","Sevcik","BoxCounting","DFA_Dim","PermutationEntropy","CorrelationD2","InformationD1","TwoNN","VisibilityGraph","FisherInfo","LevinaBickel","PCAIntrinsic95","LocalPCA","GraphDimension","MFA_Dim","LZ76_Witness","SpectralBeta","SpectralR2","SpectralDimension","SpectralDimensionBruteInfo","SpectralRegime","Hurst","HurstRS_Raw","SampleEn","MaxLyapunov","MultifractalDeltaAlpha","SingularityFmax"]
class Audit:
    def __init__(self):self.n=0
    def check(self,ok,msg):
        self.n+=1
        if not ok:raise AssertionError(msg)
    def close(self,x,y,msg,tol=1e-10):
        self.check(np.shape(x)==np.shape(y) and np.allclose(x,y,rtol=tol,atol=tol,equal_nan=True),msg)

def two_estimators(X):
    # Re-derive slope and reciprocal local-log median from nearest-neighbor radii.
    # Neighbor query same documented Euclidean primitive, no original code imported.
    P=np.asarray(X,float);n,m=P.shape;scale=np.ptp(P,axis=0).max()
    if n<20 or scale<=0:return {'TwoNN':None,'LevinaBickel':None}
    eps=np.finfo(float).eps;floor=64*eps*scale
    dist=cKDTree(P).query(P,k=11)[0][:,1:]
    good=dist[:,0]>floor
    q=good & (dist[:,1]>dist[:,0])
    d_two=None
    if np.count_nonzero(q)>=15:
        log=np.sort(np.log(dist[q,1]/dist[q,0]));k=max(10,round(.9*len(log)))
        xx=log[:k];yy=-np.log1p(-np.arange(1,k+1)/(1+len(log)));den=xx@xx
        if den>1e-12:
            v=float(xx@yy/den)
            if v>0 and not (v>4*m and np.median(log)<math.log(2)/(4*m)):d_two=v
    a=np.log(dist[good,-1:]/dist[good,:-1])
    d_lb=None
    if len(a)>=10:
        u=a.mean(axis=1);mask=u>64*eps*np.maximum(1,np.max(abs(a),axis=1))
        if np.sum(mask)>=5 and 2*np.sum(mask)>len(u):
            v=float(np.median(1/u[mask]))
            if not (v>4*m and np.median(u[mask])<1/(4*m)):d_lb=v
    return {'TwoNN':d_two,'LevinaBickel':d_lb}

def audit(bank):
    c=Audit();read=lambda f:json.loads((bank/f).read_text());sha=lambda f:hashlib.sha256((bank/f).read_bytes()).hexdigest()
    p=read('protocol.json');f=read('dev/fit.json');dev=read('dev/dev.json');refs=read('dev/ref.json')
    groups=read('held/groups.json');nt=read('held/null_test.json');pred=read('held/predictions.json');loss=read('held/losses.json');s=read('held/summary.json')
    H=p['horizons'];W=p['windows']
    for line in (bank/'FROZEN.sha256').read_text().splitlines():
        h,n=line.split(maxsplit=1);c.check(sha(n)==h,'frozen '+n)
    c.check(len(groups)==p['held']['groups'] and len(dev)==p['dev']['groups'],'group count')
    classes=dev[0]['rows'][0]['views'][str(W[0])]['battery']['fields']
    fam={f'H8_C{i}':[k for k in FIELDS if classes[k]['class']==f'C{j}'] for i,j in ((2,1),(3,2),(5,3),(6,4))}
    fam['LOCAL_RADIUS']=['TwoNN','LevinaBickel']
    schema=f['schema'];refstat=np.array(schema['ref_stats'])
    pn=lambda v:(1+int(np.sum(refstat>=v)))/(len(refstat)+1)
    c.close(refstat,[g['null_stat'] for g in refs],'calibrated ref')
    def verify_d(expected,got,where):
        for k in ('TwoNN','LevinaBickel'):
            if expected[k] is None:c.check(got[k] is None,where+k)
            else:c.close(expected[k],got[k],where+k,tol=5e-10)
    def simple_features(v,K):
        x=np.array(v);seg=np.array_split(x,3);corrden=np.std(x[:-1])*np.std(x[1:])
        lag=np.corrcoef(x[:-1],x[1:])[0,1] if corrden>1e-14 else 0.
        return [np.mean(x),np.std(x),np.min(x),np.max(x),np.mean(abs(x)),np.sqrt(np.mean(x**2)),
            *[np.mean(z) for z in seg],lag,np.mean(x[:len(x)//2]),np.mean(x[len(x)//2:]),math.log(len(x)),K]
    status=Counter();physicals=Counter()
    for g in groups:
        K=g['K'];ratio=g['ratio'];D=g['D'];wt=np.array(g['digit_weights'])
        truthD=K*math.log(2)/-math.log(ratio)
        c.close(truthD,D,'ideal geometric dimension');c.close(truthD,g['ideal_D'],'stored dimension')
        c.check(ratio<.5,'nonoverlapping contraction')
        weight=ratio**np.arange(p['digits']);weight/=weight.sum()
        c.close(wt,weight,'truncated digit weights')
        X=np.array(g['direct_cloud']);c.check(X.shape==(256,K),'direct cloud shape')
        hh=hashlib.sha256(X.astype('<f8').tobytes()).hexdigest()
        c.check(g['direct_pair_sha']==[hh,hh],'shared cloud hash')
        for w in W:verify_d(two_estimators(X[:w]),g['direct_estimates'][str(w)],f'{g["gid"]}: direct{w}')
        c.check([r['mode'] for r in g['rows']]==[0,1],'paired rates')
        for r in g['rows']:
            ret=np.array(r['retention']);c.check(ret.shape==(K,p['digits']) and np.all((ret>0)&(ret<1)),'retention support')
            if g['family']=='COORDINATE_REFRESH':
                target=np.repeat(np.clip(r['base_a']+.014*np.where(np.arange(K)%2==0,1,-1),.75,.999)[:,None],p['digits'],axis=1)
            else:
                target=np.repeat(np.clip(r['base_a']+.014*np.where(np.arange(p['digits'])%2==0,1,-1),.75,.999)[None,:],K,axis=0)
            c.close(ret,target,'retention heterogeneity')
            for h in H:c.close(np.sum(ret**h*wt[None,:])/K,r['truth'][str(h)],'ensemble response target')
            y=np.array(r['plus'])-np.array(r['minus']);c.check(y.shape==(256,),'two trace support')
            c.close(abs(np.mean(y[:8])),r['null_stat'],'intervention statistic')
            for w in W:
                v=y[:w];cell=r['views'][str(w)];c.close(simple_features(v,K),cell['simple'],'simple response features')
                P=np.array([v[j*2:len(v)-(5-j)*2] for j in range(6)]).T
                verify_d(two_estimators(P),cell['native_m6'],'native m6')
                b=cell['battery'];fields=b['fields'];c.check(len(fields)==29 and set(fields)==set(FIELDS),'29 field inventory')
                c.check(b['n_raw']==w,'raw length')
                for k,ob in fields.items():
                    status[(k,str(w),ob['status'])]+=1
                    c.check((ob['value'] is None)==(ob['status']=='NON_ESTIMABLE'),f'{k} availability')
                    if k=='SpectralRegime':c.check(ob['kind']=='categorical','category distinct')
                    else:c.check(ob['kind']=='numeric','numeric kind')
                physicals[str(b['physical_qualification'])]+=1
            for key,ctl in r['cadence_controls'].items():
                n=ctl['n'];stride=ctl['stride'];m=ctl['m'];v=y[::stride][:n]
                P=np.array([v[j*2:len(v)-(m-1-j)*2] for j in range(m)]).T
                verify_d(two_estimators(P),ctl['d'],'cadence '+key)
    # Check calibration category schema was learned from development only.
    for k in FIELDS:
        vals={r['views'][str(w)]['battery']['fields'][k]['value'] for g in dev for r in g['rows'] for w in W}
        c.check(schema['categories'][k]==sorted(v for v in vals if isinstance(v,str)),'DEV category schema '+k)
    for g in refs+nt:
        y=np.array(g['plus'])-np.array(g['minus']);c.close(abs(np.mean(y[:8])),g['null_stat'],'recorded null stat')
    c.check(len(refs)==p['ref']['groups'] and len(nt)==p['null_test']['groups'],'independent null group counts')
    def flat(cell,names):
        out=[]
        for k in names:
            ob=cell['battery']['fields'][k];v=ob['value']
            if ob['kind']=='categorical':
                cats=schema['categories'][k]
                out.extend([int(v==cat) for cat in cats]+[int(v is None),int(v is not None and v not in cats)])
            else:out.extend([v,int(v is None)])
        return out
    def inputs(g,r,w,m):
        cell=r['views'][str(w)];base=list(cell['simple'])
        if m=='SIMPLE':return base
        if m=='C7':return base+[pn(r['null_stat'])]
        if m=='RAW29':return base+flat(cell,FIELDS)
        if m.startswith('ONE_'):return base+flat(cell,[m[4:]])
        if m.startswith('DROP_'):return base+flat(cell,[k for k in FIELDS if k!=m[5:]])
        if m.startswith('FAM:'):
            families=m.split(':',1)[1].split('+')
            return base+flat(cell,[k for k in FIELDS if any(k in fam[q] for q in families)])
        if m.startswith('NOFAM:'):return base+flat(cell,[k for k in FIELDS if k not in fam[m[6:]]])
        ds=[cell['battery']['fields'][k]['value'] for k in ('TwoNN','LevinaBickel')]
        base+=ds+[int(x is None) for x in ds]
        if m=='D_BASE':return base
        _,ref,mult=m.split(':');ref=float(ref);scale={'log':math.log(w),'linear':float(w),'sqrt':math.sqrt(w),'logK':math.log(g['K'])}[mult]
        return base+[(v-ref)*scale if v is not None else None for v in ds]
    predicted=0;cell_loss={}
    for key,ff in f['models'].items():
        ws,hs,m=key.split('/',2);windows=W if ws=='pool' else [int(ws)]
        X=[];truth=[]
        for g in groups:
            for r in g['rows']:
                for w in windows:
                    X.append(inputs(g,r,w,m));truth.append(r['truth'][hs])
        X=np.array(X,dtype=float);truth=np.array(truth)
        z=np.clip((X-np.array(ff['med']))/np.array(ff['scale']),-8,8)
        z=np.where(np.isfinite(z)&np.array(ff['active']),z,0.)
        q=np.clip((z-np.array(ff['x0']))@np.array(ff['coef'])+ff['y0'],0,1)
        c.close(q,pred[key],'frozen prediction '+key)
        l=np.mean(((q-truth)**2).reshape(len(groups),-1),axis=1);cell_loss[key]=l
        c.close(l,loss[key],'independent group losses '+key)
        c.close(np.mean(l),s['cell_mse'][key],'average loss '+key)
        predicted+=len(q)
    comp=[('SIMPLE','RAW29',False),('SIMPLE','C7',False),('D_BASE','T:4:log',True),
          ('T:2:log','T:4:log',True),('T:8:log','T:4:log',True),('T:4:linear','T:4:log',True)]
    stats=[]
    for i,(a,b,pooled) in enumerate(comp,1):
        d=np.mean([cell_loss[f'{w}/{h}/{a}']-cell_loss[f'{w}/{h}/{b}'] for w in (['pool'] if pooled else W) for h in H],axis=0)
        g=np.mean(d);rng=np.random.default_rng(781457);boot=d[rng.integers(0,len(d),size=(4096,len(d)))].mean(axis=1)
        ci=np.quantile(boot,[.025,.975]);rng=np.random.default_rng(781458);perm=(rng.choice([-1,1],size=(16384,len(d)))*d).mean(axis=1);pv=(1+np.sum(perm>=g))/16385
        o=s['primary']['G'+str(i)];c.close(g,o['gain'],'primary gain');c.close(ci,o['ci'],'primary CI');c.close(pv,o['p'],'primary p');stats.append((pv,g,ci))
    prev=0
    for rank,i in enumerate(sorted(range(len(stats)),key=lambda i:stats[i][0])):
        pv,g,ci=stats[i];prev=max(prev,min(1,pv*(len(stats)-rank)));key='G'+str(i+1)
        c.close(prev,s['primary'][key]['holm'],'Holm '+key);c.check(bool(g>=.01 and ci[0]>0 and prev<=.05)==s['gates'][key],'gate '+key)
    geom=[]
    for k in ('TwoNN','LevinaBickel'):
        dif=[abs(g['direct_estimates']['256'][k]-g['D']) if g['direct_estimates']['256'][k] is not None else math.inf for g in groups]
        near=[g for g in groups if g['D']==4];recall=np.mean([g['direct_estimates']['256'][k] is not None and abs(g['direct_estimates']['256'][k]-4)<=.25 for g in near])
        o=s['geometry'][k];c.close(np.median(dif),o['median_abs_error'],'geometry MAE');c.close(recall,o['near4_recall'],'exact4 recall');c.check(np.sum(np.isfinite(dif))==o['available'],'available geometry')
        geom.append(np.median(dif)<=.5 and recall>=.8)
        for ctl in groups[0]['rows'][0]['cadence_controls']:
            pairs=[(r['views']['256']['native_m6'][k],r['cadence_controls'][ctl]['d'][k]) for g in groups for r in g['rows']]
            both=[(x,y) for x,y in pairs if x is not None and y is not None]
            a=s['sign4_stability'][k][ctl];c.check(a['available']==len(both) and a['flips']==sum(np.sign(x-4)!=np.sign(y-4) for x,y in both),'sign change')
    c.check(bool(all(geom))==s['gates']['G7'] and s['gates']['G8'],'geometric structural gates')
    nullfalse=sum(pn(g['null_stat'])<=.05 for g in nt);n=len(nt);r=nullfalse/n;z=1.95996398454
    up=(r+z*z/(2*n)+z*math.sqrt(r*(1-r)/n+z*z/(4*n*n)))/(1+z*z/n)
    c.check(nullfalse==s['c7_false'] and n==s['c7_test_n'],'C7 null count')
    c.close(up,s['c7_wilson_upper'],'C7 Wilson upper')
    c.check(bool(r<=.05 and up<=.15)==s['gates']['G9'],'C7 gate')
    c.check(sum(pn(r['null_stat'])<=.05 for g in groups for r in g['rows'])==s['c7_controlled_reject'],'controlled reject')
    for k in FIELDS:
        for w in W:
            v={ss:n for (kk,ww,ss),n in status.items() if kk==k and ww==str(w)}
            c.check(v==s['available'][k][str(w)],'availability '+k)
    return {'checks':c.n,'predictions_verified':predicted,'independent_held_groups':len(groups),
            'gates':s['gates'],'physical_qualification':dict(physicals),
            'qualification':'G8 exact paired cloud identity by design, not gain; G7 recall exact D=4 only. Response targets are analytic ensemble expectations; no deterministic chaos truth. No held refitting.'}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--bank',type=Path,required=True)
    args=p.parse_args();print(json.dumps(audit(args.bank),indent=2,sort_keys=True))
