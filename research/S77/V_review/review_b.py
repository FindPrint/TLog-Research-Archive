"""Independent schema decoder and ridge normal-equation checks; no campaign imports."""
import json,math,hashlib
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]/'b';load=lambda n:json.load(open(root/n)); P=load('protocol.json'); fit=load('fit.json'); D,R,H=[load(k+'.json') for k in ('DEV','REF','HELD')]; results=load('results.json'); predicted=load('predictions.json'); cf=load('continuous_fit.json');cp=load('continuous_predictions.json');cr=load('continuous_results.json')
checks=0
digest=lambda n:hashlib.sha256((root/n).read_bytes()).hexdigest()
assert fit['protocol_sha']==digest('protocol.json') and fit['script_sha']==digest('s77b.py') and fit['source_sha']==P['source_sha256']
assert cf['parent_fit_sha']==digest('fit.json') and cf['plan_sha']==digest('CONTINUOUS_AMENDMENT.json') and cf['script_sha']==digest('continuous.py')
def cmp(a,b,tol=2e-9):
 global checks
 aa=np.asarray(a);bb=np.asarray(b);assert aa.shape==bb.shape,(aa.shape,bb.shape)
 assert np.allclose(aa,bb,atol=tol,rtol=tol,equal_nan=True),(np.max(abs(aa-bb)),aa.shape);checks+=aa.size
def features(r,v,keys,spec):
 simple=dict(zip(['mean','std','median','mad','range','q10','q90','diff_std','lag1','diff_abs','net_change','half_level_shift','positive_fraction','finite_fraction'],v['simple']));fs=v['qualified']['fields'];out=[]
 for key in keys:
  typ,name,*tail=key.split(':')
  if typ=='S':
   x=r['intervention']['amp'] if name=='amplitude' else float(r['intervention']['direction']==int(name[-1])) if name.startswith('direction') else simple[name]
  elif typ=='PROBE':
   a=r['probeA'];b=r['probeRed' if name=='RED' else 'probeComp'];x=[a[0],a[1],a[1]-a[0],b[0],b[1],b[1]-b[0]][int(tail[0])]
  elif typ=='C8' and name=='input_pass':x=float(v['quality_pass'])
  else:
   f=fs[name];a=f['value']
   if typ=='RAW':
    vals=[a,float(a is None)] if f['kind']=='numeric' else [float(a==c) for c in spec['categories']]+[float(a is None)]
    x=vals[int(tail[0])]
   elif typ=='C7':
    pool=np.asarray(spec['refs'][tail[0]][name]); x=(sum(pool<a)+.5*sum(pool==a)+.5)/(len(pool)+1) if a is not None and len(pool) and r['quality']=='clean' else None
   else:
    i=int(tail[0]); statuses=['AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY','NON_ESTIMABLE','REFUSED_PREFLIGHT']
    if i<5:x=float(f['status']==statuses[i])
    elif i==9:x=float(f.get('support_qualification') in ['AVAILABLE_LOCAL_DESCRIPTIVE','AVAILABLE_POINT'])
    else:
     ks=f.get('known_support') or {}; options=[('n_used','n_observations','n_raw'),('vectors','n_vectors','n_embedded'),('m','m_embed'),('tau',)][i-5]
     x=next((ks[k] for k in options if k in ks and isinstance(ks[k],(int,float)) and np.isfinite(ks[k])),None)
  out.append(np.nan if x is None else x)
 return out
def transform(X,p):
 c,s,b=(np.array(p[k]) for k in ['center','scale','active']);return np.clip(np.where(np.isfinite(X),(X-c)/s,0.)*b,-12,12)
