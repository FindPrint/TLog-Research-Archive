"""Independent raw observation, F3 entry, alias/prediction and cascade audits."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,collections,itertools,json,math,sys,importlib.util,warnings
from pathlib import Path
import numpy as np
from run import WORLDS,FIELDS,FAMILIES,SCALES,CORE_SHA,PROTO_SHA,SEED,sha,dump
C=collections.Counter();AVAILABLE={'AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY'}
def ck(k,v):
 assert bool(v),k;C[k]+=1
def close(a,b,tol=1e-12):return np.allclose(a,b,rtol=0,atol=tol)
def num(x):return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)
def val(f):return f['value'] if f['status'] in AVAILABLE else None
def ch(w,f,k,j):
 a=val(w['epochs'][0][j]['MIX29'][f]['fields'][k]);b=val(w['epochs'][1][j]['MIX29'][f]['fields'][k])
 if num(a) and num(b):return b-a
 if isinstance(a,str) and isinstance(b,str):return a+'->'+b
 return None
def simulate(r,t,e):
 c=math.cos(t);s=math.sin(t);out=np.empty_like(e);out[0]=e[0];scale=math.sqrt(1-r*r)
 for k in range(1,len(e)):
  x,y=out[k-1];out[k]=[r*(c*x-s*y)+scale*e[k,0],r*(s*x+c*y)+scale*e[k,1]]
 return out
def main():
 p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--evidence',required=True);p.add_argument('--results',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 ck('core_sha',sha(a.core)==CORE_SHA);ck('protocol_sha',sha(Path(__file__).parent/'PROTOCOL_FR.md')==PROTO_SHA)
 spec=importlib.util.spec_from_file_location('audit_v367',a.core);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
 E=json.loads(Path(a.evidence).read_text());R=json.loads(Path(a.results).read_text());ck('results_hash',R['source_sha']==sha(a.evidence))
 gs=E['groups'];ck('groups',len(gs)==44 and len({g['group'] for g in gs})==44)
 ck('split_counts',collections.Counter(g['split'] for g in gs)=={'DEV':20,'CAL':8,'HELD':16})
 calls=0
 for g in gs:
  split,i=g['split'],g['rep'];rng=np.random.default_rng(np.random.SeedSequence([SEED,('DEV','CAL','HELD').index(split),i]))
  fast=rng.uniform(.68,.82);slow=rng.uniform(.92,.96);theta=rng.uniform(.30,.65);ep=rng.normal(size=(2,384,2));zn=rng.normal(size=384);snap=rng.normal(size=(2,128,3))
  ck('physical_parameters',close((g['fast'],g['slow'],g['theta']),(fast,slow,theta),0))
  base=[simulate(fast,theta,ep[j]) for j in (0,1)];ss=simulate(slow,theta,ep[1]);zlat=np.empty_like(zn);zlat[0]=zn[0]
  for j in range(1,len(zlat)):zlat[j]=.4*zlat[j-1]+math.sqrt(.84)*zn[j]
  by={w['world']:w for w in g['worlds']};ck('worlds',list(by)==list(WORLDS))
  ck('REV_FRAME_alias',by['REV']['post']==by['FRAME']['post'] and by['REV']['epochs']==by['FRAME']['epochs'])
  ck('physical_REV_FRAME',by['REV']['physical']['pulse'][1]==-by['FRAME']['physical']['pulse'][1] and by['REV']['physical']['reported_pulse']==by['FRAME']['physical']['reported_pulse'])
  seen={};semantic=0
  for w in g['worlds']:
   world=w['world'];post=np.array(w['post']);pre=np.array(w['pre'])
   ck('pre_raw',close(pre,np.c_[base[0],np.zeros(384)]))
   xy=(ss if world=='SLOW' else base[1]).copy()
   if world in ('FRAME','REV'):xy[:,1]*=-1
   ck('post_raw',close(post,np.c_[xy,zlat if world=='DIM' else np.zeros(384)]))
   for ep in (0,1):
    tt=snap[ep].copy()
    if ep==0 or world!='DIM':tt[:,2]=0.
    ck('independent_snapshot',close(w['trans_pre' if ep==0 else 'trans_post'],tt,0))
   r=slow if world=='SLOW' else fast;t=-theta if world=='REV' else theta;P=w['physical']
   ck('physical_return',P['rho']==r and P['theta']==t and abs(P['return_rate']+math.log(r))<1e-14 and close(P['pulse'],[r*math.cos(t),r*math.sin(t)]))
   ck('physical_D',P['D']==(3 if world=='DIM' else 2))
   for ep,A in enumerate((pre,post)):
    for j,n in enumerate(SCALES):
     row=w['epochs'][ep][j];ck('same_count',3*n==len(A[:3*n,0]) and row['n']==n)
     vals=[(A[:3*n,0],row['TIME29'])]+[(A[:n,k],row['MIX29'][f]) for k,f in enumerate(('X','Y','Z'))]
     for arr,b in vals:
      semantic+=1;key=np.ascontiguousarray(arr).tobytes()
      ck('29_slots',set(b['fields'])==set(FIELDS))
      if key in seen:ck('cache_identical',seen[key]==b)
      else:
       seen[key]=b
       # Sample actual qualified engine on two unique keys per group.
       if len(seen) in (1,10,20):
        with warnings.catch_warnings():
         warnings.simplefilter('ignore');p=m.s57_qualified_battery(np.ascontiguousarray(arr),backend='f3',order='ordered_time',dt=1.,clock_provenance='S135 synthetic physical step')
        ck('actual_F3_status',p['status']==b['status'] and p['physical_qualification']=='NOT_ESTABLISHED')
        for k,v in p['fields'].items():
         z=v['value'];z=z.item() if isinstance(z,np.generic) else z;z=None if isinstance(z,float) and not math.isfinite(z) else z
         ck('actual_F3_field',b['fields'][k]=={'value':z,'unit':v['unit'],'status':v['status']})
        calls+=1
     mix=A[:n];cov=(mix-mix.mean(0)).T@(mix-mix.mean(0))/n
     for ii in range(3):
      ck('mix_direct_variance',abs(row['MIX'][f'variance{ii}']-cov[ii,ii])<1e-12)
      for jj in range(ii+1,3):ck('mix_direct_covariance',abs(row['MIX'][f'cov{ii}{jj}']-cov[ii,jj])<1e-12)
     ck('mix_rank',row['MIX']['rank']==np.linalg.matrix_rank(mix-mix.mean(0)))
     ck('time_var',abs(row['TIME']['variance']-np.var(A[:3*n,0]))<1e-12)
   if world in ('REV','DIM','FRAME'):ck('TIME_exact_alias',np.array_equal(post[:,0],np.array(by['BASE']['post'])[:,0]))
  ck('counts',semantic==g['requests'] and len(seen)==g['actual_calls'])
 ck('counts_total',sum(g['requests'] for g in gs)==E['semantic_requests'] and sum(g['actual_calls'] for g in gs)==E['actual_calls'])
 # Independent scores from raw probability tables; alias/upper limits preserved.
 y=np.tile(np.arange(5),16);groups=np.repeat(np.arange(16),5)
 for mode,rs in R['variants'].items():
  for alg,o in rs.items():
   p=np.array(o['HELD']['probabilities']);ck('probability_shape',p.shape==(80,5) and close(p.sum(1),1))
   ck('brier',abs(((np.eye(5)[y]-p)**2).sum(1).mean()-o['HELD']['brier'])<1e-14)
   ck('accuracy',o['HELD']['accuracy']==float(np.mean(y==np.argmax(p,axis=1))))
   ck('REV_FRAME_equal_predictions',np.array_equal(p[2::5],p[4::5]))
   ck('max_accuracy_alias',o['HELD']['accuracy']<=.8)
   if mode in ('BASE_TIME','BASE_TIME+29'):ck('X_only_limit',o['HELD']['accuracy']<=.4 and all(np.array_equal(p[0::5],p[j::5]) for j in (2,3,4)))
   if mode=='BASE_TRANS':ck('trans_limit',o['HELD']['accuracy']<=.4 and all(np.array_equal(p[0::5],p[j::5]) for j in (1,2,4)))
  ck('variant_scope',len(R['variants'])==50)
 rng=np.random.default_rng(13502272);idx=rng.integers(16,size=(5000,16))
 for g in R['gates']:
  A=np.asarray(R['variants'][g['A']][g['model']]['HELD']['probabilities']);B=np.asarray(R['variants'][g['B']][g['model']]['HELD']['probabilities'])
  d=(((np.eye(5)[y]-A)**2).sum(1)-((np.eye(5)[y]-B)**2).sum(1)).reshape(16,5).mean(1);d=d[sorted(range(16),key=lambda i:f'HELD|{i}')];lo,hi=np.quantile(d[idx].mean(1),[.05/12,1-.05/12])
  ck('gate',close([d.mean(),lo,hi],[g['difference'],*g['CI']]) and g['gate']==bool(lo>0))
 # Independent calibration recompute, all signed departures and first-resolution scale.
 cas=R['cascade'];slots=[(f,k,j) for f in ('X','Y','Z') for k in FIELDS for j in range(3)];scale={}
 for f,k,j in slots:
  v=np.array([ch(g['worlds'][0],f,k,j) for g in gs if g['split']=='DEV' and num(ch(g['worlds'][0],f,k,j))])
  if len(v):
   q=np.quantile(v,[.25,.75]);den=q[1]-q[0];fl=32*np.spacing(np.max(np.abs(v)))
   if math.isfinite(den) and den>fl:scale[f,k,j]=float(den)
 ck('cal_scales',cas['scale']=={'|'.join(map(str,k)):v for k,v in scale.items()})
 def score(w):return max((abs(ch(w,*s))/v for s,v in scale.items() if num(ch(w,*s))),default=0.)
 cal=[score(g['worlds'][0]) for g in gs if g['split']=='CAL'];th=max(cal)
 ck('cal_max',cas['cal_scores']==cal and cas['threshold']==th and cas['cal_rank']==8)
 rr={(z['group'],z['world']):z for z in cas['held']}
 for g in gs:
  if g['split']!='HELD':continue
  for w in g['worlds']:
   r=rr[g['group'],w['world']];alerts={s:int(np.sign(ch(w,*s))) for s,v in scale.items() if num(ch(w,*s)) and abs(ch(w,*s))/v>th}
   ck('alerts',r['alerts']==[list(s)+[v] for s,v in sorted(alerts.items())] and r['max_score']==score(w))
   first={}
   for s in sorted(alerts):
    f,k,j=s;first.setdefault((f,k),j)
   ck('first_scale',r['first']==[[f,k,j,alerts[f,k,j]] for f,k,j in sorted(alerts) if first[f,k]==j])
   for q in r['oppositions']:
    f,j,A,B,sa,sb,dep=q;ck('opposition',alerts[f,A,j]==sa and alerts[f,B,j]==sb and sa*sb==-1)
   for q in r['raw_oppositions']:
    f,j,A,B,sa,sb,dep=q;ck('raw_opposition',int(np.sign(ch(w,f,A,j)))==sa and int(np.sign(ch(w,f,B,j)))==sb and sa*sb==-1)
 dump(a.output,{'assertions':sum(C.values()),'checks':dict(C),'actual_F3_calls':calls,'scope':'synthetic physical mechanism and observation frame, passive classification only'})
if __name__=='__main__':main()
