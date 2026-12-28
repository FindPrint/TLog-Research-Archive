"""Independent A feature decoder, DEV optimality, HELD prediction and gate checks."""
import json,math,hashlib
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]/'a'; load=lambda n:json.load(open(root/n));P=load('protocol.json');F=load('fit.json');D,R,H=[load(k+'.json') for k in ('DEV','REF','HELD')]; pred=load('predictions.json'); result=load('results.json') if (root/'results.json').exists() else None
checks=0
for mf in ('PRE_DEV.sha256','FIT_FROZEN.sha256'):
 for line in (root/mf).read_text().splitlines():
  h,name=line.split(maxsplit=1)
  if name=='monolith.py' and not (root/name).exists():assert h==P['source_sha256'];continue
  assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h,(mf,name)
def eq(a,b,tol=2e-9):
 global checks
 a=np.array(a);b=np.array(b);assert a.shape==b.shape;assert np.allclose(a,b,atol=tol,rtol=tol,equal_nan=True),(np.max(abs(a-b)),a.shape);checks+=a.size
BASE=['control_mean','control_std','control_range','control_lag1','response_mean','response_std','response_range','response_abs_mean','response_rms','response_first_rms','response_last_rms','response_end_abs','response_delta_abs','response_lag1','declared_challenge','noise_sd','direction_cos','direction_sin','amplitude','sensor_cos','sensor_sin']
DIRECT=['true_prior_distance0','true_prior_end','true_prior_peak','true_prior_return_fraction','true_prior_expand_fraction','true_prior_escape_fraction']
def feature(g,v,w,keys,spec):
 cell=g['views'][v]['windows'][w]; fs=cell['qualified']['fields']; out=[]; simple=dict(zip(BASE,cell['simple']));direct=dict(zip(DIRECT,cell['direct']))
 for key in keys:
  if key in simple: x=simple[key]
  elif key in direct:x=direct[key]
  else:
   name,typ,*rest=key.split(':');f=fs[name];a=f['value'];pool=np.asarray(spec['null_ranks'][name]);cats=spec['categories'][name];num=isinstance(a,(int,float)) and np.isfinite(a)
   if typ=='raw':x=a if num else None
   elif typ=='missing':x=float(a is None)
   elif typ=='unknown':x=float(a is not None and a not in cats)
   elif typ=='category':x=float(a==':'.join(rest))
   elif typ=='null_rank':x=(sum(pool<a)+.5*sum(pool==a)+.5)/(len(pool)+1) if len(pool) and num else None
   elif typ=='rank_missing':x=float(not (len(pool) and num))
   elif typ=='status':x=float(f['status']==rest[0])
   elif typ=='numeric_support_count':x=sum(isinstance(z,(int,float)) and np.isfinite(z) for z in (f.get('known_support') or {}).values())
   elif typ=='not_physical':x=float(f.get('physical_qualification')=='NOT_ESTABLISHED')
   else:raise ValueError(key)
  out.append(np.nan if x is None else x)
 return out
