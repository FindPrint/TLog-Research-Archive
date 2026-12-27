"""Post-freeze audit: independently regenerate trajectories and verify score gates."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import run,math,json,hashlib
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent
C=0
def ck(ok):
 global C
 assert ok
 C+=1
def read(n):return json.loads((R/n).read_text())
parts={p:run.load(p) for p in ('train','cal','held')}
ck(list(map(len,parts.values()))==[120,118,205]);ident=[tuple(g['identity']) for v in parts.values() for g in v];ck(len(ident)==len(set(ident))==443)
expected={(731000,r,f,i) for r in range(3) for f in (range(7) if r==2 else range(6)) for i in range(20 if r==0 else 39 if r==1 and f<2 else 10 if r==1 else 40 if f<2 else 25)}
ck(set(ident)==expected)
for manifest in ('FROZEN.sha256','DEV_INPUTS.sha256','FIT_FROZEN.sha256'):
 for line in (R/manifest).read_text().splitlines():
  h,n=line.split('  ');ck(hashlib.sha256((R/n).read_bytes()).hexdigest()==h)
hashchecks=0;batteries=0;targetchecks=0;alias=0;Y=[];ids=[];truth_by={};observed_path_counts={}
for name,gs in parts.items():
 for g in gs:
  role,f,j=g['identity'][1:]
  if f==5:
   a,b=g['branches'];ck(np.array_equal(np.array(a['observation'])[:,:2],np.array(b['observation'])[:,:2]));alias+=1
  for b in g['branches']:
   lat,par=run.simulate(role,f,j,b['branch']);obs=run.observation(role,f,j,lat,b['branch'])
   ck(run.hasharr(lat)==b['latent_hash']);ck(run.hasharr(obs)==b['observation_hash']);ck(run.hasharr(obs[:512])==b['observation_prefix_hash']);ck(np.array_equal(obs[:512],np.array(b['observation'])));hashchecks+=3
   q=[]
   for i,h in enumerate(run.H):
    v=b['views'][i];even=np.arange(512-2*h,512,2);odd=even+1;ck(np.array_equal(v['indices_even'],even));ck(np.array_equal(v['indices_odd'],odd));ck(len(even)==len(odd)==h)
    for k,val in [('BASE',obs[even,0]),('REDUNDANT',obs[even,1]),('INTERLEAVED',obs[odd,0]),('INDEPENDENT',obs[even,2])]:
     ck(run.hasharr(val)==v['hashes'][k]);hashchecks+=1;ck(len(v['batteries'][k]['values'])==29 and len(v['batteries'][k]['status'])==29);batteries+=1
    # First passage independently via boolean event array, no call to target().
    true=v['target'];seg=lat[512:513+2*h];above=seg[:,0]>=1
    if above[0]:a,w,d=None,None,None;status='PREEXISTING_ABOVE'
    elif not np.any(above[1:]):a,w,d=0,None,1.;status='RIGHT_CENSORED'
    else:
     hit=np.argmax(above);a,w,d=1,int(np.any(abs(seg[:hit,1])>=.8)),hit/(2*h);status='OBSERVED'
    ck((true['passage'],true['waypoint'],true['delay'],true['censor'])==(a,w,d,status));targetchecks+=4;q.append([a,w,d])
    if name=='held':
     k=f'{g["family"]}:{h}';row=observed_path_counts.setdefault(k,{'passages':0,'waypoint_yes':0,'waypoint_no':0,'preexisting_above':0,'right_censored':0})
     row['passages']+=a==1;row['waypoint_yes']+=w==1;row['waypoint_no']+=w==0;row['preexisting_above']+=status=='PREEXISTING_ABOVE';row['right_censored']+=status=='RIGHT_CENSORED'
   if name=='held':Y.append(q);ids.append(g['identity'])
fit=read('FIT.json');pred=read('PREDICTIONS.json');s=read('SUMMARY.json');ck(pred['ids']==ids);Y=np.array(Y,float);ck(np.allclose(Y,np.asarray(pred['truth'],float),equal_nan=True))
keys=list(dict.fromkeys(tuple(k) for k in ids));ix=[np.array([tuple(k)==q for k in ids]) for q in keys];fam=np.array([k[2] for k in keys])
def avg(x):return np.array([np.nanmean(x[z]) if np.any(np.isfinite(x[z])) else np.nan for z in ix])
def mx(x):return np.array([np.nanmax(x[z]) if np.any(np.isfinite(x[z])) else np.nan for z in ix])
scores={};metrics=0;capacity=0;df=[]
for key,models in fit['models'].items():
 for n in ('ALL25','H4','H5'):
  q=models[n];ck(abs(sum(np.asarray(q['w'][-50:])**2)-1)<1e-12);capacity+=1
 for n in ('SIMPLE','META','ALL25','H4','H5'):
  q=models[n]['models'][0];df.append(q['df'])
for code,summary in s['scores'].items():
 arm,name=code.split(':');rows=[];maxs=[]
 for key,p in pred['predictions'].items():
  if not key.startswith(arm+':'):continue
  y=Y[:,run.H.index(int(key.split(':')[2])),0];z=np.asarray(p[name],float)[:,0];b=avg((y-z)**2);rows.append(b);maxs.append(z)
  ck(abs(np.nanmean(b)-summary['detail'][key]['passage_Brier'])<1e-12);metrics+=1
 A=np.array(rows);den=np.sum(np.isfinite(A),axis=0);v=np.divide(np.nansum(A,axis=0),den,out=np.full(len(keys),np.nan),where=den>0);scores[code]=v;ck(abs(np.nanmean(v)-summary['Brier'])<1e-12)
 z=mx(np.nanmax(np.array(maxs),axis=0));cal=np.array(fit['calmax'][code]);pv=(1+np.sum(cal[:,None]>=z[None,:],axis=0))/79;ck(np.array_equal(pv,pred['alerts'][code]['p']))
 # alias x-only predictions must be identical; independent force arm allowed to differ
 if arm in ('REDUNDANT','INTERLEAVED'):
  for key,p in pred['predictions'].items():
   if key.startswith(arm+':'):
    z=np.asarray(p[name],float)
    for i,k in enumerate(keys):
     if k[2]==5:ck(np.allclose(z[ix[i]][0],z[ix[i]][1],atol=0,rtol=0,equal_nan=True))
gates=[]
for i,g in enumerate(s['gates']):
 d=scores[g['baseline']]-scores[g['candidate']];ok=np.isfinite(d);strata=[np.flatnonzero(ok&(fam==j)) for j in range(7)];rng=np.random.default_rng(np.random.SeedSequence([731000,99,i]));sel=np.hstack([rng.choice(z,(4000,len(z)),replace=True) for z in strata if len(z)])
 ci=np.percentile(d[sel].mean(1),[2.5,97.5]);w=int(np.sum(d[ok]>0));l=int(np.sum(d[ok]<0));pval=sum(math.comb(w+l,k) for k in range(w,w+l+1))/2**(w+l)
 ck(abs(np.mean(d[ok])-g['gain'])<1e-12);ck(np.allclose(ci,g['CI95'],atol=1e-12,rtol=0));ck(pval==g['p']);gates.append(g)
running=0
for i,j in enumerate(sorted(range(4),key=lambda i:gates[i]['p'])):
 g=gates[j];running=max(running,min(1,(4-i)*g['p']));ck(running==g['holm']);passed=g['gain']>=.01 and g['CI95'][0]>0 and running<.05 and g['coverage']>=.9 and g['by_family']['PENDULUM_TRANSFER']>=0 and s['scores'][g['candidate']]['global']['gate'];ck(bool(passed)==g['pass'])
run.write(R/'AUDIT.json',{'assertions':C,'groups':len(ident),'batteries':batteries,'field_objects':batteries*29,'trajectory_count':batteries//12,'hash_checks':hashchecks,'target_checks':targetchecks,'alias_pairs':alias,'score_metrics':metrics,'capacity_checks':capacity,'passage_df_range':[min(df),max(df)],'observed_paths':observed_path_counts,'gates':gates})
print('audit',C,batteries,hashchecks,targetchecks,alias,metrics,capacity)
