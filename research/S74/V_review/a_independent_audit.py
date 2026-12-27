"""Independent verification, no refits, no model re-selection, archived numeric inputs only."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from pathlib import Path
import zipfile, hashlib, json, math, sys
import numpy as np
P=Path(__file__).resolve().parent
Z=Path(sys.argv[1]) if len(sys.argv)>1 else P.parent/'A/S74_A_Factorial_Roles_Public.zip'
C=[['Higuchi','Katz','Petrosian','Sevcik','BoxCounting','DFA_Dim','PermutationEntropy'],['CorrelationD2','InformationD1','TwoNN','VisibilityGraph','FisherInfo'],['LevinaBickel','PCAIntrinsic95','LocalPCA','GraphDimension','MFA_Dim','LZ76_Witness'],['SpectralBeta','SpectralR2','SpectralDimension','SpectralDimensionBruteInfo','SpectralRegime','Hurst','HurstRS_Raw','SampleEn','MaxLyapunov','MultifractalDeltaAlpha','SingularityFmax']]
N=sum(C,[]);U=[x for x in N if x not in ['Hurst','SpectralDimension','SpectralDimensionBruteInfo','SpectralRegime']]
H=[64,128,256];F=['IID','FAST','SLOW','FAST_BORDER','SLOW_BORDER','PERIOD','MODULO_ALIAS','WALK_TRANSFER']
def sha(b):return hashlib.sha256(b).hexdigest()
def wilson(k,n):
 p=k/n; z=1.96; a=z*z; d=1+a/n; q=z*np.sqrt(p*(1-p)/n+a/(4*n*n))
 return [max(0,(p+a/(2*n)-q)/d),min(1,(p+a/(2*n)+q)/d)]
def response(base,x):
 d=np.asarray(x)-np.asarray(base[:8]); good=np.flatnonzero(np.abs(d)>.02);yes=len(good)>=4 and len(set(np.sign(d[good])))==1
 return [d[0],d[-1],np.mean(abs(d)),np.std(d),len(good),int(yes),np.polyfit(good,np.log(np.abs(d[good])),1)[0] if yes else np.nan]
def raw_simple(x):
 x=np.asarray(x);d=np.diff(x);h=len(x)//2
 return [np.mean(x),np.std(x),np.min(x),np.max(x),np.ptp(x),np.max(np.abs(x)),x[-1]-x[0],np.mean(np.abs(d)),np.mean(d*d),np.corrcoef(x[:-1],x[1:])[0,1],np.corrcoef(x[:-4],x[4:])[0,1],np.mean(x[h:])-np.mean(x[:h])]
def typed_blocks():
 curve=C[0][:5];geo=C[1]+['LevinaBickel'];chaos=['MaxLyapunov'];complexity=[x for x in U if x not in curve+geo+chaos];return [curve,geo,complexity,chaos]
def verify():
 with zipfile.ZipFile(Z) as z:
  assert z.testzip() is None
  def read(n):return json.loads(z.read(n))
  hashes={}
  for m in ('MANIFEST.sha256','FROZEN.sha256','DEV_INPUTS.sha256','FIT_FROZEN.sha256','REPLAY.sha256'):
   pairs=[l.split('  ') for l in z.read(m).decode().splitlines() if l.strip()]
   for h,n in pairs:assert sha(z.read(n))==h,(m,n)
   hashes[m]=len(pairs)
  assert set(z.namelist())=={n for _,n in [l.split('  ') for l in z.read('MANIFEST.sha256').decode().splitlines()]}|{'MANIFEST.sha256'}
  groups={d:[read(n) for n in sorted(z.namelist()) if n.startswith(d+'/') and n.endswith('.json')] for d in ('train','cal','null','held')}
  ids=[tuple(g['identity']) for a in groups.values() for g in a];assert len(ids)==len(set(ids))==610
  assert [len(groups[k]) for k in ('train','cal','null','held')]==[112,141,117,240]
  fit=read('FIT.json');PRED=read('PREDICTIONS.json');S=read('SUMMARY.json');rank=read('NULL_RANKS.json');ref=read('NULL_LIBRARY.json')
  assert fit['source']=='e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc'
  assert fit['train_ids']==[g['identity'] for g in groups['train']] and fit['cal_ids']==[g['identity'] for g in groups['cal']]
  assert set(fit['calmax'])==set(fit['variants'])
  # independent truths from metadata and physical family; split generator checks
  n_bat=n_truth=alias_pairs=0;obs_hash=0;stats={};held=[];row_ids=[];Y=[]
  for part,gs in groups.items():
   for g in gs:
    root,role,f,k=g['identity'];assert root==741000 and role=={'train':0,'cal':1,'held':2,'null':3}[part]
    assert g['family']==F[f];m=g['metadata'];assert m['q']==(1 if k%2==0 else 3)
    if f==6:assert m['base']==(3 if part=='held' else 2)
    rr=g['rows']
    if f==6:
     for k0 in (0,2):
      a,b=rr[k0:k0+2];assert a['views']==b['views'] and a['branch']==0 and b['branch']==1;alias_pairs+=1
    for r in rr:
     br,ro=r['branch'],r['rough']; lab=[]
     for v,h in zip(r['views'],H):
      truth=[int(f!=7 and not(f==6 and br==1)),ro,int(m['event'] is not None and 256<=m['event']<256+h),int(m['a']>=.95) if f in [1,2,3,4] else None,int(m['q']==3),int(f==6) if f in (1,2,3,4,6) else None,int(f==6 and br==0)]
      lab.append(truth);n_truth+=7
      assert v['h']==h and len(v['base'])==h and len(v['probe'])==len(v['duplicate'])==8
      assert sha(np.asarray(v['base'],dtype='<f8').tobytes())==v['hash'];obs_hash+=1
      b=v['battery'];assert set(b['values'])==set(b['status'])==set(b['types'])==set(N);n_bat+=1
      if part=='held':
       ds=response(v['base'],v['duplicate']);ps=response(v['base'],v['probe']);q=stats.setdefault(F[f]+':'+str(ro),[0,0,0]);q[0]+=1;q[1]+=ds[5];q[2]+=ps[5]
     assert lab==r['labels']
     if part=='held':held.append((g,r));row_ids.append(g['identity']);Y.append(lab)
  assert row_ids==PRED['ids'] and [r['rough'] for _,r in held]==PRED['rough'] and [r['branch'] for _,r in held]==PRED['branch']
  Y=np.array(Y,float);assert np.array_equal(Y,np.array(PRED['truth'],float),equal_nan=True);assert len(Y)==560
  assert np.array_equal(np.sum(np.isfinite(Y),axis=0),S['label_defined'])
  assert np.array_equal(np.nansum(Y,axis=0),S['label_positive'])
  # reconstruct feature order and deterministic weights independently; only evaluate saved coefficients.
  R={ (tuple(r['id']),r['rough'],r['branch'],r['h']):r['ranks'] for r in rank}
  keys=list(dict.fromkeys(map(tuple,row_ids)));ix=[np.flatnonzero([tuple(k)==q for k in row_ids]) for q in keys];fam=np.array([k[2] for k in keys])
  assert len(keys)==240
  assert np.bincount(fam).tolist()==[40,40,40,20,20,20,40,20]
  scores={k:[] for k in fit['variants']};mx={k:[] for k in scores};max_delta=0.;schema_checks=0;model_checks=0;alias_pred=0;literal=0;rank_checks=0
  for hi,h in enumerate(H):
   x=[];dup=[];probe=[];v=[];mask=[];cat=[];nr=[]
   for g,r in held:
    q=r['views'][hi];b=q['battery']['values']; x.append(raw_simple(q['base']));dup.append(response(q['base'],q['duplicate']));probe.append(response(q['base'],q['probe']));v.append([b[n] if n!='SpectralRegime' else None for n in N]);mask.append([b[n] is not None for n in N]);cat.append(b['SpectralRegime']);rk=R[(tuple(g['identity']),r['rough'],r['branch'],h)];nr.append([rk[k][n]['p'] for k in sorted(rk) for n in N])
   x,dup,probe,v,mask,nr=map(lambda q:np.asarray(q,float),(x,dup,probe,v,mask,nr))
   for fidx,fut in enumerate(H):
    key=f'{h}:{fut}';pgrid=PRED['predictions'][key];fgrid=fit['models'][key]
    for name,o in fgrid.items():
     vo=o['variant'];assert vo==fit['variants'][name]
     cols=[x,probe if vo['probe']=='probe' else dup]
     if vo['meta']:cols.extend([mask,np.column_stack([np.array(cat,dtype=object)==l for l in o['levels']]+[np.array(cat,dtype=object)==None])])
     if vo['rank']:cols.extend([nr,np.isfinite(nr)])
     base=np.column_stack(cols);wt=np.ones(base.shape[1]);mode=vo['mode'];fields=U if mode in ('all','group','raw_all','raw_group','typed') else vo['fields'] or []
     if fields:
      if mode in ('all','fields'): weights={n:len(fields)**-.5 for n in fields}
      elif mode=='group':weights={n:(4*len([a for a in c if a in U]))**-.5 for c in C for n in c if n in U}
      elif mode=='raw_all':wt[2:6]=wt[12:19]=(4+7+len(U))**-.5;weights={n:(4+7+len(U))**-.5 for n in U}
      else:
       blocks=C if mode=='raw_group' else typed_blocks();nb=2+len(blocks);wt[2:6]=(nb*4)**-.5;wt[12:19]=(nb*7)**-.5
       weights={n:(nb*len([a for a in c if a in U]))**-.5 for c in blocks for n in c if n in U}
      base=np.column_stack([base,v[:,[N.index(n) for n in fields]]]);wt=np.r_[wt,[weights[n] for n in fields]]
     assert np.allclose(wt,o['w'],atol=1e-15,rtol=0);schema_checks+=1
     good=np.asarray(o['good'],bool);mu=np.asarray(o['mu']);sd=np.asarray(o['sd']);a=np.zeros_like(base);a[:,good]=np.nan_to_num(np.clip((base[:,good]-mu[good])/sd[good],-10,10),nan=0)*np.asarray(o['w'])[good]
     predict=np.column_stack([np.clip(a@np.asarray(m['beta'])+m['bias'],.001,.999) if m['status']!='NON_ESTIMABLE' else np.full(len(a),np.nan) for m in o['models']])
     p=np.asarray(pgrid[name],float);assert np.allclose(predict,p,rtol=0,atol=2e-12,equal_nan=True)
     max_delta=max(max_delta,float(np.nanmax(np.abs(predict-p))));model_checks+=1
     loss=np.nanmean((p-Y[:,fidx])**2,axis=1);g=np.array([np.mean(loss[ii]) for ii in ix]);scores[name].append(g);mx[name].append(p[:,-1])
     assert abs(g.mean()-S['scores'][name]['detail'][key]['Brier'])<1e-12
     for j in np.flatnonzero(fam==6):
      i=ix[j];assert len(i)==4
      for a0,b0 in ((i[0],i[1]),(i[2],i[3])):
       assert np.array_equal(p[a0],p[b0],equal_nan=True)
       assert Y[a0,fidx,0]!=Y[b0,fidx,0] and Y[a0,fidx,-1]!=Y[b0,fidx,-1]
       alias_pred+=1
     for a0,b0 in [('H4','H5_LITERAL'),('H4','H7_LITERAL'),('H5_NULL','H7_NULL')]:
      assert np.array_equal(np.asarray(pgrid[a0],float),np.asarray(pgrid[b0],float),equal_nan=True)
    literal+=3
  gscore={k:np.mean(v,axis=0) for k,v in scores.items()}
  global_res={}
  for name in scores:
   assert abs(np.mean(gscore[name])-S['scores'][name]['Brier'])<1e-12
   maxs=np.nanmax(np.array(mx[name]),axis=0);maxg=np.array([np.max(maxs[ii]) for ii in ix]);c=np.array(fit['calmax'][name]);assert len(c)==117
   pval=(np.sum(c[None,:]>=maxg[:,None],axis=1)+1)/118;assert np.array_equal(pval,PRED['alerts'][name]['p'])
   rate={}
   for j,f in enumerate(F):
    k=int(np.sum((pval<=.05)&(fam==j)));n=int(np.sum(fam==j));a0=S['scores'][name]['global']['families'][f];assert (k,n)==(a0['k'],a0['n']) and np.allclose(wilson(k,n),a0['wilson95'],atol=1e-12,rtol=0)
    rate[f]=[k,n]
   assert S['scores'][name]['global']['lift_false_alert']==S['scores'][name]['global']['compact_chaos_power']
   assert not S['scores'][name]['global']['gate'];global_res[name]=rate
  gs=[]
  for j,g in enumerate(S['gates']):
   d=gscore[g['baseline']]-gscore[g['candidate']];seed=np.random.SeedSequence([741000,98,j]);r=np.random.default_rng(seed)
   sel=np.hstack([r.choice(np.flatnonzero(fam==f),(4000,int(np.sum(fam==f))),replace=True) for f in range(8)]);ci=np.percentile(d[sel].mean(1),[2.5,97.5]);positive=int(np.sum(d>0));negative=int(np.sum(d<0));nn=positive+negative;pval=sum(math.comb(nn,k) for k in range(positive,nn+1))/2**nn if nn else 1
   assert np.allclose(ci,g['CI95'],atol=1e-12,rtol=0) and abs(d.mean()-g['gain'])<1e-12 and pval==g['p']
   for f in range(8):assert abs(d[fam==f].mean()-g['by_family'][F[f]])<1e-12
   gs.append(dict(g))
  running=0
  for j,i in enumerate(sorted(range(4),key=lambda i:gs[i]['p'])):
   g=gs[i];running=max(running,min(1,(4-j)*g['p']));assert running==g['holm'];gate=bool(g['gain']>=.005 and g['CI95'][0]>0 and running<.05 and g['by_family']['WALK_TRANSFER']>=0);assert gate==g['score_gate'] and not g['full_gate']
  # null references directly from disjoint groups and brute-force p incl availability on every 79th HE LD row.
  for k,rr in ref.items():
   f,ro,h=map(int,k.split(':'));gg=[g for g in groups['null'] if g['identity'][2]==f]
   assert len(gg)==39 and rr==[next(r for r in g['rows'] if r['rough']==ro)['views'][H.index(h)]['battery']['values'] for g in gg]
  hmap={(tuple(g['identity']),r['rough'],r['branch']):r for g,r in held}
  for row in rank[::79]:
   h=row['h'];b=hmap[(tuple(row['id']),row['rough'],row['branch'])]['views'][H.index(h)]['battery']['values']
   for key,rs in row['ranks'].items():
    for n,o in rs.items():
     vs=[b[n]]+[v[n] for v in ref[key]];av=[x is not None for x in vs]
     rar=[-av.count(x) for x in av];pv=sum(s>=rar[0] for s in rar)/40;assert pv==o['p_avail'] and sum(av)==o['available']
     if not all(av):p=None
     elif n=='SpectralRegime':sc=[-vs.count(x) for x in vs];p=sum(s>=sc[0] for s in sc)/40
     else:sc=[abs(vs[i]-np.median(vs[:i]+vs[i+1:])) for i in range(40)];p=sum(s>=sc[0] for s in sc)/40
     assert o['p']==p;rank_checks+=1
  result={'archive_sha256':sha(Z.read_bytes()),'hash_checks':hashes,'groups':{k:len(v) for k,v in groups.items()},'rows_HELD':len(Y),'label_counts':S['label_defined'],'battery_records':n_bat,'field_objects':n_bat*29,'truth_checks':n_truth,'observation_hashes':obs_hash,'alias_pairs_all_split_rough':alias_pairs,'alias_prediction_pairs':alias_pred,'literal_grid_exact':literal,'feature_order_weight_schema_checks':schema_checks,'saved_coefficient_prediction_grids':model_checks,'max_probability_deviation':max_delta,'rank_checks':rank_checks,'global':global_res,'gates':gs,'probe_qualification':{k:{'views':a,'duplicate':b,'probe':c} for k,(a,b,c) in stats.items()},'scope':'No refit or selection. All 21×9 prediction matrices reproduced from sealed coefficients and independently assembled ordered archived arrays. Qualification counts include branch-shared alias records; source intervention cost beyond scalar acquisition not modelled. Null q exchangeability not established. Exact alias structural incompatibility with simultaneous high power and low lift false alerts.'}
  (P/'A_INDEPENDENT_AUDIT.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
  print('PASS',hashes,len(Y),n_bat,model_checks,max_delta,rank_checks,alias_pred)
if __name__=='__main__':verify()
