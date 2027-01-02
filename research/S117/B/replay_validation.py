"""S117-B independent validation, frozen S116 subsets and grouped multi-question sets."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import sys,math,json,gzip,hashlib,itertools,argparse,warnings,collections
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.metrics import brier_score_loss
from s116_frozen_harness import desc,transform,dump,FIELDS,REG,CH,ARMS,resolved_delta
H=Path(__file__).resolve().parent
CORE=Path(os.environ.get('TLOG_V351',H/'../../s116/E/public/TLog_V3_5_1_Universel_Candidate.py')).resolve()
assert hashlib.sha256(CORE.read_bytes()).hexdigest()=='d221539f811ad866bb6b75ebd41e17f7b725100894f22bf4ce515369561723f5'
sys.path.insert(0,str(CORE.parent));import TLog_V3_5_1_Universel_Candidate as core
assert set(core.V25_BATTERY_NAMES)==set(FIELDS)
N=(128,256,512)
FROZEN=json.loads((H/'frozen_subsets.json').read_text())
TRAIN=Path(os.environ.get('S116_MEASUREMENTS',H/'../../s116/A/measurements.json.gz'))
assert hashlib.sha256(TRAIN.read_bytes()).hexdigest()==FROZEN['measurements_sha256']
SUBSETS={**FROZEN['sets'],'C6':[f for f in FIELDS if REG[f]['h8_class']=='C6']}
def battery(v):
 with warnings.catch_warnings():
  warnings.simplefilter('ignore');r=core.s57_qualified_battery(v,backend='f3',order='ordered_time',dt=.125,clock_provenance='synthetic declared clock')
 out={}
 for n,f in r['fields'].items():
  out[n]={'v':f['value'],'status':f['status'],'class':REG[n]['h8_class']}
 assert set(out)==set(FIELDS)
 return out
def work(task):
 sp,i=task;rng=np.random.default_rng((1170100,1171100,1172100)[sp]+i)
 D=int(rng.integers(1,11));a=float(rng.choice((.75,1.25,1.75,2.) if sp<2 else (.65,1.1,1.6,2.)))
 l=float(rng.uniform(.015,.055) if sp<2 else rng.uniform(.01,.07));k=float(rng.uniform(.5,2));t=1+np.arange(512)*.125;q=D/a
 err=.04 if sp<2 else .08
 e0=rng.normal(0,err,(4,512));e1=rng.normal(0,err,(4,512));off=rng.normal(0,.2,(4,1))
 biasC=0. if sp<2 else float(rng.uniform(-.4,.4)*l)
 biasW=0. if sp<2 else float(rng.normal(0,.4))
 def obs(apparent,actual,kap,e,post=False):
  z=np.array([-q*np.log(t)-apparent*(t-1),-apparent*(t-1),-actual*(t-1),(math.log(kap)+np.log(t))/a])+e+off
  if post: z[2]+=biasC*(t-1);z[3]+=biasW
  return z
 x0=obs(l,l,k,e0);phys=obs(l/4,l/4,k,e1,True);filt=obs(l/4,l,k,e1,True);tr=obs(l,l,4*k,e1,True);sh=obs(l,l,k,e1,True);xs=dict(zip(ARMS,(phys,filt,tr,sh)))
 assert np.array_equal(phys[:2],filt[:2]) and np.array_equal(tr[:3],sh[:3]) and np.array_equal(phys[3],filt[3])
 out={'split':sp,'i':i,'D':D,'alpha':a,'lambda0':l,'kappa':k,'hidden_bias_C':biasC,'hidden_bias_W':biasW,'scales':{},'unique':0,'checks':3}
 for n in N:
  cache={}
  def calc(v):
   v=v[:n];key=hashlib.sha256(v.astype('<f8').tobytes()).hexdigest()
   if key not in cache:cache[key]=dict(desc=desc(t[:n],v),fields=battery(v))
   return cache[key]
  base={c:calc(x0[j]) for j,c in enumerate(CH)}
  end={arm:{c:calc(x[j]) for j,c in enumerate(CH)} for arm,x in xs.items()};out['unique']+=len(cache)
  assert end['PHYS']['A']==end['FILTER']['A'] and end['PHYS']['B']==end['FILTER']['B']
  assert all(end['TRANSPORT'][c]==end['SHAM'][c] for c in CH[:3]);out['checks']+=5
  out['scales'][str(n)]={'base':base,'end':end}
 return out
def feat(r,n,arm,channels,kind,fields=()):
 s=r['scales'][str(n)];z={}
 for c in channels:
  pre=s['base'][c];post=s['end'][arm][c]
  if kind!='29':
   kk=('range','var','lag1') if kind=='CLASSICAL' else tuple(pre['desc'])
   for k in kk:z[c+':DESC:'+k]=resolved_delta(pre['desc'][k],post['desc'][k])
  if kind in ('29','BASE29'):
   for f in FIELDS:
    if f not in fields:continue
    a,b=pre['fields'][f],post['fields'][f];va,vb=a['v'],b['v'];key=c+':'+f
    if type(va) in (int,float) and type(vb) in (int,float) and math.isfinite(va) and math.isfinite(vb):z[key]=resolved_delta(va,vb)
    elif isinstance(va,str) and isinstance(vb,str):z[key+':transition:'+va+'>'+vb]=1.
    z[key+':available0']=float(type(va) in (int,float) or isinstance(va,str))
    z[key+':available1']=float(type(vb) in (int,float) or isinstance(vb,str))
 return z
def data(rows,n,arms,ch,kind,F):return [feat(r,n,a,ch,kind,F) for r in rows for a in arms]
def models(X,Y,lab,classes,only_lr=False):
 out={}
 for name,model in [('LR',LogisticRegression(C=1,max_iter=1000,random_state=116)),('ET',ExtraTreesClassifier(n_estimators=100,min_samples_leaf=3,random_state=116,n_jobs=1))]:
  if only_lr and name=='ET':continue
  pred=model.fit(X,lab).predict_proba(Y);assert list(model.classes_)==list(range(classes));out[name]=pred
 return out
def score_all(train,cal,held,n,arms,ch,kind,F,only_lr=False):
 x=data(train,n,arms,ch,kind,F);b=[data(z,n,arms,ch,kind,F) for z in (cal,*held)]
 X,Y,dim=transform(x,[z for dd in b for z in dd]);labs=np.tile(np.arange(len(arms)),len(train));P=models(X,Y,labs,len(arms),only_lr);out={}
 for m,p in P.items():
  out[m]=[];st=0
  for dataset in b:
   sz=len(dataset);out[m].append(p[st:st+sz]);st+=sz
 return out,dim
def paired_ci(v,seed):
 r=np.random.default_rng(seed);b=v[r.integers(0,len(v),(2000,len(v)))].mean(axis=1);return np.quantile(b,[.025,.975]).tolist()
def metrics(p):
 # p arranged PHYS label0 and FILTER/other label1; true one-hot. Brier normalized binary.
 lab=np.tile([0,1],len(p)//2);err=((p[:,1]-lab)**2).reshape(-1,2).mean(axis=1);return err
def projs(labels):
 return {'mechanism':set(labels),'physical_slowing':{x=='PHYS' for x in labels},'instrument_drift':{x=='FILTER' for x in labels},'transport_change':{x=='TRANSPORT' for x in labels}}
def set_report(sets):
 S=[z for gr in sets for z in gr];N=len(S);truth=[x for gr in sets for x in ARMS]
 ans={'groups':len(sets),'world_arm_coverage':sum(t in s for t,s in zip(truth,S))/N,'group_simultaneous_coverage':sum(all(t in s for t,s in zip(ARMS,g)) for g in sets)/len(sets),'empty':sum(not s for s in S),'avg_size':sum(map(len,S))/N,'questions':{}}
 for q in ('mechanism','physical_slowing','instrument_drift','transport_change'):
  pred=[projs(s)[q] for s in S];tr=[next(iter(projs([t])[q])) for t in truth];ans['questions'][q]={'exclusive_correct':sum(len(s)==1 and t in s for s,t in zip(pred,tr)),'exclusive_wrong':sum(len(s)==1 and t not in s for s,t in zip(pred,tr)),'ambiguous':sum(len(s)>1 for s in pred),'empty':sum(not s for s in pred)}
 return ans
def main():
 p=argparse.ArgumentParser();p.add_argument('--jobs',type=int,default=5);p.add_argument('--suffix',default='');p.add_argument('--reuse',action='store_true');args=p.parse_args()
 if args.reuse:rows=json.loads(gzip.decompress((H/'measurements.json.gz').read_bytes()))
 else:
  with ProcessPoolExecutor(max_workers=args.jobs) as ex:
   rows=[]
   for i,r in enumerate(ex.map(work,[(s,i) for s,num in enumerate((24,32,32)) for i in range(num)])):
    rows.append(r)
    if (i+1)%8==0:print(i+1,'/88',flush=True)
  dump(H/('measurements'+args.suffix+'.json.gz'),rows)
 train=[r for r in json.loads(gzip.decompress(TRAIN.read_bytes())) if r['split']==0];cal=[r for r in rows if r['split']==0];held=[[r for r in rows if r['split']==s] for s in (1,2)]
 assert len(train)==32 and len(cal)==24 and all(len(r)==32 for r in held)
 result={'scope':'NEW_PROSPECTIVE_SYNTHETIC_GROUPS_FROZEN_S116_DEV_SELECTION','candidate_sha256':hashlib.sha256(CORE.read_bytes()).hexdigest(),'groups':dict(train=32,cal=24,held_nominal=32,held_shift=32),'requests':len(rows)*3*20,'unique':sum(r['unique'] for r in rows),'checks':sum(r['checks'] for r in rows),'tasks':{},'inverse_questions':{},'random_controls':{},'universal_reference4':False,'real_validation':False}
 for task,arms in [('PHYS_FILTER',('PHYS','FILTER')),('TRANSPORT_SHAM',('TRANSPORT','SHAM'))]:
  for n in N:
   opts=[('BASE','BASE',[]),('CLASSICAL','CLASSICAL',[]),('29','29',FIELDS),('BASE29','BASE29',FIELDS)]+[(k,'BASE29',v) for k,v in SUBSETS.items()]
   E={};base={}
   for name,kind,F in opts:
    ps,dim=score_all(train,cal,held,n,arms,CH,kind,F);E[name]={}
    for m,pp in ps.items():
     e=[metrics(z) for z in pp[1:]]
     if name=='BASE':base[m]=e
     E[name][m]=[]
     for sk,v in enumerate(e):
      diff=base[m][sk]-v
      gain=float(diff.mean()/base[m][sk].mean()) if base[m][sk].mean()>0 else None
      ci=paired_ci(diff,1173100+n+sk)
      E[name][m].append({'brier':float(v.mean()),'gain':gain,'ci':ci,'pass':bool(gain is not None and gain>=.05 and ci[0]>0),'features':dim})
   result['tasks'][f'{task}:{n}']=E
  for K in (4,8):
   x=[]
   for fields in FROZEN['draws'][str(K)]:
    ps,dim=score_all(train,cal,held,512,arms,CH,'BASE29',fields,True)
    x.append({'fields':fields,'held':[float(metrics(p).mean()) for p in ps['LR'][1:]],'features':dim})
   result['random_controls'][f'{task}:K{K}']=x
  print('task',task,flush=True)
 # Multi-level group-calibrated class sets: separate scores, one joint calibrated threshold per route.
 for ch in [('A','B'),CH]:
  for name,kind,F in [('BASE','BASE',[]),('BASE29','BASE29',FIELDS),('K8','BASE29',SUBSETS['K8'])]:
   modelsP={}
   for n in N:
    ps,_=score_all(train,cal,held,n,ARMS,ch,kind,F)
    modelsP[n]=ps
   for m in ('LR','ET'):
    # maximum across dependent arms and windows, not an average or independent multiplication
    vals=[]
    for n in N:
     p=modelsP[n][m][0].reshape(len(cal),4,4);true=np.stack([p[:,k,k] for k in range(4)],axis=1);vals.append(1-true)
    cs=np.max(np.stack(vals),axis=(0,2));rank=math.ceil((len(cs)+1)*.9);q=float(np.sort(cs)[rank-1]) if rank<=len(cs) else 1.
    out={'cal_rank':rank,'threshold':q,'holdouts':{}}
    for j,ds in enumerate(held):
     individual=[]
     r={}
     for n in N:
      P=modelsP[n][m][j+1].reshape(len(ds),4,4)
      if ch==('A','B'):
       assert np.array_equal(P[:,0],P[:,1]) and np.array_equal(P[:,2],P[:,3]);result['checks']+=2
      sets=[[{x for k,x in enumerate(ARMS) if 1-p[k]<=q} for p in gr] for gr in P]
      individual.append(sets);r[str(n)]=set_report(sets)
     cum=[[set.intersection(*(gr[i][a] for gr in individual)) for a in range(4)] for i in range(len(ds))]
     r['intersection']=set_report(cum);out['holdouts']['nominal' if j==0 else 'shift']=r
     assert all(cum[i][a]<=gr[i][a] for i in range(len(ds)) for a in range(4) for gr in individual);result['checks']+=len(ds)*4*3
    result['inverse_questions'][''.join(ch)+':'+name+':'+m]=out
 dump(H/('results'+args.suffix+'.json'),result)
 print('done',result['unique'],result['checks'],flush=True)
if __name__=='__main__':main()
