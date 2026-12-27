"""Only finalized S73 A/C public archives; independent scoring, no model refit."""
import argparse,collections,hashlib,io,itertools,json,math,zipfile
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
N=0
def ck(x):
 global N
 assert x
 N+=1
def near(a,b):return np.allclose(a,b,atol=1e-12,rtol=1e-12,equal_nan=True)
def audit_zip(p):
 z=zipfile.ZipFile(p);ck(z.testzip() is None);ck(len(z.namelist())==len(set(z.namelist())))
 # find explicit manifest under root (exclude freeze)
 mf=[x for x in z.namelist() if x.endswith('MANIFEST.sha256')]
 ck(len(mf)==1);prefix=mf[0][:-len('MANIFEST.sha256')]
 def get(name):return z.read(prefix+name)
 m={line.split()[1].removeprefix('./'):line.split()[0]for line in get('MANIFEST.sha256').decode().splitlines()}
 for k,v in m.items():ck(sha(get(k))==v)
 return z,prefix,get,dict(archive_sha256=sha(Path(p).read_bytes()),crc=True,manifest_entries=len(m),unmanifested=[name for name in z.namelist()if not name.endswith('/') and name!=mf[0] and name.removeprefix(prefix) not in m])
def seals(z,base,get,names):
 result={}
 for mf in names:
  if base+mf not in z.namelist():continue
  good=0;missing=[]
  for line in get(mf).decode().splitlines():
   h,k=line.split();k=k.removeprefix('./')
   if base+k not in z.namelist():
    # exact engine seal in another branch, verify from separately supplied immutable candidate if present
    p0=R/'root/kit/TLog_V3_2_5_Universel_Candidate.py'
    if p0.is_file() and 'Candidate.py' in k:ck(sha(p0.read_bytes())==h);good+=1
    else:missing.append(k)
   else:ck(sha(get(k))==h);good+=1
  result[mf]={'verified':good,'not_in_archive':missing}
 return result
