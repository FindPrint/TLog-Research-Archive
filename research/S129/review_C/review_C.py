"""Independent S129-C R0/R1 code/evidence audit; no imports from original experiment."""
import json,math,hashlib,collections,itertools,zipfile
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]/'C';P=ROOT/'public';C=collections.Counter()
def ck(k,b):
 if not bool(b):raise AssertionError(k)
 C[k]+=1
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text())
MECH=('ROT','EXP','IID');VIEWS=('FIRST','MIX_LO','MIX_HI','MIX_HI_DECIM','MIX_HI_PERM','MIX_HI_SHORT');SPLITS=('DEV','CAL','HELD_KNOWN','HELD_NEW')
def split(g):return 'DEV' if g<12 else 'CAL' if g<20 else 'HELD_KNOWN' if g<26 else 'HELD_NEW'
def num(v):return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)
def sign(a,b):
 if isinstance(a,str) or isinstance(b,str):return 'CATEGORY_SAME' if a==b else ('CATEGORY_CHANGED' if isinstance(a,str) and isinstance(b,str) else 'UNAVAILABLE')
 if not num(a) or not num(b):return 'UNAVAILABLE'
 d=b-a;t=32*math.ulp(max(abs(a),abs(b)));return 'UP' if d>t else 'DOWN' if d<-t else 'UNRESOLVED'
def factor(n):
 r=[];d=2
 while d*d<=n:
  while n%d==0:r.append(d);n//=d
  d=3 if d==2 else d+2
 if n>1:r.append(n)
 return r
