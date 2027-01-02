"""Matched embedding/measurement controls using actual V3.6.4 primitives."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,json,math,sys,importlib.util,warnings
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from collections import defaultdict,Counter
import numpy as np
SHA='d78ab009da529acaa4314c6780284ee75a9424d6ebd9e9b67fb5fefc3f39a83d'
SEED=12808127
CORE=None
def init(path):
 global CORE
 sp=importlib.util.spec_from_file_location('tlog_h',str(path));CORE=importlib.util.module_from_spec(sp);sys.modules[sp.name]=CORE;sp.loader.exec_module(CORE)
def clean(x):
 if isinstance(x,np.generic):x=x.item()
 return x if x is None or type(x) in (str,int,bool) or type(x)==float and math.isfinite(x) else None
def f3(P,theiler,k):
 with warnings.catch_warnings():
  warnings.simplefilter('ignore');tw=clean(CORE.f3_twonn_dimension(P,theiler));v=CORE.s47_f3_levina_bickel_detail(P,k=k,theiler=theiler)
 return dict(TwoNN=tw,LevinaBickel=clean(v['value']),LBstatus=v['status'],LBraw=clean(v['raw_dimension_before_model_guard']),points=int(v['points_after_subsampling']))
def native(P,k):
 with warnings.catch_warnings():
  warnings.simplefilter('ignore');a=CORE.two_nn_points_detail(P);b=CORE.levina_bickel_cloud_detail(P,k=k)
 return dict(TwoNN=clean(a['value']),LevinaBickel=clean(b['value']),LBstatus=b['status'],LBraw=clean(b.get('raw_dimension_before_model_guard')),points=len(P),TwoNNstatus=a['status'])
def group(g):
 rng=np.random.default_rng(SEED+g);white=rng.normal(size=1024);ar=np.empty(1024);ar[0]=rng.normal();eps=rng.normal(size=1023)*np.sqrt(1-.9**2)
 for i in range(1,1024):ar[i]=.9*ar[i-1]+eps[i-1]
 phase=rng.uniform(0,2*np.pi);circle=np.sin(phase+np.sqrt(2)/3*np.arange(1024));noisy=circle+.08*rng.normal(size=1024)
 rows=[];sources=[];battery=[]
 for n in [128,512]:
  for cad in [1,2]:
   xx={'white':white[:n*cad:cad],'AR':ar[:n*cad:cad],'circle':circle[:n*cad:cad],'noisy_circle':noisy[:n*cad:cad]}
   for name in ['AR','noisy_circle']:
    a=xx[name];xx[name+'_perm']=rng.permutation(a);xx[name+'_iaaft']=CORE.f3_iaaft_surrogate(a,rng,max_iter=25)
   for name,x in xx.items():
    source=name.split('_perm')[0].split('_iaaft')[0];base=xx[source]
    spectral=float(np.linalg.norm(np.abs(np.fft.rfft(x))-np.abs(np.fft.rfft(base)))/np.linalg.norm(np.abs(np.fft.rfft(base))))
    marginal=bool(np.array_equal(np.sort(x),np.sort(base)))
    sources.append(dict(g=g,n=n,cadence=cad,name=name,marginal_exact=marginal,spectral_error=spectral,values=x.tolist()))
    for m in [2,4,6,8]:
     for tau in [1,4]:
      cloud,me,te=CORE.f3_takens_embed(x,m=m,tau=tau);k=min(10,max(4,len(cloud)//10));stride=int(CORE.f3_subsample_cloud(cloud,420)[1])
      for wtype,w in [('base',min(6,te)),('overlap',(me-1)*te)]:
       r=f3(cloud,w,k)
       rows.append(dict(g=g,n=n,cadence=cad,name=name,m=m,tau=tau,actual_m=me,actual_tau=te,w=w,wtype=wtype,k=k,stride=stride,nvectors=len(cloud),backend='f3',**r))
      if n==512 and cad==1 and tau==1:
       rows.append(dict(g=g,n=n,cadence=cad,name=name,m=m,tau=tau,actual_m=me,actual_tau=te,w=0,wtype='native_no_theiler',k=k,stride=1,nvectors=len(cloud),backend='native',**native(cloud,k)))
    if n==512 and cad==1 and name in ['white','AR','noisy_circle']:
      for backend,m in [('native',6),('f3',6),('f3',8)]:
       with warnings.catch_warnings():
        warnings.simplefilter('ignore');b=CORE.s57_qualified_battery(x,backend=backend,m_embed=m,order='ordered_time',dt=1.,clock_provenance='synthetic index')
       out={}
       for key in ['TwoNN','LevinaBickel']:
        a=b['fields'][key];s=a['known_support'];out[key]=dict(value=clean(a['value']),status=a['status'],m=s.get('m'),tau=s.get('tau'),vectors=s.get('vectors',s.get('n_vectors')),bound=a['embedding_dimension_check'])
        if backend=='f3':
         z=CORE.f3_zscore_1d(x);tt=max(1,min(CORE.f3_estimate_delay_lag(z,12),10))
         c,mm,tt=CORE.f3_takens_embed(z,max(2,min(m,6 if key=='TwoNN' else 8)),tt)
         got=clean(CORE.f3_twonn_dimension(c,max(1,min(6,tt)))) if key=='TwoNN' else clean(CORE.s47_f3_levina_bickel_detail(c,k=min(10,max(4,len(c)//10)),theiler=max(1,min(6,tt)))['value'])
         out[key]['primitive_match']=got==out[key]['value'] and mm==out[key]['m'] and tt==out[key]['tau']
         assert out[key]['primitive_match']
       battery.append(dict(g=g,name=name,backend=backend,m_requested=m,fields=out))
 spatial=[];spatial_inputs=[]
 for d in [1,2,3,4,6,8]:
    # Gaussian support full rank d, rotated isometrically into R^8.
    Q=np.linalg.qr(rng.normal(size=(8,d)))[0];x=rng.normal(size=(512,d))@Q.T
    spatial_inputs.append(dict(g=g,D=d,cloud=x.tolist()))
    for n in [128,512]:
       P=x[:n]
       for backend,fn in [('f3',lambda:f3(P,0,10)),('native',lambda:native(P,10))]:
          spatial.append(dict(g=g,D=d,n=n,ambient=8,backend=backend,**fn()))
 return rows,sources,battery,spatial,spatial_inputs
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def main(core,out):
 assert hashlib.sha256(core.read_bytes()).hexdigest()==SHA;out.mkdir(parents=True,exist_ok=True)
 rows=[];sources=[];bats=[];sp=[];spinputs=[]
 with ProcessPoolExecutor(max_workers=2,initializer=init,initargs=(core,)) as ex:
  for i,(r,s,b,p,pi) in enumerate(ex.map(group,range(6)),1):
    rows+=r;sources+=s;bats+=b;sp+=p;spinputs+=pi;print('groups',i,'rows',len(rows),flush=True)
 def agg(a):
    o={}
    for k in ['TwoNN','LevinaBickel']:
      x=[r[k] for r in a if r[k] is not None];o[k]=dict(available=len(x),n=len(a),median=float(np.median(x)) if x else None,above4=sum(v>4 for v in x),above_ambient=sum(r[k] is not None and r[k]>r.get('actual_m',r.get('ambient')) for r in a),near6_7=sum(6.2<=v<=7.2 for v in x))
    return o
 b=defaultdict(list)
 for r in rows:b[':'.join(str(r[k]) for k in ['name','n','cadence','m','tau','backend','wtype'])].append(r)
 sb=defaultdict(list)
 for r in sp:sb[f"{r['D']}:{r['n']}:{r['backend']}"].append(r)
 summary={k:agg(a) for k,a in b.items()};spatial_summary={k:agg(a) for k,a in sb.items()}
 q=[r for r in rows if r['name']=='white' and r['n']==512 and r['cadence']==1 and r['tau']==1 and r['wtype']=='base' and r['backend']=='f3']
 qm={(r['g'],r['m']):r for r in q}
 g1=sum(qm[g,8]['LevinaBickel'] is not None and qm[g,8]['LevinaBickel']>4 for g in range(6))>=5 and sum(qm[g,2]['LevinaBickel'] is not None and qm[g,2]['LevinaBickel']<4 for g in range(6))>=5
 g2=all(sum(qm[g,8][k] is not None and qm[g,2][k] is not None and qm[g,8][k]>qm[g,2][k] for g in range(6))>=5 for k in ['TwoNN','LevinaBickel'])
 g3=all(spatial_summary['2:512:f3'][k]['median']<spatial_summary['8:512:f3'][k]['median'] for k in ['TwoNN','LevinaBickel'])
 ia=[r for r in sources if r['name'].endswith('_iaaft')];perm=[r for r in sources if r['name'].endswith('_perm')]
 g4=all(r['marginal_exact'] for r in perm+ia) and sum(r['spectral_error']<=.1 for r in ia)>=.8*len(ia)
 result=dict(core_sha256=SHA,rows=len(rows),spatial_rows=len(sp),battery_rows=len(bats),summaries=summary,spatial_summary=spatial_summary,gates={'G1':g1,'G2':g2,'G3':g3,'G4':g4},IAAFT=dict(n=len(ia),marginal_exact=sum(r['marginal_exact'] for r in ia),spectral_le_01=sum(r['spectral_error']<=.1 for r in ia),max_spectral_error=max(r['spectral_error'] for r in ia)),PERM=dict(n=len(perm),marginal_exact=sum(r['marginal_exact'] for r in perm)),battery=bats,scope='synthetic local dimension controls, embedding not physical D')
 dump(out/'results.json',result);dump(out/'rows.json',rows);dump(out/'sources.json',sources);dump(out/'spatial.json',sp);dump(out/'spatial_inputs.json',spinputs)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--core',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();main(a.core,a.out)