def audit_a(p):
 z,base,get,out=audit_zip(p);j=lambda k:json.loads(get(k));s=j('SUMMARY.json');pred=j('PREDICTIONS.json');fit=j('FIT.json')
 out['seals']=seals(z,base,get,('FROZEN.sha256','DEV_INPUTS.sha256','FIT_FROZEN.sha256'));ck(fit['source']=='e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc')
 parts={part:[j(x.removeprefix(base))for x in sorted(z.namelist())if x.startswith(base+part+'/')and x.endswith('.json')]for part in ('train','cal','held')}
 ck([len(v)for v in parts.values()]==[120,118,205]);ident=[tuple(g['identity'])for v in parts.values()for g in v];ck(len(set(ident))==443)
 Y=[];ids=[];branches=[];obs_counts=collections.defaultdict(collections.Counter);pairs=collections.defaultdict(collections.Counter);batteries=0;trajectories=0;alias=0
 for pt,gs in parts.items():
  for g in gs:
   b=g['branches'];alias+=len(b)==2
   if len(b)==2:
    ck(np.array_equal(np.asarray(b[0]['observation'])[:,:2],np.asarray(b[1]['observation'])[:,:2]))
   for t in b:
    trajectories+=1;obs=np.asarray(t['observation']);ck(obs.shape==(512,3));row=[]
    for h,v in zip((64,128,256),t['views']):
     a=np.asarray(v['indices_even']);o=np.asarray(v['indices_odd']);ck(np.array_equal(a,np.arange(512-2*h,512,2)));ck(np.array_equal(o,a+1))
     for key,x in [('BASE',obs[a,0]),('REDUNDANT',obs[a,1]),('INTERLEAVED',obs[o,0]),('INDEPENDENT',obs[a,2])]:
      ck(sha(np.asarray(x,dtype='<f8').tobytes())==v['hashes'][key]);ck(len(v['batteries'][key]['values'])==29);batteries+=1
     q=v['target'];row.append([q['passage'],q['waypoint'],q['delay']]);obs_counts[pt+':'+g['family']+':'+str(h)][q['censor']]+=1
     if q['passage']==1:obs_counts[pt+':'+g['family']+':'+str(h)]['waypoint_'+str(q['waypoint'])]+=1
     if g['identity'][2]<2:ck(q['passage']==0)
    if pt=='held':Y.append(row);ids.append(g['identity']);branches.append(t['branch'])
   if len(b)==2:
    for h,v,w in zip((64,128,256),b[0]['views'],b[1]['views']):
     a,c=v['target']['passage'],w['target']['passage'];pairs[pt+':'+str(h)]['opposite' if a is not None and c is not None and a!=c else 'censored' if a is None or c is None else 'same']+=1
 Y=np.asarray(Y,float);ck(ids==pred['ids']);ck(branches==pred['branches']);ck(near(Y,np.asarray(pred['truth'],float)));keys=list(dict.fromkeys(tuple(i)for i in ids));group=[np.flatnonzero([tuple(i)==k for i in ids])for k in keys];fam=np.asarray([k[2]for k in keys])
 def avg(z):return np.array([np.mean(z[ix][np.isfinite(z[ix])])if np.any(np.isfinite(z[ix]))else np.nan for ix in group])
 def mx(z):return np.array([np.nanmax(z[ix])if np.any(np.isfinite(z[ix]))else np.nan for ix in group])
 truth=mx(Y[:,-1,0]);ck(near(truth,np.asarray(s['truth_passage_long'],float)));allscore={};metrics={}
 def rate(k,n):
  p=k/n;d=1+1.96**2/n;term=1.96*math.sqrt(p*(1-p)/n+1.96**2/(4*n*n))
  return [max(0,(p+1.96**2/(2*n)-term)/d),min(1,(p+1.96**2/(2*n)+term)/d)]
 for code,ss in s['scores'].items():
  arm,name=code.split(':');loss=[];pp=[]
  for key,ds in pred['predictions'].items():
   if not key.startswith(arm+':'):continue
   fi=(64,128,256).index(int(key.split(':')[2]));past=np.asarray(ds[name],float)[:,0];g=avg((Y[:,fi,0]-past)**2);loss.append(g);pp.append(past);ck(near(np.nanmean(g),ss['detail'][key]['passage_Brier']))
   if arm!='INDEPENDENT':
    for ix in group:
     if len(ix)==2:ck(near(np.asarray(ds[name],float)[ix[0]],np.asarray(ds[name],float)[ix[1]]))
  A=np.array(loss);allscore[code]=np.array([np.mean(col[np.isfinite(col)])if np.any(np.isfinite(col))else np.nan for col in A.T]);ck(near(np.nanmean(allscore[code]),ss['Brier']))
  maxi=mx(np.nanmax(np.array(pp),axis=0));cal=np.asarray(fit['calmax'][code]);ck(len(cal)==78);pv=np.array([(1+sum(cal>=v))/79 for v in maxi]);ck(near(pv,pred['alerts'][code]['p']));al=(pv<=.05)&np.isfinite(maxi)
  nulls=[]
  for f,nm in [(0,'STABLE'),(1,'DRIFT_NULL')]:
   ix=fam==f;k=int(sum(al[ix]));n=int(sum(ix));ci=rate(k,n);ck(near([k,n,k/n,*ci],[ss['global']['families'][nm]['k'],ss['global']['families'][nm]['n'],ss['global']['families'][nm]['rate'],*ss['global']['families'][nm]['wilson95']]));nulls.append(dict(k=k,n=n,rate=k/n,wilson=ci))
  power=float(sum(al[truth==1])/sum(truth==1));cov=float(np.mean(np.isfinite(maxi)));gate=all(x['rate']<=.05 and x['wilson'][1]<=.1 for x in nulls)and power>=.5 and cov>=.9
  ck(near(power,ss['global']['power']['rate']));ck(near(cov,ss['global']['coverage']));ck(gate==ss['global']['gate']);metrics[code]=dict(nulls=nulls,power=power,coverage=cov,gate=gate)
 gs=[]
 for i,g in enumerate(s['gates']):
  d=allscore[g['baseline']]-allscore[g['candidate']];ok=np.isfinite(d);r=np.random.default_rng(np.random.SeedSequence([731000,99,i]));ix=np.concatenate([r.choice(jj,(4000,len(jj)))for f in range(7)if len(jj:=np.flatnonzero(ok&(fam==f)))],axis=1);ci=np.percentile(np.mean(d[ix],axis=1),[2.5,97.5]);wins=int(sum(d[ok]>0));n=int(sum(d[ok]!=0));pval=math.fsum(math.comb(n,k)/2**n for k in range(wins,n+1));by=float(np.nanmean(d[fam==6]));ck(near([np.mean(d[ok]),*ci,pval,np.mean(ok),by],[g['gain'],*g['CI95'],g['p'],g['coverage'],g['by_family']['PENDULUM_TRANSFER']]));gs.append(dict(candidate=g['candidate'],baseline=g['baseline'],gain=g['gain'],ci=ci.tolist(),p=pval,coverage=g['coverage'],pendulum=by,global_gate=metrics[g['candidate']]))
 mxp=0
 for i,k in enumerate(sorted(range(4),key=lambda k:gs[k]['p'])):
  g=gs[k];mxp=max(mxp,min(1,(4-i)*g['p']));g['holm']=mxp;g['pass']=bool(g['gain']>=.01 and g['ci'][0]>0 and mxp<.05 and g['coverage']>=.9 and g['pendulum']>=0 and g['global_gate']['gate']);ck(near(mxp,s['gates'][k]['holm']));ck(g['pass']==s['gates'][k]['pass'])
 out.update(groups=len(ident),trajectories=trajectories,alias_groups=alias,batteries=batteries,counts=obs_counts,alias_labels=pairs,gates=gs,one_false_alarm_wilson40=rate(1,40),null_truth_verified=True)
 return out