def order2(p):
 ck('prime_modulus',factor(p)==[p]);fac=factor(p-1);n=p-1
 for d in sorted(set(fac)):
  while n%d==0 and pow(2,n//d,p)==1:n//=d
 ck('order_definition',pow(2,n,p)==1 and all(pow(2,n//d,p)!=1 for d in set(factor(n))))
 return n,fac
def run(tag,path,p,seed,bseed):
 ev=path/'evidence';rows=load(ev/'measurements.json');geo=load(ev/'geometry.json');pair=load(ev/'pairs.json');pred=load(ev/'predictions.json');r=load(ev/'results.json');reg=load(ev/'registry.json');names=sorted(reg)
 od,fac=order2(p)
 ck('order_expected',od==(31 if tag=='R0' else p-1))
 ck('no_small_cycle',all(pow(2,j,p)!=1 for j in range(1,257))==(tag=='R1'))
 ck('size',len(rows)==96 and len(geo)==64 and len(pair)==544 and len(pred)==96 and len(names)==29)
 for mm in ('PROTOCOL.sha256','RUN.sha256'):
  line=(path/mm).read_text().strip();h,fn=line.split(maxsplit=1);f=path/Path(fn).name;ck('source_seal',sha(f)==h)
 raw={};alias_count=0;over=collections.Counter();dims=collections.defaultdict(list);periods=[];dex=[]
 for g in range(32):
  rng=np.random.default_rng(seed+g);init=rng.integers(0,p,8,dtype=np.int64);inc=rng.integers(p//20,p//4,8,dtype=np.int64);times=np.arange(256,dtype=np.int64)
  lo,hi=((1,5),(3,7))[g%2] if g>=26 else ((2,6),(4,8))[g%2]
  rot=(init+times[:,None]*inc)%p
  # Direct modular exponent using closed form, independent of repeated doubling loop.
  exp=np.array([((init*pow(2,j,p))%p) for j in range(256)],dtype=np.int64)
  iq=rng.integers(0,p,(256,8),dtype=np.int64);iq[0]=init
  snaps=rng.integers(0,p,(128,8),dtype=np.int64)
  perms={m:rng.permutation(128) for m in MECH}
  uniq=len(np.unique(exp,axis=0));periods.append(uniq);ck('observed_EXP_period',uniq==(31 if tag=='R0' else 256))
  for j,d in enumerate((lo,hi)):
   q=geo[2*g+j];ang=2*np.pi*snaps[:,:d]/p;xyz=np.column_stack((np.cos(ang),np.sin(ang)))
   rk=np.linalg.matrix_rank(xyz-xyz.mean(axis=0));ck('snapshot_geometry',q['D']==d and q['group']==g and q['split']==split(g) and q['ambient']==2*d and q['rank']==rk==2*d and q['rank_div2']==d)
   for k in ('TwoNN','LevinaBickel'):dims[k].append(q[k])
  for j,(mech,a) in enumerate(zip(MECH,(rot,exp,iq))):
   row=rows[g*3+j];ck('group_split',row['group']==g and row['split']==split(g) and row['lo']==lo and row['hi']==hi and row['mech']==mech)
   c=np.cos(2*np.pi*a/p);x=c[:,:lo].sum(axis=1)/np.sqrt(lo);y=c[:,:hi].sum(axis=1)/np.sqrt(hi)
   first0=np.cos(2*np.pi*a[:,:lo]/p)[:,0];first1=np.cos(2*np.pi*a[:,:hi]/p)[:,0]
   ck('first_identifiability_alias',np.array_equal(first0,first1));alias_count+=1
   v=(c[:128,0],x[:128],y[:128],y[::2],y[:128][perms[mech]],y[:64]);raw[g,mech]=v
   ck('permutation_exact_multiset',np.array_equal(np.sort(v[2]),np.sort(v[4])))
   ck('short_prefix_exact',np.array_equal(v[2][:64],v[5]))
   # Privileged classifier: independent modular residual check.
   ad=a[:128,:hi];dif=np.diff(ad,axis=0);z1=(dif-dif[0])%p;z2=(ad[1:]-2*ad[:-1])%p
   tr=float(np.max(np.minimum(z1,p-z1))/p);ex=float(np.max(np.minimum(z2,p-z2))/p)
   ck('angular_residual',row['angular']['translation_error']==tr and row['angular']['doubling_error']==ex and row['angular']['pred']==mech)
   for n,x0 in zip(VIEWS,v):
    q=row['views'][n];ck('raw_sha',q['sha']==hashlib.sha256(x0.tobytes()).hexdigest() and q['n']==len(x0));ck('registry_29',set(q['fields'])==set(names))
    for f,w in q['fields'].items():
     ck('availability_preserved',(w['status']=='NON_ESTIMABLE')==(w['value'] is None))
     eq=w.get('embedding_dimension_check')
     if isinstance(eq,dict) and f in ('TwoNN','LevinaBickel') and num(w['value']):
      ck('embedding_bound_not_clipped',eq['ambient_dimension']==6 and not eq['value_clipped'] and not eq['historical_status_changed'] and eq['physical_qualification']=='NOT_ESTABLISHED')
      if w['value']>6:
       ck('overshoot_named',eq['numerical_bound_conflict'] and math.isclose(eq['excess'],w['value']-6,abs_tol=1e-12));over[f+'_'+n]+=1
      else:ck('no_false_overshoot',not eq['numerical_bound_conflict'])
    f=q['fields'];ck('DFA_Hurst_dependency',math.isclose(f['DFA_Dim']['value']+f['Hurst']['value'],2,abs_tol=1e-12))
    ck('spectral_dependency',math.isclose(f['SpectralDimensionBruteInfo']['value'],(5-f['SpectralBeta']['value'])/2,abs_tol=1e-12))
  # Verify no source split overlaps with a different grouping unit; each group has 3 paired worlds.
 ck('alias_aggregate',alias_count==r['gates']['G1_first_alias_pairs']==96)
 ck('rank_gate',r['gates']['G2_rank_correct']==64 and r['gates']['G3_angular_correct']==96)
 for k,v in dims.items():ck('geometry_gate',sum(v[j+1]>v[j] for j in range(0,64,2))==r['gates']['G4_ordered'][k])
 subs={s:np.array([i for i,q in enumerate(rows) if q['split']==s]) for s in SPLITS};subs['HELD']=np.r_[subs['HELD_KNOWN'],subs['HELD_NEW']]
 ck('no_group_overlap',len(set(rows[i]['group'] for i in subs['DEV']) & set(rows[i]['group'] for i in np.r_[subs['CAL'],subs['HELD']]))==0 and len(set(rows[i]['group'] for i in subs['CAL']) & set(rows[i]['group'] for i in subs['HELD']))==0)
 y=np.array([MECH.index(q['mech']) for q in rows]);losses={}
 for nm,o in pred.items():
  pr=np.array(o['p']);ck('simplex',pr.shape==(96,3) and np.allclose(pr.sum(axis=1),1) and np.all(pr>=0))
  loss=np.mean((pr-np.eye(3)[y])**2,axis=1);losses[nm]=loss
  ck('per_row_brier',np.allclose(loss,o['loss'],rtol=1e-13,atol=1e-13))
  for s,ids in subs.items():
   v=o['scores'][s];ck('score',v['n']==len(ids) and math.isclose(v['Brier'],np.mean(loss[ids]),abs_tol=1e-12) and math.isclose(v['accuracy'],np.mean(pr[ids].argmax(axis=1)==y[ids])))
 rng=np.random.default_rng(bseed);boots=rng.integers(0,12,(4000,12))
 for m in ('LR','ET'):
  sel=min((nm for nm in pred if nm.startswith(m+'_FAM_')),key=lambda q:(pred[q]['scores']['CAL']['Brier'],q))
  ck('selection_CAL_only',r['bootstrap'][sel]['selected_on_CAL'])
  for nm in (m+'_ALL29',sel,m+'_SIGN'):
   o=r['bootstrap'][nm];ref=m+('_BASE_FIRST' if nm.endswith('_SIGN') else '_BASE')
   d=losses[ref]-losses[nm];per=d[60:].reshape(12,3).mean(axis=1);ci=np.quantile(per[boots].mean(axis=1),[.025,.975])
   ck('bootstrap',ref==o['ref'] and np.allclose(per,o['per_group']) and np.isclose(per.mean(),o['gain']) and np.allclose(ci,o['CI95']))
   if not nm.endswith('_SIGN'):ck('G5',r['gates']['G5_positive_CI'][nm]==bool(ci[0]>0))
 # Recompute signs and map pair ledger to exact source measurements; per-contrast null max CAL.
 by={(q['group'],q['mech']):q for q in rows};cal=[];counts=collections.defaultdict(collections.Counter)
 for o in pair:
  g,mech,k=o['group'],o['mech'],o['contrast'];base=by[g,mech]
  aa,bb,other={'D':('MIX_LO','MIX_HI',mech),'PROJECTION':('FIRST','MIX_HI',mech),'CADENCE':('MIX_HI','MIX_HI_DECIM',mech),'PERM':('MIX_HI','MIX_HI_PERM',mech),'N':('MIX_HI','MIX_HI_SHORT',mech),'EXP_V_ROT':('MIX_HI','MIX_HI','EXP'),'IID_V_ROT':('MIX_HI','MIX_HI','IID')}[k]
  if k=='PERM' and o['split']=='CAL' and mech=='IID':cal.append(o)
  for f,v in o['fields'].items():
   a=base['views'][aa]['fields'][f]['value'];b=by[g,other]['views'][bb]['fields'][f]['value'];s=sign(a,b)
   ck('signed_ledger',v['a']==a and v['b']==b and v['sign']==s)
   counts[k,o['split'],mech,f][s]+=1
 for (k,sp,mech,f),cs in counts.items():
  o=r['contrasts'][k][sp][mech][f];ck('signed_summary',all(o[q]==cs[q] for q in o))
 ck('null_CAL_groups',len(cal)==8 and len(set(x['group'] for x in cal))==8)
 g6=[]
 for f in names:
  vals=[x['fields'][f] for x in cal];nn=[abs(x['b']-x['a']) for x in vals if num(x['a']) and num(x['b'])];cat=sorted(set((x['a'],x['b']) for x in vals if isinstance(x['a'],str) and isinstance(x['b'],str)))
  v=r['nulls'][f];th=max(nn) if nn else None
  ck('null_CAL_max',v['limit']==th and v['ncal_num']==len(nn) and [tuple(x) for x in v['category_transitions']]==cat)
  for sp in ('HELD_KNOWN','HELD_NEW'):
   for mech in MECH:
    vv=[x['fields'][f] for x in pair if x['contrast']=='PERM' and x['split']==sp and x['mech']==mech]
    n=[abs(q['b']-q['a']) for q in vv if num(q['a']) and num(q['b'])];cs=[(q['a'],q['b']) for q in vv if isinstance(q['a'],str) and isinstance(q['b'],str)]
    o=v['held'][sp+'_'+mech]
    ck('null_HELD_flags',o['n_num']==len(n) and o['n_cat']==len(cs) and o['unavailable']==len(vv)-len(n)-len(cs) and o['exceed']==(sum(x>th for x in n) if th is not None else None) and o['cat_exceed']==(sum(x not in cat for x in cs) if cat else None))
    if sp=='HELD_KNOWN' and mech=='IID' and len(nn)==8 and th is not None:g6.append(len(n)-sum(x>th for x in n)>=5)
 ck('G6',sum(g6)==r['gates']['G6_qualified'] and len(g6)==r['gates']['G6_total'])
 rr=ROOT/'private'/(tag+'_replay')
 for f in ev.glob('*.json'):
  if (rr/f.name).exists():ck('replay_exact',sha(f)==sha(rr/f.name))
 # Original audit reported metric count, independent count cross-check.
 oa=load(path/'audit.json');ck('overshoots_count',dict(over)==oa['overshoots'])
 out={'modulus':p,'p_minus_1_factors':fac,'order2':od,'unique_EXP_states_range':[min(periods),max(periods)],'overshoots':dict(over),'gates':r['gates'],'bootstrap':r['bootstrap'],'scores':{k:pred[k]['scores']['HELD'] for m in ('LR','ET') for k in (m+'_BASE',m+'_BASE_FIRST',m+'_ALL29',m+'_SIGN')}}
 if tag=='R1':
  dx=load(P/'diagnostic_dx.json')
  for g in range(32):
   for m in MECH:
    x=raw[g,m][2];z=(x-x.mean())/x.std();vals=[]
    for lag in (1,2,4):
     vals+=[np.corrcoef(z[:-lag]**2,z[lag:])[0,1],np.corrcoef(z[:-lag],z[lag:]**2)[0,1]]
    ps=np.abs(np.fft.rfft(z))[1:]**2;vals.extend([ps.max()/ps.sum(),np.mean(x[31:]==x[:-31]),len(np.unique(x))/len(x)])
    ck('DX_raw_features',np.allclose(vals,dx['raw_extra'][g*3+MECH.index(m)]))
  for m,v in dx['models'].items():
   pr=np.asarray(v['probabilities']);loss=np.mean((pr-np.eye(3)[y])**2,axis=1)
   for sp,ids in subs.items():
    ck('DX_scores',np.isclose(loss[ids].mean(),v['scores'][sp]['Brier']) and np.isclose(np.mean(pr[ids].argmax(1)==y[ids]),v['scores'][sp]['accuracy']))
   per=(loss-losses[m+'_ALL29'])[60:].reshape(12,3).mean(1);ci=np.quantile(per[boots].mean(1),[.025,.975])
   ck('DX_contrast',np.isclose(per.mean(),v['gain_ALL29_vs_DX']) and np.allclose(ci,v['CI95']))
  out['diagnostic_DX']={m:{'HELD':v['scores']['HELD'],'gain_ALL29_vs_DX':v['gain_ALL29_vs_DX'],'CI95':v['CI95']} for m,v in dx['models'].items()}
  dx2=load(P/'diagnostic_dx2.json')
  for g in range(32):
   for j,m in enumerate(MECH):
    x=raw[g,m][0];o=dx2['oracle'][3*g+j]
    coef=np.dot(x[1:63],x[:62]+x[2:64])/np.dot(x[1:63],x[1:63])
    rot=max(abs(x[66:]+x[64:-2]-coef*x[65:-1]));exp=max(abs(x[65:]-(2*x[64:-1]**2-1)))
    pred0=0 if rot<1e-10 else (1 if exp<1e-10 else 2)
    ck('DX2_recurrence_oracle',o['group']==g and o['truth']==j and o['pred']==pred0 and np.isclose(o['fit_coef'],coef) and np.isclose(o['rot_residual'],rot,atol=1e-13) and np.isclose(o['exp_residual'],exp,atol=1e-13))
  ck('DX2_oracle_counts',dx2['correct']==sum(q['truth']==q['pred'] for q in dx2['oracle']) and dx2['held_correct']==sum(q['truth']==q['pred'] for q in dx2['oracle'] if q['split'].startswith('HELD')))
  for m,v in dx2['models'].items():
   pr=np.array(v['probabilities']);loss=np.mean((pr-np.eye(3)[y])**2,axis=1)
   for sp,ids in subs.items():
    ck('DX2_score',np.isclose(loss[ids].mean(),v['scores'][sp]['Brier']) and np.isclose(np.mean(pr[ids].argmax(1)==y[ids]),v['scores'][sp]['accuracy']))
   per=(loss-losses[m+'_SIGN'])[60:].reshape(12,3).mean(1);ci=np.quantile(per[boots].mean(1),[.025,.975])
   ck('DX2_contrast',np.isclose(per.mean(),v['gain_SIGN_vs_RAW_BOTH']) and np.allclose(ci,v['CI95']))
  out['diagnostic_DX2']={m:{'HELD':v['scores']['HELD'],'gain_SIGN_vs_RAW_BOTH':v['gain_SIGN_vs_RAW_BOTH'],'CI95':v['CI95']} for m,v in dx2['models'].items()}
  out['DX2_oracle_counts']={'correct':dx2['correct'],'held_correct':dx2['held_correct']}
 return out
if __name__=='__main__':
 out={'R0':run('R0',P/'R0',2147483647,12903000,12903999),'R1':run('R1',P,2147483629,12913000,12913999)}
 # Source inspection no fit on CAL/HELD in either version; code evidence checked as literal structure.
 for path in (P/'R0/run.py',P/'run.py'):
  txt=path.read_text();ck('DEV_only_training_source','mdl.fit(x[dev],y[dev])' in txt and 'x=encode(model_data(rows,names,chosen,kind),dev)' in txt and "out[k]['scores']['CAL']['Brier']" in txt)
 archives={}
 for zz in sorted(ROOT.glob('*.zip')):
  with zipfile.ZipFile(zz) as z:
   ck('archive_CRC',z.testzip() is None)
   ns=z.namelist();ck('archive_unique_names',len(ns)==len(set(ns)))
   for line in z.read('SHA256SUMS.txt').decode().splitlines():
    h,n=line.split(maxsplit=1);n=n.lstrip('*');ck('archive_hash',hashlib.sha256(z.read(n)).hexdigest()==h)
   archives[zz.name]={'sha256':sha(zz),'members':len(ns)}
 if len(archives)==2:
  with zipfile.ZipFile(next(ROOT.glob('*Public.zip'))) as pub,zipfile.ZipFile(next(ROOT.glob('*Private.zip'))) as priv:
   for n in pub.namelist():ck('public_subset_private',pub.read(n)==priv.read('public/'+n)==(P/n).read_bytes())
   for n in ('geometry.json','measurements.json','pairs.json','predictions.json','registry.json','results.json'):
    ck('R0_archive_replay',pub.read('R0/evidence/'+n)==priv.read('private/R0_replay/'+n))
    ck('R1_archive_replay',pub.read('evidence/'+n)==priv.read('private/R1_replay/'+n))
   ck('DX_archive_replay',pub.read('diagnostic_dx.json')==priv.read('private/dx_replay.json'))
   ck('DX2_archive_replay',pub.read('diagnostic_dx2.json')==priv.read('private/dx2_replay.json'))
   ck('R0_audit_archive_replay',pub.read('R0/audit.json')==priv.read('private/R0_audit_replay.json'))
   ck('R1_audit_archive_replay',pub.read('audit.json')==priv.read('private/R1_audit_replay.json'))
 out['archives']=archives
 out.update(assertions=sum(C.values()),checks=dict(C),all_passed=True,scope='independent generator, finite period/rank, aliases, sign/null ledger, predicted scores, group bootstrap; no refit or physical chaos/dimension claim')
 Path(__file__).with_name('review_C.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('PASS',out['assertions'])
