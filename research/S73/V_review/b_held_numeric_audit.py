"""Independent final B archive audit. No import of study/engine, no pickle, no fitting."""
import ast,collections,csv,hashlib,io,itertools,json,math,statistics,sys,warnings,zipfile
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
N=0
def ck(x):
 global N
 assert x
 N+=1
def near(a,b):return np.allclose(a,b,rtol=1e-11,atol=1e-12,equal_nan=True)
def audit(p):
 z=zipfile.ZipFile(p);archive_path=Path(p);ck(z.testzip() is None);ck(len(z.namelist())==len(set(z.namelist())))
 mf=[n for n in z.namelist()if n.endswith('MANIFEST.sha256')];ck(len(mf)==1);base=mf[0][:-len('MANIFEST.sha256')]
 def get(k):return z.read(base+k)
 j=lambda k:json.loads(get(k))
 manifest={line.split()[1].removeprefix('./'):line.split()[0]for line in get('MANIFEST.sha256').decode().splitlines()}
 for f,h in manifest.items():ck(sha(get(f))==h)
 extra=[n for n in z.namelist()if not n.endswith('/') and n!=mf[0] and n.removeprefix(base)not in manifest]
 # engine constant only; parse literal registry using AST without executing source.
 fname='TLog_V3_2_5_Universel_Candidate.py';raw=get(fname)if base+fname in z.namelist()else (R/'root/kit'/fname).read_bytes()
 ck(sha(raw)=='e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc')
 reg=next(ast.literal_eval(v.value)for v in ast.parse(raw.decode()).body if isinstance(v,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='V25_BATTERY_CLASSES'for t in v.targets))
 F=[k for r in reg.values()for k in r];U=[k for k in F if k!='SpectralRegime'];ck(len(F)==29 and len(U)==28)
 seals={}
 for fn in ('FREEZE.sha256','FREEZE_R0.sha256','DEV_FIT.sha256','HELD.sha256'):
  if base+fn not in z.namelist():continue
  good=0;miss=[]
  for line in get(fn).decode().splitlines():
   h,n=line.split(maxsplit=1);n=n.removeprefix('./')
   if fn=='FREEZE_R0.sha256':n={'run.py':'run_R0.py','PROTOCOL.md':'PROTOCOL_R0.md'}.get(n,n)
   if n==fname:ck(sha(raw)==h);good+=1
   elif base+n in z.namelist():ck(sha(get(n))==h);good+=1
   # Public may omit private pickle; hash without unpickling if local frozen copy still exists.
   elif (R/'B'/n).is_file():ck(sha((R/'B'/n).read_bytes())==h);good+=1
   else:miss.append(n)
  seals[fn]=dict(verified=good,missing=miss)
 PAST=(64,128,256);FUT=(16,64,256);CH=('x1','x2','y2');counts={};data={}
 for split,nfam in [('DEV',6),('HELD',8)]:
  rows=[j(n.removeprefix(base))for n in sorted(z.namelist())if n.startswith(base+split+'/')and n.endswith('.json')]
  ck([(q['j'],q['i'])for q in rows]==[(f,g)for f in range(4)for g in range(nfam)])
  actual=collections.Counter();status=collections.Counter();avail=collections.Counter();nullstatus=collections.Counter();labels=collections.Counter()
  for q in rows:
   ck(q['split']==split);ck(len(q['y'])==512 and all(len(q['obs'][k])==512 for k in CH));ck(q['lab']['chaos']==q['j']//2 and q['lab']['complexity']==q['j']%2);ck(q['oracle']['D']==2*(1+q['j']%2))
   for h in FUT:ck(q['lab'][str(h)]==int(statistics.mean(q['y'][256:256+h])>0))
   labels.update(q['lab'])
   for bank in ('batteries','nulls'):
    expected={f'{n}/{c}'for n,c in itertools.product(PAST,CH)} if bank=='batteries' or split=='DEV'else {'128/x1'}
    ck(set(q[bank])==expected)
    for k,b in q[bank].items():
     ck(set(b['raw'])==set(b['qual'])==set(b['st'])==set(F));actual[bank]+=1
     for f in F:
      if bank=='batteries':status[(f,b['st'][f])]+=1
      else:nullstatus[(f,b['st'][f])]+=1
      avail[(bank,f)]+=b['qual'][f] is not None
      if f=='SpectralRegime':ck(b['qual'][f] is None)
      elif b['qual'][f] is not None:ck(np.isfinite(b['qual'][f]))
  counts[split]=dict(groups=len(rows),batteries=dict(actual),labels_positive=dict(labels),availability={k:{f:avail[k,f] for f in F}for k in ('batteries','nulls')},actual_status={f:{s:c for (ff,s),c in status.items()if f==ff}for f in F},null_status={f:{s:c for (ff,s),c in nullstatus.items()if f==ff}for f in F});data[split]=rows
 fit=j('DEV_FIT.json');digests=j('MODEL_DIGESTS.json');null=j('DEV_NULL.json')
 # Recompute DEV null calibration for all 9 channels x horizons, compare held 128/x1 q95 and counts.
 def vals(rows,k,bank):return np.array([[q[bank][k]['qual'][f] for f in U]for q in rows],float)
 def normfit(x):
  with warnings.catch_warnings():
   warnings.simplefilter('ignore');m=np.nanmedian(x,axis=0);m=np.where(np.isfinite(m),m,0);mad=np.nanmedian(abs(x-m),axis=0);sd=np.nanstd(x,axis=0)
  tol=1e-10*np.maximum(1,abs(m));s=np.where(mad>tol,mad,sd);g=np.isfinite(s)&(s>tol);return m,np.where(g,s,1),g
 def norm(x,f):
  m,s,g=f;v=np.isfinite(x)&g;return np.where(v,np.clip((np.where(v,x,m)-m)/s,-10,10),0),v
 for k,v in null.items():
  x=vals(data['DEV'],k,'nulls');ff=normfit(x);zz,mm=norm(x,ff)
  ck(all(near(a,b)for a,b in zip(ff,v['fit'])));ck(near(mm.sum(0),v['available']))
  for i,q in enumerate(v['q95']):
   r=float(np.quantile(abs(zz[mm[:,i],i]),.95))if sum(mm[:,i])>=8 else None;ck(q==r if q is None or r is None else near(q,r))
 q=null['128/x1'];zz,mm=norm(vals(data['HELD'],'128/x1','nulls'),tuple(np.array(v)for v in q['fit']));nullrep=[]
 for i,f in enumerate(U):
  q95=q['q95'][i];r=dict(field=f,dev_available=q['available'][i],held_available=int(sum(mm[:,i])),q95=q95,exceeds=int(sum(abs(zz[mm[:,i],i])>q95))if q95 is not None else None);nullrep.append(r)
 ck(nullrep==j('NULL_TEST.json'))
 # frozen prediction scores independently computed, all individual/class/family/typed/aux cells.
 scores=j('scores.json');pred=j('predictions.json');ck(len(scores)==len(pred)==len(digests)==fit['models']);stats={};all_keys=set()
 family_stats=collections.defaultdict(collections.Counter)
 for q in scores:
  key='/'.join(map(str,(q['n'],q['plan'],q['lab'],q['name'],q['seed'])));ck(key not in all_keys);all_keys.add(key);y=np.array([r['lab'][q['lab']]for r in data['HELD']]);ck(q['positive']==int(sum(y)) and q['total']==len(y))
  p=pred[key];th=digests[key]['threshold']
  if th is None:ck(q['status']=='NO_DEV_CLASSES' and p==[None]*len(y));continue
  pp=np.asarray(p,float);ck(np.isfinite(pp).all()and ((pp>=0)&(pp<=1)).all());err=(pp>=.5)!=y;sel=abs(pp-.5)>=th
  brier=float(np.mean((pp-y)**2));nll=float(-np.mean(y*np.log(np.clip(pp,1e-12,1))+(1-y)*np.log(np.clip(1-pp,1e-12,1))))
  ck(near([brier,int(sum(err)),nll,sel.mean()],[q['brier'],q['errors'],q['nll'],q['coverage']]));ck(near(err[sel].mean(),q['risk'])if sel.any()else q['risk']is None)
  stats[key]=brier
  # all variants evaluated, category-aware aggregate (not a statistical replication)
  name=q['name'];tag='base' if name in ('simple','raw29','null29')else ('individual' if name.removeprefix('add_').removeprefix('remove_') in F else 'group')
  family_stats[tag]['validated_cells']+=1
  family_stats[tag]['auxiliary' if q['lab'] in ('chaos','complexity')else 'prospective']+=1
 ck(set(all_keys)==set(pred)==set(digests))
 # Cross-check derived CSVs and auxiliary means from independently verified score cells.
 def calc(n,plan,lab,name,method):
  seeds=(-1,)if method=='L2'else (0,1,2)
  return float(np.mean([stats[f'{n}/{plan}/{lab}/{name}/{seed}']for seed in seeds]))
 aux={}
 for lab,plan in itertools.product(('chaos','complexity'),('red','comp')):
  aux[lab+'/'+plan]={name:{method:calc(128,plan,lab,name,method)for method in ('L2','ET')}for name in ('simple','raw29','null29','add_C3','add_C4','add_C4star','add_C5star')}
 table_counts={}
 for row in csv.DictReader(io.StringIO(get('INDIVIDUAL_29.csv').decode())):
  n,lab,plan,name=(row[k]for k in ('n','lab','plan','field'))
  for side in ('add','remove'):ck(near(float(row['L2_'+side]),calc(n,plan,lab,side+'_'+name,'L2')))
  table_counts['individual']=table_counts.get('individual',0)+1
 for row in csv.DictReader(io.StringIO(get('FAMILIES.csv').decode())):
  n,lab,plan,name=(row[k]for k in ('n','lab','plan','family'))
  for side,method in itertools.product(('add','remove'),('L2','ET')):ck(near(float(row[method+'_'+side]),calc(n,plan,lab,side+'_'+name,method)))
  table_counts['families']=table_counts.get('families',0)+1
 for row in csv.DictReader(io.StringIO(get('ORIENTATIONS.csv').decode())):
  n,lab=row['n'],row['future_or_aux'];y=np.asarray([q['lab'][lab]for q in data['HELD']]);pv=np.mean([q['lab'][lab]for q in data['DEV']]);ck(int(row['held_positive'])==sum(y)and int(row['held_total'])==len(y));ck(near(float(row['dev_prevalence']),pv));ck(near(float(row['constant_brier']),np.mean((pv-y)**2)))
  for plan,method,name in itertools.product(('red','comp'),('L2','ET'),('simple','raw29','null29')):
   key=f'{plan}/'+('L2_logistic' if method=='L2'else 'ET')+'_'+name;key=key.replace('/','_');ck(near(float(row[key]),calc(n,plan,lab,name,method)))
  table_counts['orientations']=table_counts.get('orientations',0)+1
 for row in csv.DictReader(io.StringIO(get('AVAILABILITY.csv').decode())):
  n,c,f=(row[k]for k in ('n','channel','field'));br=[q['batteries'][f'{n}/{c}']for q in data['HELD']];ck(int(row['total'])==len(br));ck(int(row['raw_available'])==sum(q['raw'][f]is not None for q in br));ck(int(row['numeric_qualified'])==sum(q['qual'][f]is not None for q in br));table_counts['availability']=table_counts.get('availability',0)+1
 # Paired 9-grid contrast, same 32 group indices, three ET seeds averaged BEFORE bootstrap.
 gates=[];rng=np.random.default_rng(739900)
 for left,right in [('red/simple','comp/simple'),('comp/simple','comp/raw29')]:
  p1,m1=left.split('/');p2,m2=right.split('/')
  for model,seeds in [('Ridge',[-1]),('ET',[0,1,2])]:
   ds=[]
   for n,h in itertools.product(PAST,FUT):
    y=np.array([r['lab'][str(h)]for r in data['HELD']]);a=[pred[f'{n}/{p1}/{h}/{m1}/{s}']for s in seeds];b=[pred[f'{n}/{p2}/{h}/{m2}/{s}']for s in seeds]
    if any(v[0]is None for v in a+b):continue
    ds.append(np.mean([(np.asarray(x)-y)**2-(np.asarray(v)-y)**2 for x,v in zip(a,b)],axis=0))
   if len(ds)!=9:gates.append(dict(left=left,right=right,model=model,orientations=len(ds),status='NO_ALL_ORIENTATIONS',p=1.));continue
   d=np.mean(ds,axis=0);ci=np.quantile(d[rng.integers(len(d),size=(5000,len(d)))].mean(1),[.025,.975]);n=int(sum(d!=0));wins=int(sum(d>0));p=math.fsum(math.comb(n,k)/2**n for k in range(wins,n+1))if n else 1.
   gates.append(dict(left=left,right=right,model=model,orientations=9,gain=float(d.mean()),ci=ci.tolist(),p=p,status='AVAILABLE',wins=wins,nonzero=n))
 hi=0
 for i,g in enumerate(sorted(gates,key=lambda g:g['p'])):
  hi=max(hi,min(1,g['p']*(len(gates)-i)));g['holm']=hi;g['pass']=g.get('gain',0)>=.01 and g.get('ci',[-1])[0]>0 and hi<=.05
 for a,b in zip(gates,j('gates.json')):
  ck(all(a[k]==b[k]if isinstance(a[k],str)or k=='pass' else near(a[k],b[k])for k in ('left','right','model','orientations','status','p','holm','pass')))
  if a['status']=='AVAILABLE':ck(near(a['gain'],b['gain'])and near(a['ci'],b['ci']))
 # independent reference transforms: each dimension estimator separately, reconstruct exact count.
 dim=j('DIMENSION.json')
 for r in dim:
  n,c,k=r['n'],r['c'],r['k'];x=np.asarray([q['batteries'][f'{n}/{c}']['qual'][k]for q in data['HELD']if q['batteries'][f'{n}/{c}']['qual'][k]is not None],float);v=(r['scale_d']*x-r['scale_ref']*r['ref'])*math.log(r['scale_n']*n)
  ck(r['w']==n-1 and r['available']==len(x) and (r['positive'],r['negative'],r['zero'])==(int(sum(v>0)),int(sum(v<0)),int(sum(v==0))))
  ck(near(np.median(v),r['median'])if len(v)else r['median']is None)
 ck(len(dim)==3*3*2*3*9)
 return dict(archive_sha256=sha(archive_path.read_bytes()),crc=True,manifest_entries=len(manifest),unmanifested=extra,seals=seals,counts=counts,models=fit['models'],validated_score_cells=len(stats),score_categories=family_stats,gates=gates,null_test=nullrep,dimension_rows=len(dim),auxiliary_Brier=aux,verified_table_rows=table_counts,null_exceedance_total=sum(row['exceeds']or 0 for row in nullrep),null_eligible_cells=sum(row['held_available'] for row in nullrep if row['q95']is not None),assertions=N,scope='No engine or pickle loaded, no fit; archive label/index/field status, calibrations, model prediction aggregation, gates and algebraic dimensions independently verified.',caveats=['R1 changed only permutation order declaration before HELD; R0 raw/qualified equalities verified in B_R1_AUDIT.json. Permutation is IID-order conditional witness, not universal stationarity or 5% FPR calibration. MaxLyapunov numerics not physical truth.','Ridge label means L2 logistic; ET three seeds averaged within groups, not independent replicates. No FPR/coverage primary gate; DEV80 threshold from same DEV fit, descriptive. 32 groups only; nine orientations same groups.','Tore analytical dimension 2/4 not scalar projected dimension; cat/rotation labels generator-specific; finite grid not asymptotic chaos. C4star=MaxLyapunov, C5star=rest C4, unlike A H5; no common regime validation.'])
if __name__=='__main__':
 r=audit(sys.argv[1]);(Path(__file__).parent/'B_HELD_AUDIT.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print('PASS',N)
