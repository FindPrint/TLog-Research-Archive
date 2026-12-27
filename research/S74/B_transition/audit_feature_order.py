from run import *
rows=read('DEV');obj=pickle.loads((P/'DEV_MODELS.pkl').read_bytes())
schemas={};checks=0;prediction_digests={};layout_maxdiff=0.;layout_nonidentical=0
for n in PAST:
 s,R,Q,idx,f=transform(rows,n,obj['fit'][n]);ss,RR,QQ,ii,ff=transform(rows,n)
 for a,b in [(s,ss),(R,RR),(Q,QQ)]:assert np.array_equal(a,b);checks+=1
 assert idx==ii;checks+=1
 # explicit names in exact production order
 sn=['mean','std','min','max','q10','q50','q90','acf1','acf4','acf16','diffenergy','slope']
 rn=[f'value:{k}' for k in NUM]+[f'mask:{k}' for k in NUM]+[f'category:SpectralRegime={c}' for c in f[3]]
 pn=['amp_mean','amp_max','amp_std','amp_last','amp_first','tau_first','tau_last','tau_ratio','chi_first','chi_last','chi_ratio','dc_chi_last','control_first','control_last','control_mean','control_slope']
 qn=[f'phys:{x}' for x in pn]+[f'physmask:{x}' for x in pn]
 names=sn+rn+qn;assert len(names)==s.shape[1]+R.shape[1]+Q.shape[1]
 sentinel=np.arange(len(names))[None,:];a=sentinel[:,:s.shape[1]];b=sentinel[:,s.shape[1]:s.shape[1]+R.shape[1]];c=sentinel[:,-Q.shape[1]:]
 v=variants(s,R,Q,idx);vv=variants(a,b,c,idx);allarr=np.column_stack([s,R,Q]);sc={}
 for k,z in v.items():
  ids=vv[k].ravel().astype(int);assert np.array_equal(z,allarr[:,ids]);checks+=1
  sc[k]=[names[u] for u in ids]
 schemas[str(n)]=sc
 for (nn,lab,name,seed),m in obj['models'].items():
  if nn!=n:continue
  assert m is not None and m.n_features_in_==len(sc[name]);checks+=1
  p=m.predict_proba(v[name]);other=allarr[:,vv[name].ravel().astype(int)];p2=m.predict_proba(other);layout_maxdiff=max(layout_maxdiff,float(np.max(abs(p-p2))));layout_nonidentical+=int(not np.array_equal(p,p2));assert np.max(abs(p-p2))<1e-12;assert np.array_equal(m.predict_proba(np.ascontiguousarray(v[name])),m.predict_proba(np.ascontiguousarray(other)));checks+=2
  prediction_digests[f'{nn}/{lab}/{name}/{seed}']=hashlib.sha256(np.ascontiguousarray(p).tobytes()).hexdigest()
dump(P/'FEATURE_SCHEMA.json',schemas);dump(P/'DEV_PRED_DIGESTS.json',prediction_digests)
dump(P/'FEATURE_ORDER_AUDIT.json',{'checks':checks,'models':len(prediction_digests),'explicit_schema':True,'fresh_DEV_transform_equal':True,'raw_layout_maxdiff':layout_maxdiff,'raw_layout_nonidentical_models':layout_nonidentical,'contiguous_predictions_exact':True})