def audit_c(p):
 z,b,get,out=audit_zip(p);j=lambda k:json.loads(get(k));out['seals']=seals(z,b,get,('FROZEN.sha256','DEV.sha256','HELD.sha256'));fit=j('DEV/MODEL.json');res={}
 for split,n,first in [('DEV',24,731000),('HELD',48,732000)]:
  F=j(split+'/FITS.json');B=j(split+'/BATTERIES.json');S=j(split+'/RESULTS.json');ck(len(F)==3*n and len(B)==24*n);ck(sorted(set(q['seed']for q in F))==list(range(first,first+n)));ck(all(len(q['fields'])==29 for q in B))
  ids=sorted(set(q['seed']for q in F));keys=['red','complementary','direct'];err=[];crit={}
  for seed in ids:
   f=[q for q in F if q['seed']==seed];ck(sorted(q['condition']for q in f)==[-1,0,1]);ck(len(set(q['alias_sha']for q in f))==1);ck(len({q['p']for q in f})==1);ck(f[0]['p']==(seed-first)//(n//3)+1)
   err.append([sum(np.sign(q[k])!=q['condition']for q in f if q['condition'])/2 for k in keys])
  for k in keys:crit[k]=np.mean([abs(q[k])for q in F if q['condition']==0]);ck(near(crit[k],S['acquisition']['critical'][k]['mean_abs_error']))
  E=np.asarray(err);gain=E[:,0]-E[:,1];rr=np.random.default_rng(733001);ci=np.quantile(np.take(gain,rr.integers(n,size=(4000,n))).mean(1),[.025,.975]);gate=bool(gain.mean()>=.2 and ci[0]>0 and E[:,2].mean()<=.15 and E[:,1].mean()<=.15);q=S['acquisition'];ck(near([E[:,i].mean()for i in range(3)],[q['BER'][k]for k in keys]));ck(near(ci,q['gain_CI']) and near(gain.mean(),q['gain']) and gate==q['PASS'])
  refs={}
  for k,model in fit.items():
   route,field=k.split('_',1);Rr=[q for q in B if q['route']==route and q['observation']=='calibrated' and q['n']==128 and q['duration']==8]
   ck(len(Rr)==3*n);binary=[q for q in Rr if q['condition']];critical=[q for q in Rr if not q['condition']];r={}
   for m,v in model.items():
    err=sum(q['fields'][field] is None or np.sign(q['fields'][field]-v['threshold'])*v['orientation']!=q['condition']for q in binary);coverage=sum(q['fields'][field] is not None for q in binary)/(2*n);near4=sum(q['fields'][field] is not None and abs(q['fields'][field]-4)<=.25 for q in critical);x=S['reference'][k][m];ck(near([err,coverage,near4],[x['errors'],x['coverage'],x['critical_near4']]))
    r[m]=err/(2*n)
   gate4=bool(r['r4']<=.25 and r['r2']-r['r4']>=.05 and r['r8']-r['r4']>=.05 and r['r4']-r['free']<=.025);ck(gate4==S['reference'][k]['PASS']);refs[k]=dict(BER=r,gate=gate4,critical_near4=near4)
  ck(all(q['gate']for q in refs.values())==S['reference_all_PASS']);res[split]=dict(groups=n,batteries=len(B),p_counts=dict(collections.Counter(q['p']for q in F if q['condition']==0)),errors=dict(zip(keys,(E.sum(0)*2).astype(int).tolist())),gain=float(gain.mean()),CI95=ci.tolist(),gate=gate,critical_MAE=crit,reference=refs,reference_all_gate=S['reference_all_PASS'])
 out.update(res,protocol_deviation='DEV all-p fit (p=1,2,3), not p3 held-out; no refit')
 return out
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('A');ap.add_argument('C');a=ap.parse_args()
 out=dict(A=audit_a(a.A),C=audit_c(a.C),assertions=N,scope='Static archive verification and independent score recomputation; no fit or engine invocation; B untouched.')
 (Path(__file__).parent/'A_C_AUDIT.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('PASS',N)