def cf_target(rows):return np.log(np.maximum([[v['endpoint_gain'] for v in r['oracle']] for r in rows],1e-8))
Y=np.array([r['targets'] for r in D]).reshape(len(D),-1); YH=np.array([r['targets'] for r in H]); CY=cf_target(D); CH=cf_target(H)
maxk=0.; nmodels=0
def model(f,X,Z,T):
 global maxk,nmodels
 ix=f['idx'];assert len(set(ix))==len(ix) and min(ix)>=0 and max(ix)<X.shape[1];w=np.array(f['weights']);a=X[:,ix]*w;b=Z[:,ix]*w;c=np.array(f['coef']);i=np.array(f['intercept']); residual=a@c+i-T
 err=np.max(abs((a-a.mean(0)).T@residual+8*c));maxk=max(maxk,float(err));cmp(residual.mean(0),np.zeros(T.shape[1]));cmp((a-a.mean(0)).T@residual+8*c,np.zeros_like(c));nmodels+=1
 return b@c+i
allpred={};xp={}
for wi,w in enumerate(P['windows']):
 k=str(w);f=fit['windows'][k]; keys=f['keys'];assert len(keys)==len(set(keys));spec=f['spec']; cats=sorted({r['views'][wi]['qualified']['fields']['SpectralRegime']['value'] for r in D if r['views'][wi]['qualified']['fields']['SpectralRegime']['value'] is not None});assert cats==spec['categories']
 for ph,phi in [('0',0.),('.8',.8)]:
  for n,pool in spec['refs'][ph].items():
   vals=sorted(r['views'][wi]['qualified']['fields'][n]['value'] for r in R if r['phi']==phi and r['views'][wi]['qualified']['fields'][n]['kind']=='numeric' and r['views'][wi]['qualified']['fields'][n]['value'] is not None);cmp(vals,pool)
 A=np.array([features(r,r['views'][wi],keys,spec) for r in D]);B=np.array([features(r,r['views'][wi],keys,spec) for r in H]);center=[];scale=[];active=[]
 for col in A.T:
  z=col[np.isfinite(col)]
  if z.size==0:center.append(0);scale.append(1);active.append(False);continue
  sd=z.std();m=max(1,abs(z).max());ok=sd>max(64*np.spacing(m),1e-10*m);center.append(np.median(z));scale.append(sd if ok else 1);active.append(ok)
 pp=f['pp'];cmp(center,pp['center']);cmp(scale,pp['scale']);assert active==pp['active'];X=transform(A,pp);Z=transform(B,pp)
 allpred[k]={};xp[k]={}
 # Independently recover index sets from serialized field names and legacy classes.
 raw=[i for i,x in enumerate(keys) if x.startswith('RAW:')]; si=[i for i,x in enumerate(keys) if x.startswith('S:')];rk=[i for i,x in enumerate(keys) if x.startswith('C7:')];qa=[i for i,x in enumerate(keys) if x.startswith('C8:')]
 blocks={}
 for i in raw:blocks.setdefault(keys[i].split(':')[1],[]).append(i)
 groups=[[n for n in blocks if D[0]['views'][wi]['qualified']['fields'][n]['class']==c] for c in ('C1','C2','C3','C4')]
 red=[i for i,x in enumerate(keys) if x.startswith('PROBE:RED:')];comp=[i for i,x in enumerate(keys) if x.startswith('PROBE:COMP:')]
 expected={m:(ix,[1.]*len(ix)) for m,ix in [('SIMPLE',si),('RAW29',si+raw),('C7',si+raw+rk),('C8',si+raw+qa),('H8',si+raw+rk+qa),('RED_PROBE',si+red),('COMP_PROBE',si+comp),('COMP_PROBE29',si+comp+raw),('RED_PROBE29',si+red+raw)]}
 for n,idx in blocks.items():expected['FIELD_'+n]=(si+idx,[1.]*(len(si)+len(idx)))
 for lab,g in zip((2,3,5,6),groups):
  ix=[i for n in g for i in blocks[n]];keep=si+ix;drop=si+[i for i in raw if i not in ix]
  expected['H7_CLASS_'+str(lab)]=(keep,[1.]*len(keep));expected['DROP'+str(lab)]=(drop,[1.]*len(drop))
 def weighted(gs):
  ix=si.copy();ww=[1.]*len(ix)
  for g in gs:
   zz=[j for n in g for j in blocks[n]];ix.extend(zz);ww.extend([math.sqrt(len(raw)/(len(gs)*len(zz)))]*len(zz))
  return ix,ww
 expected['H7_GROUP']=weighted(groups);rg=np.random.default_rng([7710219,w,91]);cuts=np.cumsum([len(x) for x in groups])[:-1]
 for j in range(16):expected[f'PSEUDO_{j:02}']=weighted(np.split(rg.permutation(list(blocks)),cuts))
 assert set(expected)==set(f['fits'])
 for m,fm in f['fits'].items():
  assert fm['idx']==expected[m][0];cmp(fm['weights'],expected[m][1])
  z=np.clip(model(fm,X,Z,Y),1e-6,1-1e-6).reshape(YH.shape);cmp(z,predicted[k][m]);allpred[k][m]=np.asarray(predicted[k][m]);e=(z-YH)**2;s=results['scores'][k][m];cmp(e.mean(0),s['brier_by_horizon_axis']);cmp(((z>=.5)!=YH).sum(0),s['errors_by_horizon_axis']);cmp(e.mean((0,2)),s['brier_by_horizon'])
 for m,fm in cf['windows'][k].items():
  assert fm['idx']==f['fits'][m]['idx'] and fm['weights']==f['fits'][m]['weights'];z=model(fm,X,Z,CY);cmp(z,cp[k][m]);xp[k][m]=np.asarray(cp[k][m]);cmp(((z-CH)**2).mean(0),cr['scores'][k][m]['mse']);cmp(abs(z-CH).mean(0),cr['scores'][k][m]['mae'])
