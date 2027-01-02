"""Independent distance matrices and estimator-functionals, plus metadata audit.
No new engine edits. Nonidentical estimands intentionally kept separate.
"""
import argparse,collections,hashlib,json,math
from pathlib import Path
import numpy as np
from scipy.spatial.distance import cdist
from generate import SCALES,build
from measure import CORE_SHA,dump
def std(x):
 cols=[]
 for j in range(x.shape[1]):
  v=x[:,j];mx=np.max(abs(v))
  if mx==0:continue
  u=v/mx
  if np.ptp(u)<=64*np.finfo(float).eps:continue
  h=u-u.mean();cols.append(h/h.std())
 return np.column_stack(cols) if cols else np.empty((len(x),0))
def native_oracle(x):
 n,m=x.shape
 out={'TwoNN':None,'LevinaBickel':None,'PCA95':None}
 if m==0:return out
 dd=cdist(x,x);np.fill_diagonal(dd,np.inf);r=np.sort(dd,axis=1);radius=64*np.finfo(float).eps*np.max(np.ptp(x,axis=0))
 ok=(r[:,0]>radius)&(r[:,1]>r[:,0])&np.isfinite(r[:,1])
 v=np.sort(r[ok,1]/r[ok,0]);v=np.log(v);N=len(v)
 if N>=15:
  k=max(10,int(round(.9*N)));y=-np.log(1-np.arange(1,k+1)/(N+1));xx=v[:k];den=xx@xx
  if den>1e-12:
   d=float(xx@y/den)
   if not(d>4*m and np.median(v)<math.log(2)/(4*m)):out['TwoNN']=d
 k=10;R=r[:,:k];ok=np.isfinite(R).all(1)&(R[:,0]>radius)&(R[:,-1]>radius);rr=R[ok]
 if len(rr)>=10:
  logs=np.log(rr[:,-1,None]/rr[:,:-1]);iv=logs.mean(1);tol=64*np.finfo(float).eps*np.maximum(1,np.max(abs(logs),axis=1));good=iv>tol
  if sum(good)>=5 and 2*sum(good)>len(iv):
   d=float(np.median(1/iv[good]))
   if not(d>4*m and np.median(iv[good])<1/(4*m)):out['LevinaBickel']=d
 if m>=2:
  h=x-x.mean(0);ev=np.linalg.eigvalsh(h.T@h)[::-1];ev=np.maximum(ev,0)
  if ev.sum()>0:out['PCA95']=int(np.searchsorted(np.cumsum(ev/ev.sum()),.95)+1)
 return out
def f3_oracle(x,theiler=0):
 n,m=x.shape;z=std(x);out={'TwoNN':None,'LevinaBickel':None,'PCA95':None}
 if not z.shape[1]:return out
 dd=cdist(z,z);i=np.arange(n);dd[abs(i[:,None]-i[None,:])<=theiler]=np.inf;r=np.sort(dd,axis=1)
 ok=np.isfinite(r[:,:2]).all(1)&(r[:,0]>0)&(r[:,1]>r[:,0]);v=np.sort(np.log(r[ok,1])-np.log(r[ok,0]))
 if len(v)>=max(8,math.ceil(n/2)) and np.median(v)*m>=.05:
  rank=(np.arange(len(v))+.5)/len(v);k=(rank>=.1)&(rank<=.9);xx=v[k];y=-np.log1p(-rank[k])
  if xx@xx>0:out['TwoNN']=float(xx@y/(xx@xx))
 k=10;d=r[:,:k];ok=np.isfinite(d).all(1)&(d[:,0]>0);rr=d[ok];s=(np.log(rr[:,-1,None])-np.log(rr[:,:-1])).sum(1);s=s[s>64*np.finfo(float).eps*k]
 if len(s)>=max(8,math.ceil(n/2)):
  v=(k-1)/s.mean()
  if not(v>4*m and np.median(s)<(k-1)/(4*m)):out['LevinaBickel']=float(v)
 if z.shape[1]==1:out['PCA95']=1.
 else:
  ev=np.linalg.eigvalsh(z.T@z)[::-1];ev=np.maximum(ev,0);r=ev/ev.sum();cs=np.cumsum(r);idx=np.searchsorted(cs,.95)
  out['PCA95']=float(idx+(.95-(cs[idx-1] if idx else 0))/r[idx])
 return out
def nz(x):
 v=x-x[0];v=v/max(abs(v));return (v-v.mean())/v.std()
