"""S74 B: independent saved scores, labels/physical controls, schema verification. No pickle loading/refit."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from pathlib import Path
import zipfile,hashlib,json,math,sys,itertools
import numpy as np
P=Path(__file__).resolve().parent
N=['Higuchi','Katz','Petrosian','Sevcik','BoxCounting','DFA_Dim','PermutationEntropy','CorrelationD2','InformationD1','TwoNN','VisibilityGraph','FisherInfo','LevinaBickel','PCAIntrinsic95','LocalPCA','GraphDimension','MFA_Dim','LZ76_Witness','SpectralBeta','SpectralR2','SpectralDimension','SpectralDimensionBruteInfo','SpectralRegime','Hurst','HurstRS_Raw','SampleEn','MaxLyapunov','MultifractalDeltaAlpha','SingularityFmax']
H=[64,128,256];dt=.1;rc=-2/(3*np.sqrt(3))
Z=Path(sys.argv[1]) if len(sys.argv)>1 else next((P.parent/'B').glob('*Public.zip'))
def sha(v):return hashlib.sha256(v).hexdigest()
def close(a,b,tol=1e-12):return np.allclose(a,b,atol=tol,rtol=0,equal_nan=True)
def verify():
 with zipfile.ZipFile(Z) as z:
  assert z.testzip() is None
  names=set(z.namelist());read=lambda n:json.loads(z.read(n))
  # Archive may carry R0 original seals named original paths, or archived rewritten names.
  manifest=[n for n in names if 'MANIFEST' in n and n.endswith('.sha256')];assert len(manifest)==1,manifest
  checks={};missing={}
  for m in [manifest[0],'FREEZE.sha256','FREEZE_R0.sha256','DEV_FIT.sha256','SCORE.sha256','REPLAY_DEV_FIT.sha256']:
   if m not in names:continue
   hits=0;omit=[]
   for line in z.read(m).decode().splitlines():
    if not line.strip():continue
    h,n=line.split(maxsplit=1);n=n.strip().lstrip('*')
    if m=='FREEZE_R0.sha256' and n in ['run.py','PROTOCOL.md']:n={'run.py':'run_R0.py','PROTOCOL.md':'PROTOCOL_R0.md'}[n]
    if m=='REPLAY_DEV_FIT.sha256': # compare same expected hashes as final fit; pickle absent public
     n=n.replace('refit_check/','')
    if n not in names:
     assert 'pkl' in n or 'pickle' in n, (m,n);omit.append(n);continue
    assert sha(z.read(n))==h,(m,n);hits+=1
   checks[m]=hits;missing[m]=omit
  assert not any(n.endswith('.pkl') for n in names)
  ds={s:[read(n) for n in sorted(names) if n.startswith(s+'/') and n.endswith('.json')] for s in ['DEV','HELD']}
  assert [len(ds[k]) for k in ['DEV','HELD']]==[36,48]
  fits=read('DEV_FIT.json');sc=read('scores.json');pred=read('predictions.json');gate=read('gates.json');strata=read('strata.json')
  summary={};physical_checks=0;batteries=0;max_tau_err=0.;max_equilibrium_residual=0.;max_chi_rel=0.;max_dc_err=0.
  for split,gs in ds.items():
   seed_base=741000 if split=='DEV' else 748000
   count=6 if split=='DEV' else 8;events=[280,312,344,360,392,440] if split=='DEV' else [280,296,312,328,344,360,392,440]
   assert [(r['j'],r['i']) for r in gs]==list(itertools.product(range(6),range(count)))
   stat={j:{'events':0,'crossed':0,'censored':0,'delays':[]} for j in range(6)}
   for r in gs:
    j,i=r['j'],r['i'];e=events[i];assert r['split']==split and r['event']==e and r['physical_event']==(j<3)
    t=np.arange(512);state=np.asarray(r['state']);c=np.asarray(r['control']);phy=np.array(r['physical'],float)
    assert state.shape==(512,2) and np.isfinite(state).all() and np.isfinite(r['obs']).all()
    if j==0:assert close(c,np.clip(rc+(.00068 if split=='DEV' else .00082)*(e-t),-.52,.1))
    if j==1:assert close(c,np.clip((.0016 if split=='DEV' else .0019)*(t-e),-.7,.27))
    if j==3:assert close(c,rc+.28-.23*np.minimum(t/400,1))
    if j==2:assert np.all(c[:e]==0) and np.all(c[e:]==c[e]) and c[e]>.7
    if j in (4,5):assert np.all(c==0)
    valid=np.isfinite(phy[:,0]);assert np.all(np.isfinite(phy[:256,:4]))
    if j in (0,3):
     a=np.where(c[valid]>rc,1,-1)*np.sqrt((1+1/phy[valid,0])/3)
     residual=np.max(abs(c[valid]+a-a**3));max_equilibrium_residual=max(max_equilibrium_residual,float(residual));assert residual<1e-10
     assert close(phy[valid,2],phy[valid,0])
     expected=1/(1/phy[valid,0]+1e-10);assert np.max(abs(expected-phy[valid,1])/phy[valid,0])<1e-8
     good=np.isfinite(phy[:,3]);rel=np.max(abs(phy[good,3]/phy[good,0]-1));max_chi_rel=max(max_chi_rel,float(rel));assert rel<1e-4
    elif j==1:
     rng=np.random.default_rng(seed_base+100*j+i);w=rng.uniform(.8,1.1) if split=='DEV' else rng.uniform(1.2,1.6)
     assert np.array_equal(valid,np.abs(c)>=1e-12)
     x=c[valid];tau=np.where(x<0,-1/x,1/(2*x));assert close(tau,phy[valid,0]) and close(tau,phy[valid,2])
     probe=1/(np.where(x<0,-x,2*x)+1e-10);assert np.max(abs(probe-phy[valid,1])/tau)<1e-8
     assert close(phy[valid,1],phy[valid,3]);neg=c<0;dc=1/np.hypot(c[neg]-1e-10,w);d=float(np.max(abs(dc-phy[neg,4])));max_dc_err=max(max_dc_err,d);assert d<1e-12 and np.all(np.isnan(phy[~neg,4]))
    else:
     rng=np.random.default_rng(seed_base+100*j+i);tau=rng.uniform(3.,5.) if split=='DEV' else rng.uniform(4.,6.);assert close(phy[:,0],tau) and close(phy[:,2],tau) and np.all(np.isnan(phy[:,4]))
     assert np.max(abs(phy[:,1]-tau))<1e-10 and close(phy[:,1],phy[:,3])
    terr=float(np.max(abs(phy[valid,0]-phy[valid,1])/phy[valid,0]));max_tau_err=max(max_tau_err,terr);assert terr<1e-4
    physical_checks+=int(valid.sum())
    if j==0:cross=np.flatnonzero((t>=e)&(state[:,0]<0))
    elif j==1:cross=np.flatnonzero((t>=e)&(np.linalg.norm(state,axis=1)>.2))
    else:cross=np.array([e]) if j==2 else np.array([])
    actual=int(cross[0]) if len(cross) else None;assert actual==r['actual_state_crossing']
    # j2 marker is parameter jump, not a measured crossing; separately report.
    lab={str(h):int(j<3 and e<256+h) for h in H};ratio=phy[255,0]/phy[0,0];lab['slow']=int(ratio>=1.25);assert lab==r['lab'] and abs(ratio-r['slow_ratio'])<1e-12
    if j<3:
     stat[j]['events']+=1
     if actual is None:stat[j]['censored']+=1
     else:stat[j]['crossed']+=1;stat[j]['delays'].append(actual-e)
    assert set(r['batteries'])=={'64','128','256','before','around','after'}
    for b in r['batteries'].values():assert set(b['raw'])==set(b['qual'])==set(b['st'])==set(N);batteries+=1
    for n in H:
     p=phy[256-n:256];c0=c[256-n:256];amp=np.linalg.norm(state[256-n:256],axis=1)
     expected={'C1':[amp.mean(),amp.max(),amp.std(),amp[-1],amp[0]],'C4':[p[0,1],p[-1,1],p[-1,1]/p[0,1],p[0,3],p[-1,3],p[-1,3]/p[0,3],p[-1,4]],'control':[c0[0],c0[-1],c0.mean(),np.polyfit(np.arange(n)*dt,c0,1)[0]]}
     for k,v in expected.items():assert close(v,np.array(r['direct'][str(n)][k],float))
   summary[split]={'groups':len(gs),'positives':{str(h):sum(r['lab'][str(h)] for r in gs) for h in H+['slow']},'passage':stat}
  for k,counts in fits['counts'].items():
   lab=k.split('/')[1];y=[r['lab'][lab] for r in ds['DEV']];assert counts==[len(y)-sum(y),sum(y)]
  # R1 numerical sanity and freeze comparison, only no-pickle public data
  exact=read('R1_EXACT_AUDIT.json')
  assert len(exact)==42
  false=0
  for q in exact:
   mu,w=q['mu'],q['w'];er=np.hypot(1+mu*dt,w*dt);ex=np.exp(mu*dt)
   assert abs(er-q['euler_radius'])<1e-12 and abs(ex-q['exact_radius'])<1e-12 and q['err']<1e-10
   false+=int(mu<0 and er>1 and ex<1)
  assert false==12
  r0=read('R0_R1_DEV_AUDIT.json');assert r0['nonHopf_byte_identical']==30 and r0['euler_false_instability']==12 and len(r0['Hopf'])==6
  r0_checked=0
  for n in sorted(names):
   if n.startswith('DEV_R0/') and n.endswith('.json'):
    nn=n.replace('DEV_R0/','DEV/');a,b=read(n),read(nn)
    if a['j']!=1:assert z.read(n)==z.read(nn)
    else:
     for k in ('lab','control','physical','event'):assert a[k]==b[k]
     assert not np.array_equal(a['obs'],b['obs'])
    r0_checked+=1
  # Explicit feature order: no opaque model execution. Derive from archived field classes and typed families.
  schemas=read('FEATURE_SCHEMA.json');simple=['mean','std','min','max','q10','q50','q90','acf1','acf4','acf16','diffenergy','slope'];pn=['amp_mean','amp_max','amp_std','amp_last','amp_first','tau_first','tau_last','tau_ratio','chi_first','chi_last','chi_ratio','dc_chi_last','control_first','control_last','control_mean','control_slope']
  fld=fits['field_contracts'];assert set(fld)==set(N)
  cg={c:[n for n in N if fld[n]['class']==c] for c in ('C1','C2','C3','C4')}
  typed={g:[n for n in N if fld[n]['typed_family']==g] for g in set(v['typed_family'] for v in fld.values())}
  # Typed family order must follow source explicit list (not dictionary sort or registry order).
  typed_order={'G_curve':['Higuchi','Katz','Petrosian','Sevcik','BoxCounting'],'G_entropy':['PermutationEntropy','LZ76_Witness','SampleEn'],'G_DFA_RS':['DFA_Dim','Hurst','HurstRS_Raw'],'G_local_radius':['TwoNN','LevinaBickel'],'G_mass':['CorrelationD2','InformationD1'],'G_graph':['VisibilityGraph','GraphDimension'],'G_fisher':['FisherInfo'],'G_PCA':['PCAIntrinsic95','LocalPCA','MFA_Dim'],'G_spectral':['SpectralBeta','SpectralR2','SpectralDimension','SpectralDimensionBruteInfo','SpectralRegime'],'G_growth':['MaxLyapunov'],'G_multifractal':['MultifractalDeltaAlpha','SingularityFmax']}
  assert all(set(typed[k])==set(v) for k,v in typed_order.items())
  schema_count=0
  for n in H:
   categories=sorted({str(r['batteries'][str(n)]['raw']['SpectralRegime']) for r in ds['DEV']});cat=[f'category:SpectralRegime={x}' for x in categories]
   nv=[x for x in N if x!='SpectralRegime'];raw=[f'value:{k}' for k in nv]+[f'mask:{k}' for k in nv]+cat
   def add(fields):return simple+sum([cat if k=='SpectralRegime' else [f'value:{k}',f'mask:{k}'] for k in fields],[])
   def phy(k):return [f'phys:{v}' for v in k]+[f'physmask:{v}' for v in k]
   exp={'simple':simple,'raw29':add(N),'direct':simple+phy(pn),'direct29':simple+phy(pn)+raw,'H7_C1':simple+phy(pn[:5]),'H7_C4':simple+phy(pn[5:12]),'H7_C3':add(cg['C2']),'H7_C3C4':add(cg['C2'])+phy(pn[5:12])}
   for k,fields in {**cg,**typed_order,**{n:[n] for n in N}}.items():exp['add_'+k]=add(fields);exp['remove_'+k]=add([n for n in N if n not in fields])
   assert exp==schemas[str(n)],n;schema_count+=len(exp)
  assert read('FEATURE_ORDER_AUDIT.json')['models']==2100
  # saved scores: no thresholds available in public ZIP? Reconstruct Brier, NLL, errors and coverage/risk count feasibility.
  rows=ds['HELD'];y={h:np.array([r['lab'][h] for r in rows]) for h in ['64','128','256','slow']};family=np.array([r['j'] for r in rows]);assert len(pred)==len(sc)==2100
  for q in sc:
   key=f"{q['n']}/{q['lab']}/{q['name']}/{q['seed']}";p=np.asarray(pred[key],float);a=y[q['lab']]
   assert len(p)==48 and np.isfinite(p).all() and q['status']=='AVAILABLE';err=(p>=.5)!=a
   nll=-np.mean(a*np.log(np.clip(p,1e-12,1))+(1-a)*np.log(np.clip(1-p,1e-12,1)))
   assert abs(np.mean((p-a)**2)-q['brier'])<1e-12 and abs(nll-q['nll'])<1e-12 and int(err.sum())==q['errors'] and int(a.sum())==q['positive'] and q['total']==48
   sel=round(q['coverage']*48);assert abs(sel/48-q['coverage'])<1e-12
   # Selection sorted by confidence, exact boundary tie included (threshold unknown but count is sufficient if no ties split)
   conf=abs(p-.5);idx=np.argsort(-conf,kind='stable')[:sel]
   if sel:
    if sel<48:assert np.min(conf[idx])>np.max(np.delete(conf,idx))
    assert abs(err[idx].mean()-q['risk'])<1e-12
   else:assert q['risk'] is None
  for q in strata:
   p=np.array(pred[f"{q['n']}/{q['lab']}/{q['name']}/{q['seed']}"]);a=y[q['lab']];ix=family==q['family'];e=(p>=.5)!=a
   assert int(ix.sum())==q['n_group'] and int(a[ix].sum())==q['positives'] and int((p[ix]>=.5).sum())==q['alerts'] and int(e[ix].sum())==q['errors'] and abs(np.mean((p[ix]-a[ix])**2)-q['brier'])<1e-12
  rng=np.random.default_rng(749900);reg=[]
  for g in gate:
   ori=list(itertools.product(H,H)) if g['lab']=='transition' else [(128,'slow')];seed=[-1] if g['model']=='L2' else [0,1,2]
   d=[]
   for n,h in ori:
    a=y[str(h)];d.append(np.mean([(np.array(pred[f'{n}/{h}/{g["left"]}/{s}'])-a)**2-(np.array(pred[f'{n}/{h}/{g["right"]}/{s}'])-a)**2 for s in seed],axis=0))
   d=np.mean(d,axis=0);ci=np.quantile(d[rng.integers(48,size=(5000,48))].mean(1),[.025,.975]);w=int(sum(d>0));l=int(sum(d<0));p=sum(math.comb(w+l,j) for j in range(w,w+l+1))/2**(w+l) if w+l else 1
   assert close(ci,g['ci']) and abs(d.mean()-g['gain'])<1e-12 and abs(p-g['p'])<1e-12;reg.append(dict(g))
  running=0
  for i,g in enumerate(sorted(reg,key=lambda a:a['p'])):
   running=max(running,min(1,(len(reg)-i)*g['p']));assert abs(running-g['holm'])<1e-12 and bool(g['gain']>=.01 and g['ci'][0]>0 and running<=.05)==g['pass']
  result={'archive_sha256':sha(Z.read_bytes()),'hash_checks':checks,'excluded_private_seal_entries':missing,'splits':summary,'physical_slot_checks':physical_checks,'battery_records':batteries,'max_tau_relative_error':max_tau_err,'max_fold_equilibrium_residual':max_equilibrium_residual,'max_fold_chi_relative_error':max_chi_rel,'max_hopf_dc_error':max_dc_err,'R0_R1_public_group_comparisons':r0_checked,'R0_euler_false_instability_witnesses':false,'R1_exact_control_cases':len(exact),'feature_schemas_exact':schema_count,'score_records':len(sc),'strata_records':len(strata),'gates':reg,'notes':['Crossing semantics: j2 actual=parameter jump, not observed state crossing. j0 state<0, j1 amplitude>.2 are descriptive after parametric event; missing is censoring.','Tau/chi probes analytic finite differences/equilibrium, extra information; not actual measured responses or forecasts from signal alone. Hopf post-threshold radial not complete system relaxation.','Public archive lacks pickle and exact numeric model execution; audited predictions/score/selection count and schema only, no refit, no threshold selection. Private fit backed independently.','R1 exact deterministic drift per slot, additive noise splitting not exact SDE. All numerical and scientific claims in constructed families only.']}
  (P/'B_INDEPENDENT_AUDIT.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
  print('PASS',checks,physical_checks,schema_count,len(sc),len(strata),'gates',sum(g['pass'] for g in reg))
if __name__=='__main__':verify()
