"""Independent audit of factorial map truths, measurement controls and frozen gate scores."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import hashlib,json,math
import numpy as np
import run
R=Path(__file__).resolve().parent
C=0
def ck(x):
 global C
 assert x;C+=1
def read(n):return json.loads((R/n).read_text())
parts={k:run.load(k) for k in ('train','cal','null','held')}
ck(list(map(len,parts.values()))==[112,141,117,240])
ids=[tuple(g['identity']) for q in parts.values() for g in q];ck(len(ids)==len(set(ids))==610)
expected={(741000,r,f,g) for r in (0,1,2,3) for f in ((0,1,5) if r==3 else range(8) if r==2 else range(7)) for g in range(16 if r==0 else 39 if r==3 or (r==1 and f<3) else 6 if r==1 else 40 if f<3 or f==6 else 20)}
ck(set(ids)==expected)
for name in ('FROZEN.sha256','DEV_INPUTS.sha256','FIT_FROZEN.sha256'):
 for l in (R/name).read_text().splitlines():
  h,n=l.split('  ');ck(hashlib.sha256((R/n).read_bytes()).hexdigest()==h)
rows=0;bats=0;hashes=0;truth_n=0;responses=0;alias=0
yh=[];hi_ids=[];rough=[];branch=[];response_stats={}
for folder,gs in parts.items():
 for g in gs:
  role,f,j=g['identity'][1:];X,w,meta=run.latent(role,f,j);ck(run.hasharr(X@w)==g['projected_latent_hash']);hashes+=1;ck(meta==g['metadata'])
  if f==6:
   for r in (0,1):
    a,b=[x for x in g['rows'] if x['rough']==r];ck(a['views']==b['views']);ck(a['labels'][0][0]==1 and b['labels'][0][0]==0);ck(a['labels'][0][-1]==1 and b['labels'][0][-1]==0);ck(a['labels'][0][5]==b['labels'][0][5]==1);alias+=1
  for b in g['rows']:
   rows+=1;rr=b['rough'];sigma=.01 if rr==0 else .25;obs=X@w+sigma*run.rng(role,f,j,30+rr).normal(size=512)
   for hi,h in enumerate(run.H):
    u=b['views'][hi];start=256-h
    ck(np.array_equal(obs[start:256],np.array(u['base'])));ck(run.hasharr(obs[start:256])==u['hash']);hashes+=1;ck(len(u['base'])==h and len(u['duplicate'])==len(u['probe'])==8)
    d=np.array(u['probe_truth_response'])
    if meta['a'] is not None:
     # independent same-innovation recurrence for actual perturbation
     v=[.04*w[0]]
     for k in range(7):v.append(meta['a']*v[-1])
     ck(np.allclose(v,d,atol=1e-15,rtol=0));responses+=8
    signal=X@w
    dup=signal[start:start+8]+sigma*run.rng(role,f,j,40+rr,hi).normal(size=8)
    pr=signal[start:start+8]+d+sigma*run.rng(role,f,j,50+rr,hi).normal(size=8)
    ck(np.array_equal(dup,u['duplicate']));ck(np.array_equal(pr,u['probe']))
    expected=[int(f!=7 and (f!=6 or b['branch']==0)),rr,int(meta['event'] is not None and 256<=meta['event']<256+h),int(meta['a']>=.95) if meta['a'] is not None else None,int(meta['q']==3),int(f==6) if f in (1,2,3,4,6) else None,int(f==6 and b['branch']==0)]
    ck(expected==b['labels'][hi]);truth_n+=len(expected);ck(set(u['battery']['values'])==set(run.N) and set(u['battery']['status'])==set(run.N));bats+=1
    if folder=='held':
     d0=run.response(u['base'],u['duplicate']);d1=run.response(u['base'],u['probe']);k=g['family']+':'+str(rr)
     q=response_stats.setdefault(k,{'views':0,'dup_qualified':0,'probe_qualified':0,'probe_slope':[]})
     q['views']+=1;q['dup_qualified']+=d0[5];q['probe_qualified']+=d1[5]
     if d1[-1] is not None:q['probe_slope'].append(d1[-1])
   if folder=='held':yh.append(b['labels']);hi_ids.append(g['identity']);rough.append(rr);branch.append(b['branch'])
ref=read('NULL_LIBRARY.json');independent=run.refs(parts['null']);ck(ref==independent)
p=read('PREDICTIONS.json');s=read('SUMMARY.json');fit=read('FIT.json');Y=np.array(yh,float);ck(np.allclose(Y,np.asarray(p['truth'],float),equal_nan=True));ck(p['ids']==hi_ids and p['rough']==rough and p['branch']==branch)
keys=list(dict.fromkeys(tuple(k) for k in hi_ids));ix=[np.array([tuple(x)==k for x in hi_ids]) for k in keys];fam=np.array([k[2] for k in keys])
def avg(v):return np.array([np.nanmean(v[z]) for z in ix])
def mx(v):return np.array([np.nanmax(v[z]) for z in ix])
scores={};metrics=0;df=[]
for name in fit['variants']:
 b=[];maxs=[]
 for key,model in fit['models'].items():
  out=np.asarray(p['predictions'][key][name],float);y=Y[:,run.H.index(int(key.split(':')[1]))];v=avg(np.nanmean((out-y)**2,axis=1));ck(abs(v.mean()-s['scores'][name]['detail'][key]['Brier'])<1e-12);metrics+=1;b.append(v);maxs.append(out[:,-1])
  if name in ('H4','H5_LITERAL','H7_LITERAL','H5_NULL','H7_NULL','H7_GROUP_PROBE','PROBE_ALL_UNGROUPED','H7_TYPED_PROBE'):
   df += [a['df'] for a in model[name]['models'] if a['status']=='FIT']
  # Every HIDDEN alias roughness-specific pair should produce identical all scores.
  for i,k in enumerate(keys):
   if k[2]==6:
    a=out[ix[i]];ck(np.allclose(a[0],a[1],atol=0,rtol=0,equal_nan=True));ck(np.allclose(a[2],a[3],atol=0,rtol=0,equal_nan=True))
 scores[name]=np.mean(b,axis=0);ck(abs(scores[name].mean()-s['scores'][name]['Brier'])<1e-12)
 g=mx(np.nanmax(np.stack(maxs),axis=0));cal=np.asarray(fit['calmax'][name]);pv=(1+np.sum(cal[:,None]>=g[None,:],axis=0))/118;ck(np.array_equal(pv,p['alerts'][name]['p']))
 # Independent FPR/power counts including exact equality on alias lift/compact.
 a=pv<=.05;g0=s['scores'][name]['global']
 for j in range(8):ck(int(np.sum(a&(fam==j)))==g0['families'][run.F[j]]['k'])
 ck(g0['lift_false_alert']==g0['compact_chaos_power'])
for l,r in (('H4','H5_LITERAL'),('H4','H7_LITERAL'),('H5_NULL','H7_NULL')):
 ck(all(np.array_equal(np.asarray(z[l],float),np.asarray(z[r],float),equal_nan=True) for z in p['predictions'].values()));ck(s['exact_renames'][l+'='+r])
gates=[]
for i,g in enumerate(s['gates']):
 d=scores[g['baseline']]-scores[g['candidate']];r=np.random.default_rng(np.random.SeedSequence([741000,98,i]));sel=np.hstack([r.choice(np.where(fam==j)[0],(4000,np.sum(fam==j)),replace=True) for j in range(8)]);ci=np.percentile(d[sel].mean(1),[2.5,97.5]);w=int(sum(d>0));l=int(sum(d<0));n=w+l;pval=sum(math.comb(n,k) for k in range(w,n+1))/2**n if n else 1.
 ck(abs(d.mean()-g['gain'])<1e-12);ck(np.allclose(ci,g['CI95'],atol=1e-12,rtol=0));ck(pval==g['p']);gates.append(g)
running=0
for i,j in enumerate(sorted(range(4),key=lambda j:gates[j]['p'])):
 g=gates[j];running=max(running,min(1,(4-i)*g['p']));ck(running==g['holm']);ck(bool(g['gain']>=.005 and g['CI95'][0]>0 and running<.05 and g['by_family']['WALK_TRANSFER']>=0)==g['score_gate']);ck(not g['full_gate'])
# Independent brute-force leave-one-out null ranks on first and last held rows, all fields/nuls.
nr=read('NULL_RANKS.json');ncheck=0
for row,gg,b in ((nr[0],parts['held'][0],parts['held'][0]['rows'][0]),(nr[-1],parts['held'][-1],parts['held'][-1]['rows'][-1])):
 h=row['h'];obs=b['views'][run.H.index(h)]['battery']['values']
 for key,d in row['ranks'].items():
  for n,o in d.items():
   v=[obs[n]]+[r[n] for r in ref[key]]
   if any(a is None for a in v):expected=None
   elif n=='SpectralRegime':q=[-v.count(a) for a in v];expected=sum(u>=q[0] for u in q)/len(v)
   else:q=[abs(v[i]-np.median(v[:i]+v[i+1:])) for i in range(len(v))];expected=sum(u>=q[0] for u in q)/len(v)
   ck(expected==o['p']);ck(sum(a is not None for a in v)==o['available']);ncheck+=1
run.write(R/'AUDIT.json',{'assertions':C,'groups':len(ids),'row_records_including_nulls':rows,'battery_records_including_shared_alias':bats,'field_objects':bats*29,'hash_checks':hashes,'truth_checks':truth_n,'return_recurrence_checks':responses,'alias_roughness_pairs_all_splits':alias,'score_metrics':metrics,'df_range': [min(df),max(df)],'null_rank_bruteforce_checks':ncheck,'response_diagnostics':{k:{**{a:z for a,z in v.items() if a!='probe_slope'},'median_probe_slope':float(np.median(v['probe_slope'])) if v['probe_slope'] else None} for k,v in response_stats.items()},'gates':gates})
print('audit',C,rows,bats,hashes,truth_n,responses,alias,metrics,ncheck)