cmp(YH.sum(0),results['truth_counts']);cmp(CH,cr['targets'])
def paired(v,seed):
 rng=np.random.default_rng(seed);n=len(v);boot=v[rng.integers(0,n,(4000,n))].mean(1);obs=v.mean();sign=rng.choice([-1,1],(19999,n));return obs,np.quantile(boot,[.025,.975]),(1+sum((v*sign).mean(1)>=obs))/20000
def compare_gates(gates,ds,seeds,threshold,extra=True):
 ps=[];out=[]
 for g,d,s in zip(gates,ds,seeds):
  gain,ci,p=paired(d,s);cmp(gain,g['gain']);cmp(ci,g['ci95']);cmp(p,g['p']);ps.append(p);out.append((gain,ci))
 prev=0;holm=np.zeros(len(ps))
 for rank,i in enumerate(np.argsort(ps)): prev=max(prev,min(1,(len(ps)-rank)*ps[i]));holm[i]=prev
 n=0
 for i,g in enumerate(gates):
  cmp(holm[i],g['holm_p']);ok=bool(out[i][0]>=threshold and out[i][1][0]>0 and holm[i]<=.05 and (i!=len(gates)-1 or extra));assert ok==g['pass'];n+=ok
 return n
q=allpred['128']; t=YH[:,1,:];loss={k:(v[:,1,:]-t)**2 for k,v in q.items()};d=[]
for a,b,axis in [('SIMPLE','RAW29',None),('DROP6','RAW29',5),('RAW29','H8',None),('RED_PROBE','COMP_PROBE',None),('COMP_PROBE','COMP_PROBE29',None)]:
 s=loss[a]-loss[b];d.append(s.mean(1) if axis is None else s[:,axis])
