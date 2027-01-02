"""S125-B synthetic acquisition qualification. Python 3 + numpy."""
from pathlib import Path
import argparse, json, hashlib, math
import numpy as np
NAMES=['T','A','B','L']
POL=['T','A','B','L','fixed','local','gate','mc','oracle']
QUEST=['P','S']
SCALES=[1,4,16]
STRESS=['nominal','transfer','common','hidden','attrition']
def params(h,c,stress):
    vi=[.15,.7,1.5][c]*h/2
    vc=[.25,1,.7][c]*h/3
    vx=[.8,.6,1.1][c]
    va=.45; vb=.4; vl=.25
    r=[.95,.8,.55][c]**(h**.25)
    bias=0.; orient=1.; miss=0.
    if stress=='transfer': va*=4; vb*=2; r*=.3; vx*=1.5
    if stress=='common': vc*=7
    if stress=='hidden': bias=2.; orient=-1.
    if stress=='attrition': miss=.35
    return vi,vc,vx,va,vb,vl,r,bias,orient,miss
def draw(rng,h,c,stress,n):
    vi,vc,vx,va,vb,vl,r,bias,o,miss=params(h,c,stress)
    S,C,I,il,e1,e2,ea,eb,el,ep,es=rng.normal(size=(11,n))
    C*=np.sqrt(vc); I*=np.sqrt(vi); S*=1.5
    il=r*I+np.sqrt(vi*(1-r*r))*il
    P=S+C; X=P+np.sqrt(vx)*e1
    X+=I
    T=P+I+np.sqrt(vx)*e2
    A=o*I+np.sqrt(va)*ea+bias
    B=C+o*I+np.sqrt(vb)*eb+bias
    L=o*il+np.sqrt(vl)*el+bias
    z=np.array([(X+T)/2,X-A,X-B,X-L]).T
    truth=np.array([P,S]).T
    standard=truth+np.array([ep,es]).T*.15
    lost=rng.random((n,4))<miss
    lost[:,0]=False  # target repeat uses same instrument and remains available
    return X,z,truth,standard,lost
def risks(h,c,stress,qi):
    vi,vc,vx,va,vb,vl,r,b,o,miss=params(h,c,stress)
    v=np.array([vi+vx/2,vx+va+(1-o)**2*vi+b*b,vx+vb+(1-o)**2*vi+b*b,vx+vl+2*vi*(1-o*r)+b*b])
    if qi==0:v[2]+=vc
    else:v[[0,1,3]]+=vc
    fallback=vi+vx+(vc if qi else 0)
    v[1:]=(1-miss)*v[1:]+miss*fallback
    return v
def group(rng,gid,stress):
    c=int(rng.integers(3))
    for h in SCALES:
        _,z,_,std,_=draw(rng,h,c,'nominal',36)
        X,zh,y,_,lost=draw(rng,h,c,stress,1)
        # Common bootstrap indices for paired risks; never held truth.
        ids=rng.integers(0,36,size=(64,36))
        for qi,Q in enumerate(QUEST):
            e=(z-std[:,qi,None])**2
            yield {'g':gid,'stress':stress,'h':h,'q':Q,'c':c,'cal':e.tolist(),
                   'boot':ids.tolist(),'X':float(X[0]),'estimate':zh[0].tolist(),'truth':float(y[0,qi]),'lost':lost[0].tolist()}
def choose(row,fixed):
    e=np.asarray(row['cal']); means=e.mean(axis=0); d=e[:,[0]]-e[:,1:]
    i=int(np.argmax(d.mean(axis=0)))
    # Normal approximation with conservative Bonferroni factor 2.394 for .025/3 one-sided
    lb=d.mean(axis=0)-2.394*d.std(axis=0,ddof=1)/np.sqrt(len(d))
    gate=i+1 if lb[i]>.01 else 0
    boot=d[np.asarray(row['boot'])].mean(axis=1)
    # Simultaneous superiority of chosen reference to T AND to all alternative references,
    # avoiding selecting a post-hoc high bootstrap frequency winner.
    j=int(np.argmin(means))
    prob=0.
    if j:
        margins=boot[:,j-1,None]-np.column_stack((np.zeros(len(boot)),boot))[:,np.arange(4)!=j]
        prob=float(np.mean(np.all(margins>.01,axis=1)))
    mc=j if prob>.975 else 0
    oracle=int(np.argmin(risks(row['h'],row['c'],row['stress'],QUEST.index(row['q']))))
    return [0,1,2,3,fixed,int(np.argmin(means)),gate,mc,oracle], float(lb[i]),prob