def main():
 p=argparse.ArgumentParser();p.add_argument('core',type=Path);p.add_argument('raw',type=Path);p.add_argument('measurements',type=Path);p.add_argument('result',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
 count=0
 def ck(v):
  nonlocal count
  assert v;count+=1
 ck(hashlib.sha256(a.core.read_bytes()).hexdigest()==CORE_SHA)
 raw=np.load(a.raw,allow_pickle=False);fresh=build()
 for k in raw.files:ck(np.array_equal(raw[k],fresh[k],equal_nan=True) if np.issubdtype(raw[k].dtype,np.number) else np.array_equal(raw[k],fresh[k]))
 rows=json.loads(a.measurements.read_text());result=json.loads(a.result.read_text())
 ck(len(rows)==40);ck(len(set(raw['group']))==40)
 mismatches=[];comparisons=collections.Counter();max_diff=collections.defaultdict(float);fields=collections.Counter()
 def compare(expected,actual,context):
  for field,v in expected.items():
   p=actual[field];observed=p.get('dimension_95') if field=='PCA95' and context[-1].startswith('F3') else p.get('value')
   label=context[-1]+'_'+field
   if v is None or observed is None:equal=v is None and observed is None;err=None
   else:err=abs(v-observed);equal=err<=1e-8*max(1,abs(v));max_diff[label]=max(max_diff[label],err)
   comparisons[label,'match' if equal else 'mismatch']+=1
   if not equal:mismatches.append({'context':context,'field':field,'oracle':v,'actual':observed,'absolute_difference':err})
   # Quantization can alter exact neighbor tie numerics; do not force parity
   # when oracle distance implementation orders tied representable neighbors
   # differently. All nonquantized comparisons should match.
   if 'quant' not in context:ck(equal)
 for i,row in enumerate(rows):
  D=row['D'];delta=row['delta'];ck(row['group']==i);ck(D==raw['D'][i])
  for n in SCALES:
   for kind in ('clean','gain','quant','noise'):
    c=row['clouds'][str(n)][kind];x=raw[kind][i,:n];z=std(x)
    ck(c['active_standardized']==z.shape[1]);compare(native_oracle(x),c['native_raw'],[i,n,kind,'native_raw']);compare(native_oracle(z),c['native_std'],[i,n,kind,'native_std']);compare(f3_oracle(x),c['F3_raw'],[i,n,kind,'F3_raw'])
    if kind in ('gain','quant'):
     inv=x/raw['gains'][i];compare(native_oracle(inv),c['native_inverse'],[i,n,kind,'native_inverse']);compare(f3_oracle(inv),c['F3_inverse'],[i,n,kind,'F3_inverse'])
     if kind=='gain':ck(np.max(abs(inv-raw['clean'][i,:n]))<1e-14)
    if kind=='noise':
     active=np.ptp(x,axis=0)>2*delta;ck(c['resolution_active']==np.flatnonzero(active).tolist());ck(sum(active)==D)
     compare(f3_oracle(x[:,active]),c['F3_filtered'],[i,n,kind,'F3_filtered']);compare(native_oracle(x[:,active]),c['native_filtered'],[i,n,kind,'native_filtered'])
     ck(c['F3_hidden']==c['F3_raw'])
    if kind=='clean':
     for th in (2,6):compare(f3_oracle(x,th),c['F3_Theiler'+str(th)],[i,n,kind,'F3_Theiler'+str(th)])
   ck(np.array_equal(np.sort(raw['series'][i,0,:n]),np.sort(raw['series'][i,2,:n])))
   for view,b in row['series'][str(n)].items():
    for backend in ('native','f3'):
     rec=b[backend];ck(len(rec['fields'])==29)
     for f,x in rec['fields'].items():
      fields[backend,x['status']]+=1;ck(set(x)=={'value','status','quantity_type','unit','h8_class'})
      if f in rec['alignment']:
       y=rec['alignment'][f];ck(y['value']==x['value']);ck(y['field_status']==x['status']);ck(y['cross_backend_estimand_equivalence']=='NOT_ESTABLISHED')
     for f,grid in rec['reference_grid'].items():
      cx=rec['alignment'][f];d=cx['value'];diag=cx['embedding_dimension_check'] or {};m=diag.get('ambient_dimension')
      ck(len(grid)==10)
      for r in grid:
       expected=type(m) is int and d is not None and cx['field_status'].startswith('AVAILABLE') and not diag.get('numerical_bound_conflict') and d>0 and r['R']<=m
       ck((r['offset_d_minus_R'] is not None)==expected)
       if expected:ck(abs(r['offset_d_minus_R']-(d-r['R']))<1e-15)
    ck(set(b['native']['fields'])==set(b['f3']['fields']))
  for probe in row['Takens_probes']:
   n=len(raw['series'][i,0]);m=probe['m'];tau=probe['tau'];z=nz(raw['series'][i,0]);h=z[np.arange(n-(m-1)*tau)[:,None]+np.arange(m)[None,:]*tau]
   ck(len(h)==probe['vectors']);ck(hashlib.sha256(np.ascontiguousarray(h).tobytes()).hexdigest()==probe['geometry_sha256'])
   compare(native_oracle(h),probe['native_raw'],[i,m,'takens','native_raw'])
   compare(native_oracle(std(h)),probe['native_std'],[i,m,'takens','native_std'])
   compare(f3_oracle(h,0),probe['F3_Theiler0'],[i,m,'takens','F3_Theiler0'])
   compare(f3_oracle(h,2),probe['F3_Theiler2'],[i,m,'takens','F3_Theiler2'])
 # Reconstruct paired gates independently by group bootstrap.
 held=[r for r in rows if r['split']=='HELD']
 for kind,b,a0 in [('gain','native_raw','native_inverse'),('noise','F3_raw','F3_filtered')]:
  for f in ('TwoNN','LevinaBickel'):
   rr=[r for r in held if kind!='noise' or r['D']<10]
   x=[r['clouds']['192'][kind][b][f]['value'] for r in rr];y=[r['clouds']['192'][kind][a0][f]['value'] for r in rr]
   d=np.array([abs(v-r['D'])-abs(w-r['D']) for r,v,w in zip(rr,x,y) if v is not None and w is not None]);rng=np.random.default_rng(1350208);ci=np.quantile(d[rng.integers(len(d),size=(4000,len(d)))].mean(1),[.05/8,1-.05/8])
   gate=result['gates'][kind+'_'+f];ck(abs(gate['gain']-d.mean())<1e-15);ck(np.array_equal(gate['bounds'],ci))
 dump(a.output,{'assertions':count,'field_status':{'|'.join(k):v for k,v in fields.items()},'oracle_comparisons':{'|'.join(k):v for k,v in comparisons.items()},'max_abs_difference':dict(max_diff),'mismatches':mismatches,'scope':'independent distance-functionals; quantized ties preserved; no physical inference'})
if __name__=='__main__':main()
