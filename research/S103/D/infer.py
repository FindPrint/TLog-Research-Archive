"""Frozen representation and finite-model comparison. No learned image model."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import pathlib,json,hashlib,math,itertools,platform
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
from PIL import Image
from generate import F,dump
P=pathlib.Path(__file__).resolve().parent
N=29*9
T=17
# Codes: typed quantitative point, zero, unresolved DEV, unavailable, OOD,
# declared category or category unavailable/other, with fixed separate colors.
COLORS=np.array([[50,180,80],[245,245,245],[255,174,20],[80,80,80],[180,60,220],[40,140,240],[15,220,210],[220,180,20],[170,110,80],[0,0,0]],np.uint8)
CAT={'powerlaw_fbm':5,'powerlaw_fgn':6,'nonqualified_spectrum':7}
CATEGORICAL=F.index('SpectralRegime')
CHECKS=0
def check(v):
 global CHECKS
 assert bool(v)
 CHECKS+=1
def field_value(f):
 v=f['value']
 return float(v) if f['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO') and isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) else np.nan
def matrix(rows):
 raw=[];fields=[];cats=[];deltas=[];dsigns=[]
 for r in rows:
  fl=[];ca=[];ra=[]
  for role in r['roles']:
   for b in role:ra.extend(np.nan if a is None else a for a in b['stats'])
  for key in F:
   for role in r['roles']:
    vals=[]
    for b in role:
     f=b['fields'][key];v=field_value(f);fl.append(v);vals.append(v)
     ca.append(CAT.get(f['value'],8) if key=='SpectralRegime' and f['status']=='AVAILABLE_CATEGORY' else 9 if key=='SpectralRegime' else -1)
  # Differences expressed in each estimator's own units.
  farray=np.array(fl).reshape(29,3,3);d=farray[:,:,1:]-farray[:,:,:-1]
  sign=np.sign(d);tol=32*np.abs(np.spacing(np.abs(farray[:,:,:-1])))+32*np.abs(np.spacing(np.abs(farray[:,:,1:])))+32*np.abs(np.spacing(np.abs(d)))
  unresolved=np.isfinite(d)&(d!=0)&(np.abs(d)<=tol)
  d[unresolved]=np.nan;sign[unresolved]=np.nan
  prod=[sign[:,a,:]*sign[:,b,:] for a,b in itertools.combinations(range(3),2)]
  raw.append(ra);fields.append(fl);cats.append(ca);deltas.append(d.flatten());dsigns.append(np.r_[sign.flatten(),*map(np.ravel,prod)])
 return tuple(np.asarray(v,float) for v in (raw,fields,cats,deltas,dsigns))
def fit(x):
 good=np.isfinite(x)
 lo=np.min(np.where(good,x,np.inf),axis=0);hi=np.max(np.where(good,x,-np.inf),axis=0)
 finite=good.any(axis=0);lo=np.where(finite,lo,0);hi=np.where(finite,hi,0)
 mid=np.array([np.median(q[np.isfinite(q)]) if np.isfinite(q).any() else 0. for q in x.T])
 mag=np.maximum(np.abs(lo),np.abs(hi));tol=32*np.abs(np.spacing(mag))
 unresolved=(hi-lo<=tol)
 width=np.maximum(np.abs(hi-mid),np.abs(lo-mid));width=np.where(unresolved,1,width)
 return lo,hi,mid,width,tol,unresolved
def transform(x,f):
 lo,hi,mid,width,tol,unresolved=f
 valid=np.isfinite(x);ood=valid&~unresolved&((x<lo-tol)|(x>hi+tol))
 z=np.divide(np.where(valid,x,mid)-mid,width);z[:,unresolved]=0
 # Bounded normalized amplitude and explicit OOD/refusal masks, same representation
 # resolution grid for numeric and image routes before the raster quantization.
 z=np.clip(z,-1,1)
 st=np.where(valid,0,3);st=np.where(valid&(x==0),1,st);st=np.where(valid&unresolved,2,st);st=np.where(ood,4,st)
 return z,st
def tiles(q,st):
 # [batch, field, view, row, pixel, rgb]. One row encodes signed bar, one mask.
 q=q.reshape(-1,29,9);st=st.reshape(-1,29,9)
 v=np.zeros(q.shape+(2,T,3),np.uint8);v[...,1,:,:]=COLORS[st][...,None,:]
 v[...,0,8,:]=[105,105,105]
 for k in range(1,9):
  v[...,0,8-k,:]=np.where((q<=-k)[...,None],[230,70,40],[0,0,0])
  v[...,0,8+k,:]=np.where((q>=k)[...,None],[30,190,245],[0,0,0])
 return v
def decode(v):
 # independent integer counting and exact color match (only quantized information)
 neg=np.all(v[...,0,:8,:]==[230,70,40],axis=-1).sum(axis=-1)
 pos=np.all(v[...,0,9:,:]==[30,190,245],axis=-1).sum(axis=-1)
 mask=v[...,1,0,:]
 st=np.argmax(np.all(mask[...,None,:]==COLORS,axis=-1),axis=-1)
 check(np.all(mask==COLORS[st]))
 return (pos-neg).reshape(-1,N),st.reshape(-1,N)
def raster(v):
 return v.transpose(0,1,3,2,4,5).reshape(-1,58,9*T,3)
def quant_features(q,st):
 return np.c_[q/8.,(st[...,None]==np.arange(10)).reshape(len(q),-1)]
def all_features(matrices):
 raw,fields,cats,deltas,dsigns=matrices
 fits=[fit(x) for x in (raw,fields,deltas)]
 return fits
def features(matrices,fits):
 raw,fields,cats,deltas,dsigns=matrices
 base,base_st=transform(raw,fits[0]);base=np.c_[base,(base_st[...,None]==np.arange(5)).reshape(len(base),-1)]
 z,st=transform(fields,fits[1]);category=cats>=0
 st=np.where(category,cats.astype(int),st);z=np.where(category,0,z)
 cont=np.c_[z,(st[...,None]==np.arange(10)).reshape(len(z),-1)]
 d,ds=transform(deltas,fits[2])
 signed=np.c_[d,(ds[...,None]==np.arange(5)).reshape(len(d),-1),np.nan_to_num(dsigns),np.isfinite(dsigns)]
 q=np.rint(8*z).astype(int);a=tiles(q,st);q0,st0=decode(a)
 check(np.array_equal(q0,q) and np.array_equal(st0,st))
 image=raster(a);pix=image.reshape(len(a),-1).astype(np.float32)/255
 order=np.random.default_rng(103045).permutation(N);shuf=a.reshape(len(a),N,2,T,3)[:,order].reshape(a.shape)
 nost=np.where(st<5,0,st);nomask=raster(tiles(q,nost)).reshape(len(a),-1).astype(np.float32)/255
 v=q0.reshape(-1,29,9)/8.;s=st0.reshape(-1,29,9)
 # Adjacency only reflects chosen field and view tiling, never chronological
 # relation across different role boundaries. Differences within role computed
 # separately and vertical stripes are descriptive spatial features.
 dx=np.diff(v.reshape(-1,29,3,3),axis=3).reshape(len(a),-1)
 dy=np.diff(v,axis=1).reshape(len(a),-1)
 sx=(np.diff(s.reshape(-1,29,3,3),axis=3)!=0).reshape(len(a),-1)
 sy=(np.diff(s,axis=1)!=0).reshape(len(a),-1)
 Q=quant_features(q0,st0)
 out={'BASE':base,'M29':np.c_[base,cont],'SIGN':np.c_[base,cont,signed],
      'QUANT':np.c_[base,Q],'PIXEL':np.c_[base,pix],
      'VIZ':np.c_[base,Q,dx,dy,sx,sy],
      'PIXEL_SHUFFLE':np.c_[base,raster(shuf).reshape(len(a),-1).astype(np.float32)/255],
      'PIXEL_NOMASK':np.c_[base,nomask],
      'PIXEL_BLANK':np.c_[base,np.zeros_like(pix)]}
 check(all(np.isfinite(x).all() for x in out.values()))
 return out,image,st
def model(name):
 return LogisticRegression(C=.1,max_iter=2000,solver='liblinear',random_state=103041) if name=='LR' else ExtraTreesClassifier(n_estimators=64,max_depth=6,min_samples_leaf=3,max_features='sqrt',random_state=103041,n_jobs=1)
def indices(rows,variants):
 return np.array([i for i,r in enumerate(rows) if r['variant'] in variants])
def pred(e,X):return e.predict_proba(X)[:,1]
def stats(y,p):
 return {'n':len(y),'brier':float(np.mean((p-y)**2)),'error':float(np.mean((p>=.5)!=y))}
def physical_mask(rows):return np.array([r['state'] for r in rows])
def risk(y,p,keep):
 return {'n':len(y),'retained':int(keep.sum()),'coverage':float(keep.mean()),'risk':float(np.mean((p[keep]>=.5)!=y[keep])) if keep.any() else None}
def group_rate(rows,mask,alerts):
 ids=sorted({rows[i]['world'] for i in np.flatnonzero(mask)})
 return float(np.mean([bool(alerts[np.array([r['world']==j for r in rows])&mask].any()) for j in ids]))
def main():
 parts=[json.loads((P/f'{x}.json').read_text()) for x in ('DEV','CAL','HELD')]
 for rows,n in zip(parts,(20,20,24)):
  check(len(rows)==6*n);check({r['world'] for r in rows}==set(range(n)))
  for i in range(n):
   check({(r['state'],r['variant']) for r in rows if r['world']==i}==set(itertools.product((0,1),('CLEAN','DECLARED','HIDDEN'))))
 mats=[matrix(r) for r in parts];fits=all_features(mats[0])
 # Explicit immutable DEV transforms. All randomness frozen in code; output
 # stores exact fitted per-cell bounds from DEV and never uses CAL/HELD.
 dump(P/'DEV_TRANSFORM.json',[[a.tolist() for a in f] for f in fits])
 xs=[];images=[];states=[]
 for mat in mats:
  x,img,st=features(mat,fits);xs.append(x);images.append(img);states.append(st)
 # Actual PNG round-trip for all 384 images. Archive sample contact sheet + full
 # individual PNGs are private-free synthetic content. Use deterministic PNG.
 image_hash={}
 for part,rows,img in zip(('DEV','CAL','HELD'),parts,images):
  dest=P/'images'/part;dest.mkdir(parents=True,exist_ok=True)
  for row,a in zip(rows,img):
   name=f"{row['world']:02d}_{row['state']}_{row['variant']}.png"
   p=dest/name;Image.fromarray(a,'RGB').save(p,optimize=False,compress_level=9)
   check(np.array_equal(np.asarray(Image.open(p)),a))
   image_hash[f'images/{part}/{name}']=hashlib.sha256(p.read_bytes()).hexdigest()
 dump(P/'IMAGE_HASHES.json',image_hash)
 # Contact sheet no labels (same actual pixels), nearest-neighbor enlargement.
 sheet=np.concatenate([images[2][i] for i in range(6)],axis=0)
 Image.fromarray(sheet,'RGB').resize((sheet.shape[1]*3,sheet.shape[0]*3),Image.Resampling.NEAREST).save(P/'EXAMPLE_HELD_WORLD0.png',optimize=False,compress_level=9)
 Y=[physical_mask(rows) for rows in parts]
 results={};preds={}
 # Fit fixed models to DEV only; all reported quality threshold from CAL clean.
 for key in xs[0]:
  results[key]={};preds[key]={}
  for mdl in ('LR','ET'):
   aa=results[key][mdl]={'physical':{},'quality':{}};bb=preds[key][mdl]={}
   d=indices(parts[0],['CLEAN']);e=model(mdl).fit(xs[0][key][d],Y[0][d])
   ph=[pred(e,x[key]) for x in xs];bb['physical']=[p.tolist() for p in ph]
   for tag,rows,p,y in zip(('DEV','CAL','HELD'),parts,ph,Y):
    aa['physical'][tag]={}
    for v in ('CLEAN','DECLARED','HIDDEN'):
     j=indices(rows,[v]);aa['physical'][tag][v]=stats(y[j],p[j])
   for fault in ('DECLARED','HIDDEN'):
    d=indices(parts[0],['CLEAN',fault]);qy=np.array([int(parts[0][i]['variant']==fault) for i in d]);e=model(mdl).fit(xs[0][key][d],qy)
    pr=[pred(e,x[key]) for x in xs];clean=indices(parts[1],['CLEAN']);threshold=float(max(pr[1][clean]))
    # Strict comparison to maximum of maxima of 20 CAL worlds.
    qa=aa['quality'][fault]={'threshold':threshold,'CAL_rule':'strictly greater than maximum of 20 clean-world maxima, conditional exchangeability only'}
    bb[fault]=[p.tolist() for p in pr]
    for tag,rows,p,y,phys in zip(('CAL','HELD'),parts[1:],pr[1:],Y[1:],ph[1:]):
     vv=np.array([r['variant'] for r in rows]);alerts=p>threshold
     cl=vv=='CLEAN';bad=vv==fault;sel=cl|bad;truth=bad.astype(int)
     declared=np.array([r['declared_gap'] for r in rows])
     qa[tag]={'brier':stats(truth[sel],p[sel])['brier'],'FPR_obs':float(alerts[cl].mean()),'FPR_world':group_rate(rows,cl,alerts),'TPR_obs':float(alerts[bad].mean()),'TPR_world':group_rate(rows,bad,alerts),'risk_all_selected':risk(y[sel],phys[sel],np.ones(sel.sum(),bool)),'risk_after_learned_abstention':risk(y[sel],phys[sel],~alerts[sel]),'risk_after_declared_C8':risk(y[sel],phys[sel],~declared[sel])}
   print('done',key,mdl,flush=True)
 # Fixed primary tests; paired sign-flip over 24 independent worlds.
 rng=np.random.default_rng(103042);tests=[]
 held=parts[2];cl=indices(held,['CLEAN']);y=Y[2][cl];groups=np.array([held[i]['world'] for i in cl])
 for key,mdl in itertools.product(('PIXEL','VIZ'),('LR','ET')):
  p=np.array(preds[key][mdl]['physical'][2])[cl];q=np.array(preds['M29'][mdl]['physical'][2])[cl]
  diff=(q-y)**2-(p-y)**2;d=np.array([diff[groups==i].mean() for i in sorted(set(groups))]);v=float(d.mean())
  perm=(rng.choice([-1.,1.],size=(4095,len(d)))*d).mean(axis=1)
  pv=float((1+np.sum(perm>=v-1e-15))/4096)
  base=float(np.mean((q-y)**2));tests.append({'feature':key,'model':mdl,'gain_brier':v,'relative_gain':v/base if base else None,'p_raw':pv})
 order=sorted(range(len(tests)),key=lambda i:tests[i]['p_raw']);adj=0.
 for j,i in enumerate(order):
  adj=max(adj,min(1,(len(tests)-j)*tests[i]['p_raw']));tests[i]['p_holm']=adj;tests[i]['gate']=bool(adj<=.05 and tests[i]['relative_gain'] is not None and tests[i]['relative_gain']>=.05)
 # Family-specific physical Brier, masks/status, preserve clean and corruption partitions.
 for key in preds:
  for mdl in ('LR','ET'):
   r=results[key][mdl];p=np.array(preds[key][mdl]['physical'][2])
   r['HELD_family']={}
   for fam in sorted(set(x['family'] for x in held)):
    r['HELD_family'][fam]={}
    for variant in ('CLEAN','DECLARED','HIDDEN'):
     use=np.array([x['family']==fam and x['variant']==variant for x in held]);r['HELD_family'][fam][variant]=stats(Y[2][use],p[use])
 status={tag:{str(k):int(np.sum(s==k)) for k in range(10)} for tag,s in zip(('DEV','CAL','HELD'),states)}
 dump(P/'RESULTS.json',{'checks':CHECKS,'models':results,'primary_tests':tests,'status_counts':status,'image_count':len(image_hash),'feature_columns':{k:int(v.shape[1]) for k,v in xs[0].items()},'note':'Deterministic plot of same measurements, not independent acquisition; no proof of extra information or physical/clinical regime.'})
 dump(P/'PRED.json',preds)
if __name__=='__main__':main()