def score(rows,fixed):
    out=[]
    for r in rows:
        actions,lb,prob=choose(r,fixed[str(r['h'])+r['q']])
        for p,a in zip(POL,actions):
            est=r['X'] if r['lost'][a] else r['estimate'][a]
            out.append(dict(g=r['g'],stress=r['stress'],h=r['h'],q=r['q'],c=r['c'],policy=p,a=NAMES[a],lost=r['lost'][a],estimate=est,truth=r['truth'],error=est-r['truth'],gate_lb=lb,mc_prob=prob))
    return out
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def main(out):
    out.mkdir(parents=True,exist_ok=True)
    rng=np.random.default_rng(125022)
    dev=[r for i in range(80) for r in group(rng,i,'nominal')]
    fixed={}
    for h in SCALES:
      for q in QUEST:
        e=np.concatenate([r['cal'] for r in dev if r['h']==h and r['q']==q])
        fixed[str(h)+q]=int(np.argmin(e.mean(axis=0)))
    cal=score([r for i in range(80,160) for r in group(rng,i,'nominal')],fixed)
    quant={}
    for h in SCALES:
      for q in QUEST:
        for p in POL:
          e=sorted(abs(r['error']) for r in cal if (r['h'],r['q'],r['policy'])==(h,q,p))
          quant[f'{h}{q}:{p}']=e[math.ceil((len(e)+1)*.95)-1]
    raw=[r for j,stress in enumerate(STRESS) for i in range(160+j*120,160+(j+1)*120) for r in group(rng,i,stress)]
    held=score(raw,fixed)
    for r in held:
        radius=quant[f"{r['h']}{r['q']}:{r['policy']}"]
        a,b=r['estimate']-radius,r['estimate']+radius
        r['radius']=radius;r['cover']=a<=r['truth']<=b
        r['sign']=1 if a>0 else -1 if b<0 else 0
        r['false_sign']=bool(r['sign'] and r['sign']*r['truth']<=0)
    results={}
    for stress in STRESS:
      for q in QUEST:
        for h in [0,*SCALES]:
          for p in POL:
            rr=[r for r in held if r['stress']==stress and r['q']==q and (not h or h==r['h']) and p==r['policy']]
            results[f'{stress}:{q}:{h}:{p}']={'n':len(rr),'mse':float(np.mean([r['error']**2 for r in rr])),'coverage':float(np.mean([r['cover'] for r in rr])),'false_sign':sum(r['false_sign'] for r in rr),'abstention':sum(not r['sign'] for r in rr),'lost':sum(r['lost'] for r in rr),'actions':{a:sum(r['a']==a for r in rr) for a in NAMES}}
    contrasts={}
    brng=np.random.default_rng(125023)
    for stress in STRESS:
      for q in QUEST:
        for base,p in [('fixed','gate'),('gate','mc'),('fixed','local'),('T','gate')]:
          rr=[r for r in held if r['stress']==stress and r['q']==q]
          losses={(r['g'],r['h'],r['policy']):r['error']**2 for r in rr}
          gs=sorted(set(r['g'] for r in rr))
          diff=np.array([np.mean([losses[g,h,base]-losses[g,h,p] for h in SCALES]) for g in gs])
          bs=diff[brng.integers(0,len(gs),(1000,len(gs)))].mean(axis=1)
          gain=float(diff.mean()); baseline=results[f'{stress}:{q}:0:{base}']['mse']
          contrasts[f'{stress}:{q}:{base}->{p}']={'gain':gain,'relative_gain':gain/baseline,'ci95':np.quantile(bs,[.025,.975]).tolist()}
    def criterion(base,p):
      return all((r:=contrasts[f'nominal:{q}:{base}->{p}'])['relative_gain']>=.05 and r['ci95'][0]>0 for q in QUEST)
    gates={'G1':criterion('fixed','gate'),'G2':criterion('gate','mc'),'G3':all(results[f'nominal:{q}:0:gate']['coverage']>=.93 for q in QUEST)}
    dump(out/'results.json',dict(fixed=fixed,quantiles=quant,results=results,contrasts=contrasts,gates=gates,held_groups=600,held_decisions=len(held)))
    dump(out/'ledger.json',held)
    # inputs required to prove selection independent of held target. calibration metadata + actions are retained.
    for r in raw:r.pop('boot')
    dump(out/'calibration_inputs.json',raw)
if __name__=='__main__':
    pa=argparse.ArgumentParser();pa.add_argument('--out',type=Path,required=True);main(pa.parse_args().out)
