"""Independent frozen-coefficient reconstruction on fresh R1; no engine, no fitting."""
import pathlib,json,hashlib,math,collections
import numpy as np
P=pathlib.Path(__file__).resolve().parent;N=0
def ck(x):
 global N
 assert x;N+=1
def j(k):return json.loads((P/k).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def near(a,b):return np.allclose(a,b,atol=1e-12,rtol=1e-12,equal_nan=True)
def main():
 for row in (P/'FREEZE_R1.sha256').read_text().splitlines():
  h,k=row.split();ck(sha(P/k)==h)
 F=j('FIT_FROZEN.json');O=j('FEATURE_ORDER.json');A=j('DEV_DESIGN_AUDIT.json');q=j('FRESH_RESULTS.json');R=j('FRESH_RAW.json');old=json.loads((P.parent/'C/HELD/RAW.json').read_text())
 ck(len(R)==len(old)==64);ck(q['seed_namespace']==7403991 and q['phase']==1 and q['fit_sha256']==sha(P/'FIT_FROZEN.json'))
 ck(A['count']==94 and A['preps_equal']==3 and all(v['design_equal']and v['prediction_equal']for v in A['models'].values()))
 q7=collections.Counter();labels=[];unique=set()
 for i,r in enumerate(R):
  bits=[(i>>k)&1 for k in range(6)];labels.append(bits)
  ck(r['i']==i and r['phase']==1 and r['bits']==bits);o=r['oracle'];ck(o['confining']==bool(bits[0])and o['saturation_transfer']==bool(bits[1])and o['transition_index']==(128 if bits[2]else None));ck(o['q']==1+2*bits[4]and o['pole']==(.50,.97)[bits[3]] and near(o['lyapunov_continuous'],math.log(3)if bits[5]else 0))
  ck(len(r['raw_A'])==256 and len(r['raw_extra'])==len(r['raw_red'])==2 and all(len(x)==128 for x in r['raw_extra']+r['raw_red']));ck(len(r['qualified']['fields'])==29)
  h=hashlib.sha256(np.asarray(r['raw_A'],dtype='<f8').tobytes()).hexdigest();ck(h not in unique);unique.add(h)
  for v in r['quality']:q7[(v['type'],v['qualified']['status'])]+=1;ck(len(v['qualified']['fields'])==29)
  ck(not np.array_equal(r['raw_A'],old[i]['raw_A']))
 Y=np.array(labels);ck(np.all(Y.sum(0)==32))
 ck(q7=={('gap','REFUSED_PREFLIGHT'):2,('constant','REFUSED_PREFLIGHT'):2,('quantized','AVAILABLE_DESCRIPTIVE'):2,('clean','AVAILABLE_DESCRIPTIVE'):2})
 def row(r,arm):
  z={f'S{i}':v for i,v in enumerate(r['simple'])}
  for k,f in r['qualified']['fields'].items():z[k]=f['value']if f['status']in('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY')else None
  if arm!='none':z.update(r[arm])
  return z
 def arm(k):return 'red'if k in ('S_red','UniformRed','H7red')else 'extra'if k in ('S_extra','UniformExtra','H7extra','Chain')or k.startswith('Pseudo')else 'none'
 vals={a:[row(r,a)for r in R] for a in ('none','extra','red')}
 def field(v,p):
  if 'cat'in p:return [int(v==a)for a in p['cat']]+[int(v is None),int(v is not None and v not in p['cat'])]
  return [min(8,max(-8,(v-p['m'])/p['s']))if v is not None and p['s'] else 0,int(v is None)]
 derived={}
 for a in vals:
  derived[a]={k:np.array([field(r[k],p)for r in vals[a]],float)for k,p in F['prep'][a].items()}
 exact=0;metrics={};maxdiff=0.
 for k,v in F['models'].items():
  a=arm(k);order=O[k];ck(order[:11]==[f'S{i}'for i in range(11)]and order[11:]==sum(v['groups'],[]));X=np.column_stack([derived[a][f]*v['weights'][f]for f in order]);coef=np.asarray(v['ridge']['coef']);ck(X.shape[1]==coef.shape[0]);p=X@coef+np.asarray(v['ridge']['intercept']);p=np.asarray(F['chain_centroids'])[p.argmax(1)]if k=='Chain'else np.clip(p,0,1)
  arch=np.asarray(q['predictions'][k]);mx=np.max(abs(p-arch));maxdiff=max(mx,maxdiff);ck(near(p,arch));exact+=np.array_equal(p,arch)
  d=(Y-p)**2;report=q['results'][k];ck(near(d.mean(),report['brier'])and near(d.mean(0),report['axis_brier'])and np.array_equal(((p>=.5)!=Y).sum(0),report['errors']));metrics[k]=float(d.mean())
 ck(q['predictions']['H4']==q['predictions']['H5']==q['predictions']['H7core'])
 rr=np.random.default_rng(np.random.SeedSequence([7403001,100]));idx=rr.integers(64,size=(5000,64));gates={}
 for ref in ('UniformExtra','H7red','H7core','S_extra'):
  d=((Y-np.asarray(q['predictions'][ref]))**2-(Y-np.asarray(q['predictions']['H7extra']))**2).mean(1);w=int(sum(d>1e-12));l=int(sum(d<-1e-12));p=math.fsum(math.comb(w+l,k)/2**(w+l)for k in range(w,w+l+1))if w+l else 1.;ci=np.quantile(d[idx].mean(1),[.025,.975]);h=q['tests'][ref];ck(near([d.mean(),*ci,p,w,l],[h['gain'],*h['CI95'],h['p'],h['wins'],h['losses']]));gates[ref]=dict(gain=float(d.mean()),ci=ci.tolist(),p=p)
 hi=0
 for i,(ref,g) in enumerate(sorted(gates.items(),key=lambda x:x[1]['p'])):
  hi=max(hi,min(1,g['p']*(4-i)));g.update(holm=hi,passed=bool(g['gain']>=.01 and g['ci'][0]>0 and hi<=.05));ck(g['passed']==q['tests'][ref]['passed']and near(hi,q['tests'][ref]['holm']))
 out=dict(assertions=N,groups=len(R),unique_fresh_vs_R0=len(unique),predictions=len(F['models'])*64*6,models=len(F['models']),exact_models=exact,max_abs_prediction_difference=float(maxdiff),gates=gates,qualification={':'.join(k):v for k,v in q7.items()},pseudo_count_equal_or_better=sum(metrics[f'Pseudo{i:02}']<=metrics['H7extra']for i in range(16)),scope='Fresh R1 frozen coefficients and explicit feature order; independent validation within same factorial generator, no refit and no universal claim.')
 (P/'AUDIT_R1.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('Independent audit',N,'checks')
if __name__=='__main__':main()