for k,v in loss.items():cmp(v.mean(),results['primary_means'][k]);cmp(v[:,5].mean(),results['primary_expansion'][k])
qual=np.array([r['views'][1]['quality_pass'] for r in H]);conf=np.abs(q['H8'][:,1,:]-.5).mean(1);sel=np.zeros(len(H),bool);sel[np.argsort(-conf,kind='stable')[:qual.sum()]]=True;v=loss['H8'].mean(1);d.append((np.where(sel,v,0)-np.where(qual,v,0))*len(H)/max(qual.sum(),1));err=((q['H8'][:,1,:]>=.5)!=t).mean(1)
g=results['gates'][-1];cmp(qual.mean(),g['coverage']);cmp(err[sel].mean(),g['risk_confidence']);cmp(err[qual].mean(),g['risk_metrology']);passmain=compare_gates(results['gates'],d,range(7710240,7710246),.01,qual.mean()>=.5 and err[qual].mean()<=err[sel].mean())
l={m:(z[:,1]-CH[:,1])**2 for m,z in xp['128'].items()};d=[l[a]-l[b] for a,b in [('SIMPLE','RAW29'),('DROP6','RAW29'),('RED_PROBE','COMP_PROBE')]];passcont=compare_gates(cr['gates'],d,range(7710280,7710283),.05)
# Verify oracle targets from all serialized twin trajectories; the held factorial atlas
# is a descriptive contrast conditional on field availability, not a causal guarantee.
for row in D+H:
 twin=np.asarray(row['twin']);amp=row['intervention']['amp']
 for j,h in enumerate(P['horizons']):
  a=twin[1,:h+1]-twin[0,:h+1];b=twin[2,:h+1]-twin[0,:h+1]
  rr=np.sqrt(np.sum(a[1:]**2,axis=1).mean());ss=np.sqrt(np.sum(b[1:]**2,axis=1).mean());ratio=ss/(2*rr) if rr>1e-12 else None
  mx=np.linalg.norm(twin[1,1:h+1],axis=1).max();cross=((twin[1,1:h+1,0]*twin[0,1:h+1,0]<0)&(abs(a[1:,0])>.2)).any()
  recovery=np.linalg.norm(a[-1])/amp;peak=np.abs(a[1:]).max(0)/amp
  cmp(row['targets'][j],[int(mx>1.8),int(ratio is not None and ratio<.8),int(cross),int(recovery<.25),int(peak.min()>.25),int(recovery>1.3)])
  o=row['oracle'][j];cmp(o['max_radius'],mx);cmp(o['endpoint_gain'],recovery);cmp(o['coord_peak_per_amp'],peak);cmp(o['rms'],rr);cmp(o['rms_double'],ss)
  assert o['threshold_crossing']==cross
  if ratio is None:assert o['dose_ratio'] is None
  else:cmp(o['dose_ratio'],ratio)
bits=np.array([r['bits'] for r in H]);atlas=load('factorial_interactions.json')
for row in atlas:
 wi=P['windows'].index(row['w']);plus=np.prod(2*bits[:,row['factors']]-1,axis=1)>0
 for name,a in row['fields'].items():
  fs=[r['views'][wi]['qualified']['fields'][name] for r in H];ok=np.array([f['value'] is not None for f in fs]);p=(ok&plus);m=(ok&~plus)
  cmp(a['available_plus'],p.sum());cmp(a['available_minus'],m.sum());cmp(a['availability_contrast'],ok[plus].mean()-ok[~plus].mean())
  if fs[0]['kind']=='numeric' and p.any() and m.any():
   val=np.array([f['value'] if f['value'] is not None else np.nan for f in fs]);cmp(a['available_numeric_contrast'],val[p].mean()-val[m].mean())
  else:assert a['available_numeric_contrast'] is None
out={'assertions':checks,'models':nmodels,'max_DEV_normal_equation_residual':maxk,'binary_gates_pass':passmain,'continuous_gates_pass':passcont,'DEV_target_counts':Y.reshape(len(D),3,6).sum(0).tolist(),'HELD_target_counts':YH.sum(0).tolist(),'scope':'Separate supplemental continuous fit. Primary h64 endpoint expansion has no DEV positives; binary discrimination nonestimable, despite numerical score. No HELD refit. Verifies serialized feature and fit behavior, not independent estimator implementation.'}
Path(__file__).with_name('audit_b.json').write_text(json.dumps(out,indent=2));print(out)
