"""Fixed new Ising chains, pilots and independently seeded match confirmations."""
import argparse,csv,json,hashlib,math,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
BETA={2:math.log(1+math.sqrt(2))/2,3:.221654626,4:.149693785,5:.11391498}
SIZES={2:[12,16,20,28,36],3:[6,8,10,12,14],4:[4,6,8,10,12,14,16],5:[4,5,6,7,8]}
MATCH={2:[16,36],3:[8,14],4:[8,14],5:[5,8]}
OFF=[.97,.985,1.,1.005]
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def plan(mode,D,L,rel,chain,split):
    identity=f'S129-A|{mode}|D{D}|L{L}|b{rel:.6f}|C{chain}'
    seed=int(hashlib.sha256(identity.encode()).hexdigest()[:16],16)
    f=f'{mode}/D{D}_L{L}_b{rel:.6f}_C{chain}.csv'
    return dict(mode=mode,D=D,L=L,relative_beta=rel,beta=BETA[D]*rel,chain=chain,split=split,seed=seed,init=[0,1,0,-1][chain],burn=1000 if mode=='PILOT' else 1800,stride=4,obs=512 if mode=='PILOT' else 2048,file=f)
def create_plan():
    p=[]
    for D,ls in SIZES.items():
      dev=4 if D==4 else 3
      for i,L in enumerate(ls):
       split='DEV' if i<dev else 'CAL' if i==dev else 'HELD'
       for c in range(4):p.append(plan('PRIMARY',D,L,1.,c,split))
    for D,ls in MATCH.items():
      for L in ls:
       for rel in OFF:
        for c in range(2):p.append(plan('PILOT',D,L,rel,c,'PILOT'))
    assert len(p)==152 and len(set(r['seed'] for r in p))==len(p)
    return p
def run_one(bin,root,r):
    p=root/'raw'/r['file'];p.parent.mkdir(parents=True,exist_ok=True)
    if p.exists():raise RuntimeError('refuse overwrite '+str(p))
    temp=p.with_suffix('.tmp')
    cmd=[str(bin.resolve()),str(r['D']),str(r['L']),format(r['beta'],'.17g'),str(r['seed']),str(r['init']),str(r['burn']),str(r['stride']),str(r['obs']),str(temp)]
    subprocess.run(cmd,check=True,capture_output=True);temp.replace(p)
    return r['file']
def get(p):
    x=np.loadtxt(p,delimiter=',',skiprows=1)
    assert x.shape[1]==5
    return x
def pilot_ratio(root,rs):
    allx=np.concatenate([get(root/'raw'/r['file']) for r in rs]);D,L=rs[0]['D'],rs[0]['L']
    chi=L**D*float(np.mean(allx[:,2]**2));sk=float(np.mean(allx[:,3]))
    return math.sqrt(chi/sk-1)/(2*L*math.sin(math.pi/L)) if sk>0 and chi>sk else None
def run(bin,root,p):
    root.mkdir(parents=True,exist_ok=True)
    dump(root/'pre_execution_plan.json',p)
    with ThreadPoolExecutor(max_workers=2) as ex:
      for i,name in enumerate(ex.map(lambda r:run_one(bin,root,r),p),1):
       if i%16==0:print('completed',i,'/',len(p),flush=True)
    choice=[];mp=[]
    for D,ls in MATCH.items():
      for L in ls:
       v=[]
       for rel in OFF:
          rs=[r for r in p if r['mode']=='PILOT' and r['D']==D and r['L']==L and r['relative_beta']==rel]
          ratio=pilot_ratio(root,rs);v.append(dict(relative_beta=rel,xi_over_L=ratio))
       ok=[(abs(r['xi_over_L']-.65),r['relative_beta']) for r in v if r['xi_over_L'] is not None]
       best=min(ok) if ok else None;sel=best[1] if best and best[0]<=.12 else None
       choice.append(dict(D=D,L=L,pilots=v,selected=sel,status='MATCH_PREQUALIFIED' if sel is not None else 'NO_GO_MATCH'))
       if sel is not None:
        for c in range(4):mp.append(plan('MATCH',D,L,sel,c,'MATCH'))
    dump(root/'pilot_choices.json',choice);dump(root/'match_plan.json',mp)
    assert len(set(r['seed'] for r in p+mp))==len(p+mp)
    with ThreadPoolExecutor(max_workers=2) as ex:
      for i,name in enumerate(ex.map(lambda r:run_one(bin,root,r),mp),1):
       if i%4==0:print('match',i,'/',len(mp),flush=True)
    dump(root/'complete_plan.json',p+mp)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--bin',type=Path);a.add_argument('--out',type=Path,required=True);a.add_argument('--plan-only',action='store_true');p=a.parse_args()
 if p.plan_only:dump(p.out,create_plan())
 else:run(p.bin,p.out,create_plan())