Y=np.array([g['targets'] for g in D]).reshape(len(D),-1);T=np.array([g['targets'] for g in H]);maxres=0.;models=0;loss={}
for v,windows in F.items():
 loss[v]={}
 for w,ff in windows.items():
  s=ff['spec'];loss[v][w]={}
  for name,pool in s['null_ranks'].items():
   rows=lambda bank:[r['views'][v]['windows'][w]['qualified']['fields'][name]['value'] for r in bank]
   eq(sorted(x for x in rows(R) if isinstance(x,(float,int)) and np.isfinite(x)),pool)
   assert sorted(set(x for x in rows(D) if isinstance(x,str)))==s['categories'][name]
  # Check the exact model schema independently from DEV field registry and typed categories.
  allfields=D[0]['views'][v]['windows'][w]['qualified']['fields']
  # H8's declared ordering is recovered from its first field occurrences, then checked against all model schemas.
  names=list(dict.fromkeys(k.split(':')[0] for k in ff['models']['H8']['keys'] if ':' in k))
  assert set(names)==set(allfields) and len(names)==29
  raw={};rank={};meta={}
  for n in names:
   cats=s['categories'][n]
   raw[n]=[f'{n}:category:{c}' for c in cats]+[f'{n}:missing',f'{n}:unknown'] if cats or allfields[n]['kind']=='categorical' else [f'{n}:raw',f'{n}:missing']
   rank[n]=[f'{n}:null_rank',f'{n}:rank_missing']
   meta[n]=[f'{n}:status:{k}' for k in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY','NON_ESTIMABLE','REFUSED_PREFLIGHT')]+[f'{n}:numeric_support_count',f'{n}:not_physical']
  groups={f'C{k}':[n for n in names if allfields[n]['class']==f'C{j}'] for k,j in [(2,1),(3,2),(5,3),(6,4)]}
  expected={}
  def add(m,ns=(),r=False,q=False,b=False,weighted=False):
   kk=BASE+DIRECT if b else BASE.copy();ww=[1.]*len(kk)
   for n in ns:
    ext=raw[n]+(rank[n] if r else [])+(meta[n] if q else [])
    kk+=ext;wgt=1/math.sqrt(next(len(g) for g in groups.values() if n in g)) if weighted else 1.
    ww.extend([wgt]*len(ext))
   expected[m]=(kk,ww)
  add('SIMPLE');add('DIRECT',b=True);add('RAW29',names);add('H7',names,weighted=True);add('H8',names,r=True,q=True);add('C7',names,r=True)
  for c,g in groups.items():add(c,g);add('DROP'+c,[n for n in names if n not in g])
  add('C6_RANK',groups['C6'],r=True)
  for n in names:add('ONE_'+n,[n])
  assert set(expected)==set(ff['models'])
  for mode,f in ff['models'].items():
   keys=f['keys'];assert keys==expected[mode][0] and len(keys)==len(set(keys));eq(f['weights'],expected[mode][1]);A=np.array([feature(g,v,w,keys,s) for g in D]);B=np.array([feature(g,v,w,keys,s) for g in H]);median=np.array([np.median(col[np.isfinite(col)]) if np.isfinite(col).any() else 0 for col in A.T]);fill=np.where(np.isfinite(A),A,median);sd=fill.std(0);active=sd>1e-10*np.maximum(1,abs(fill).max(0));scale=np.where(active,sd,1)
   eq(median,f['median']);eq(scale,f['scale']);assert active.tolist()==f['active'];weights=np.array(f['weights'])[active]
   norm=lambda x:np.clip((np.where(np.isfinite(x),x,median)-median)/scale,-12,12)[:,active]*weights
   X,Z=norm(A),norm(B);coef=np.array(f['coef']);bias=np.array(f['bias']);res=X@coef+bias-Y;normal=(X-X.mean(0)).T@res+8*coef;maxres=max(maxres,float(np.max(abs(normal),initial=0)));eq(normal,np.zeros_like(coef));eq(res.mean(0),np.zeros(Y.shape[1]));models+=1
   vals=np.clip(Z@coef+bias,0,1).reshape(T.shape);eq(vals,pred[v][w][mode]);p=np.array(pred[v][w][mode]);err=(p-T)**2;loss[v][w][mode]=err
   if result is not None:
    r=result['scores'][v][w][mode];eq(err.mean(0),r['Brier']);eq(err.mean((0,2)),r['joint']);eq(((p>=.5)!=T).mean(0),r['error'])
w='96';k=P['horizons'].index(64);L=loss;d=[L['duplicate'][w]['SIMPLE'][:,k].mean(1)-L['controlled'][w]['SIMPLE'][:,k].mean(1),L['controlled'][w]['SIMPLE'][:,k].mean(1)-L['controlled'][w]['RAW29'][:,k].mean(1),L['controlled'][w]['DROPC6'][:,k,2]-L['controlled'][w]['RAW29'][:,k,2],L['controlled'][w]['C6'][:,k,2]-L['controlled'][w]['C6_RANK'][:,k,2]]
pp=np.stack([np.array(pred[v][w]['H8'])[:,k,:] for v in ['controlled','mismatch']],1);ls=((pp-T[:,None,k,:])**2).mean(2);err=(pp>=.5)!=T[:,None,k,:];conf=abs(pp-.5).mean(2);qual=np.array([[-g['views'][v]['declared_challenge'] for v in ['controlled','mismatch']] for g in H])
def mask(a):
 m=np.zeros(a.size,bool);m[np.argsort(-a.flatten(),kind='stable')[:len(H)]]=True;return m.reshape(a.shape)
cm,qm=mask(conf),mask(qual)
if result is not None:assert cm.tolist()==result['selective_masks']['confidence'] and qm.tolist()==result['selective_masks']['metrology']
d.append((ls*cm).sum(1)-(ls*qm).sum(1))
if result is not None:eq(err[cm].mean(),result['gates'][-1]['risk_confidence']);eq(err[qm].mean(),result['gates'][-1]['risk_metrology'])
ps=[];gs=[];ci=[]
for i,dd in enumerate(d):
 rng=np.random.default_rng([7710199,i]);boot=dd[rng.integers(0,len(dd),(4000,len(dd)))].mean(1);perm=(dd*np.where(rng.integers(0,2,(19999,len(dd)))==0,-1,1)).mean(1);obs=dd.mean();p=(1+sum(perm>=obs))/20000;c=np.quantile(boot,[.025,.975]);ps.append(p);gs.append(obs);ci.append(c)
 if result is not None:
  g=result['gates'][i];eq(g['gain'],obs);eq(g['ci95'],c);eq(g['p'],p)
adj=np.zeros(5);prev=0.
for r,i in enumerate(np.argsort(ps)):prev=max(prev,min(1,ps[i]*(5-r)));adj[i]=prev
ng=0
details=[]
for i in range(5):
 ok=bool(gs[i]>=.01 and ci[i][0]>0 and adj[i]<=.05 and (i!=4 or err[qm].mean()<=err[cm].mean()));ng+=ok;details.append(dict(gain=float(gs[i]),ci95=ci[i].tolist(),p=float(ps[i]),holm_p=float(adj[i]),passed=ok))
 if result is not None:
  g=result['gates'][i];eq(adj[i],g['holm_p']);assert ok==g['pass']
if result is not None:eq(T.sum(0),result['target_counts'])
# Independent future labels from serialized distances/radii (no re-fitting).
for r in H+D:
 dy=np.asarray(r['future_distance']);ny=np.asarray(r['future_radius']); t=[[int((ny[:h+1]>1.25).any()),int(dy[h]<=.5*dy[0]),int(dy[h]>=2*dy[0])] for h in P['horizons']];eq(t,r['targets'])
# R1 changes only the descriptive family MaxLyapunov lookup (loop variable w shadowed).
old=(root/'s77a.py').read_text();new=(root/'s77a_R1_reporting.py').read_text()
before='["windows"][w]["qualified"]["fields"]["MaxLyapunov"]'
after='["windows"]["96"]["qualified"]["fields"]["MaxLyapunov"]'
assert old.count(before)==1 and old.replace(before,after)==new
assert 'KeyError: 192' in ((root/'held.log') if (root/'held.log').exists() else (root/'R0_held_public_redacted.log')).read_text()
for line in (root/'R0_HELD_PREDICTIONS.sha256').read_text().splitlines():
 h,name=line.split(maxsplit=1); assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h
if result is not None:
 for fam in P['families']:
  ix=[i for i,g in enumerate(H) if g['family']==fam];q=result['family_counts'][fam]
  eq(q['n'],len(ix));eq(q['targets'],[T[ix].sum(0).tolist()]);assert q['asymptotic_exponent']==[H[i]['asymptotic_exponent'] for i in ix]
  for v in P['views']:
   z=[H[i]['views'][v]['windows']['96']['qualified']['fields']['MaxLyapunov']['value'] for i in ix];eq(q[v]['n_available'],sum(isinstance(a,(int,float)) for a in z));eq(q[v]['positive'],sum(isinstance(a,(int,float)) and a>0 for a in z))
 for i,h in enumerate(P['horizons']):
  z=np.array([g['future_tangent_log'][i] for g in H]);a=T[:,i,2];q=result['tangent_conflicts'][i];eq(q['h'],h);eq(q['tangent_positive'],(z>0).sum());eq(q['finite_expansion'],a.sum());eq(q['tangent_log2_vs_finite_disagrees'],((z>=math.log(2))!=a).sum())
 for v in P['views']:
  for w in map(str,P['windows']):
   for n,q in result['status'][v][w].items():
    st=[g['views'][v]['windows'][w]['qualified']['fields'][n]['status'] for g in H]
    assert set(q)==set(st)
    for k,count in q.items():eq(count,st.count(k))
out={'assertions':checks,'models':models,'DEV_max_normal_equation_residual':maxres,'gates_pass':ng,'gates':details,'serialized_report_checked':result is not None,'R1_reporting_only_exact_line_change':True,'R0_predictions_and_bank_hashes_verified':True,'DEV_target_counts':Y.reshape(len(D),3,3).sum(0).tolist(),'HELD_target_counts':T.sum(0).tolist(),'scope':'Finite escape, return and paired expansion operational outcomes; not chaos or universal regimes. h16 DEV escape absent, h64 rare. C8 batch equal coverage masks not prospective threshold. No HELD refit.'}
Path(__file__).with_name('audit_a.json').write_text(json.dumps(out,indent=2));print(out)
