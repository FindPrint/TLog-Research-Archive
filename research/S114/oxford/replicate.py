"""Oxford separate external method pilot. No NASA coefficient transfer."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,collections,hashlib,itertools,json,math,sys,warnings
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.io import loadmat
from scipy.signal import csd,welch
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H/'../root'))
import duel as d
s=d.s;core=s.core;FIELDS=s.FIELDS
SRC=Path(os.environ.get('OXFORD_MAT',H/'oxford.mat'))
CH=('V','T');N=(128,256,512);B=(0,1/16,1/8,1/4,1/2);K=(4,8,16)
def dump(n,o):s.dump(H/n,o)
def read(n):return s.read(H/n)
def load():
 assert s.sha(SRC.read_bytes())=='a8f0b928f4ea77d7ba98b97194b78cc77336f2338fee8b57573d043f0cf26781'
 a=loadmat(SRC,simplify_cells=True);row={};qual={}
 for c in range(1,9):
  cc=a[f'Cell{c}']
  for k in range(0,1500,100):
   r=cc.get(f'cyc{k:04d}')
   if r is None:qual[(c,k)]='ABSENT';continue
   r=r['C1dc'];t=np.ravel(r['t']).astype(float);q=np.ravel(r['q']).astype(float)
   if not (len(t)==len(q) and len(t)>1024 and np.isfinite(t).all() and np.isfinite(q).all()):qual[c,k]='NONFINITE';continue
   ts=(t-t[0])*86400.;cap=abs(float(q[-1]-q[0]));valid=True;why='OK'
   if cap<=0 or np.any(np.diff(ts)<=0) or np.max(np.diff(ts))>1.01 or ts[-1]<1023:valid=False;why='CLOCK_OR_CAPACITY_REFUSED'
   vs={}
   for ch,f in [('V','v'),('T','T')]:
    v=np.ravel(r[f]).astype(float)
    if len(v)!=len(t) or not np.isfinite(v).all():valid=False;why='SIGNAL_REFUSED'
    elif valid:vs[ch]=np.interp(np.arange(1024,dtype=float),ts,v)
   row[c,k]={'cap':cap,'valid':valid,'x':vs,'time_span_seconds':float(ts[-1]),'max_gap_seconds':float(np.max(np.diff(ts)))}
   qual[c,k]=why
 r=row[1,0];expected=740*r['time_span_seconds']/3600.;rel=abs(r['cap']-expected)/r['cap'];assert rel<=.02
 return row,qual,{'cell1_dev_capacity_mAh':r['cap'],'duration_s':r['time_span_seconds'],'constant_current_integral_mAh':expected,'relative_discrepancy':rel,'source_time_units':'MATLAB_serial_days_inferred_relative_only'}
def pairs(a):
 return [k for k in sorted(a) if k[1]<=1300 and a[k]['valid'] and (k[0],k[1]+100) in a and a[k[0],k[1]+100]['cap']>0]
def cb(v):
 with warnings.catch_warnings():
  warnings.simplefilter('ignore');r=core.s57_qualified_battery(v,backend='f3',order='ordered_time',dt=1.,clock_provenance='relative MATLAB serial-day conversion, fixed 1s interpolation')
 out={}
 for k,f in r['fields'].items():out[k]={'value':f['value'],'status':f['status'],'support':f.get('support_qualification'),'unit':f['unit'],'class':s.REG[k]['h8_class'],'temporal':f['temporal_qualification']}
 assert set(out)==set(FIELDS)
 return out,r['status']
def cds(x,y):
 opts=dict(fs=1,window='hann',nperseg=64,noverlap=32,detrend='constant',scaling='density')
 f,p=csd(x,y,**opts);_,q=csd(y,x,**opts);_,a=welch(x,**opts);_,b=welch(y,**opts)
 assert np.allclose(p,np.conj(q),rtol=1e-13,atol=1e-20)
 o={}
 for i,(lo,hi) in enumerate(zip(B,B[1:])):
  keep=(f>=lo)&((f<hi) if i<3 else (f<=hi));cross=p[keep];u=a[keep];v=b[keep]
  den=float(np.sqrt(u.sum()*v.sum()));rr=complex(cross.sum())/den if den>0 else None;good=(u>0)&(v>0);coh=float(np.mean(np.abs(cross[good])**2/(u[good]*v[good]))) if np.any(good) else None
  power=float(np.sum(np.abs(cross))*(f[1]-f[0]));assert rr is None or abs(rr)<=1+1e-12;assert coh is None or 0<=coh<=1+1e-12
  o.update({f'{i}:real':rr.real if rr is not None else None,f'{i}:imag':rr.imag if rr is not None else None,f'{i}:mod':abs(rr) if rr is not None else None,f'{i}:coh':coh,f'{i}:logcross':math.log(power) if power>0 else None})
 return o
def work(item):
 k,r=item;o={'key':k,'simple':{},'fields':{},'C8':{},'csd':{},'corr':{}}
 for n in N:
  vs={ch:r['x'][ch][-n:] for ch in CH}
  for ch,v in vs.items():
   a=f'{ch}:{n}';o['simple'][a]=s.simple(v);o['fields'][a],o['C8'][a]=cb(v)
  o['corr'][str(n)]=s.corr(vs['V'],vs['T'])
  o['csd'].update({f'{n}:{k}':v for k,v in cds(vs['V'],vs['T']).items()})
 return o
def features(k,a,m):
 c,t=k;r=a[k];past=a.get((c,t-100));pr=m.get((c,t-100));cur=m[k];ctx={'VB':r['cap'],'cycle':t,'prev_delta':r['cap']-past['cap'] if past and past['cap']>0 else None}
 o={'key':(c,t),'recipe':(c,), 'y':a[c,t+100]['cap']-r['cap'],'ctx':ctx,'classic':{},'full':{},'csd':{},'sign':{}}
 for cell,stats in cur['simple'].items():
  for n,v in stats.items():
   o['classic'][f'{cell}:{n}']=v;o['classic'][f'{cell}:{n}:delta']=s.diff(v,pr['simple'][cell][n]) if pr else None
 for cell,v in cur['corr'].items():
  o['classic'][f'corr:{cell}']=v;o['classic'][f'corr:{cell}:delta']=s.diff(v,pr['corr'][cell]) if pr else None
 for cell,fs in cur['fields'].items():
  ch,n=cell.split(':');i=N.index(int(n))
  for f,v in fs.items():
   val=s.value(v);pfx=f'{cell}:field:{f}';o['full'][pfx]=val;o['full'][pfx+':status']=v['status'];o['full'][pfx+':support']=v.get('support')
   o['sign'][pfx+':cut-delta']=s.diff(val,s.value(pr['fields'][cell][f])) if pr else None
   o['sign'][pfx+':scale-delta']=s.diff(val,s.value(cur['fields'][f'{ch}:{N[i-1]}'][f])) if i else None
 for n in N:
  for f in FIELDS:
   z=[o['sign'][f'{ch}:{n}:field:{f}:cut-delta'] for ch in CH];o['sign'][f'V:T:{n}:field:{f}:opposition']=int(np.sign(z[0])*np.sign(z[1])) if all(s.num(v) for v in z) else None
 for k,v in cur['csd'].items():o['csd'][k]=v;o['csd'][k+':delta']=s.diff(v,pr['csd'][k]) if pr else None
 return o
def score(a,m):
 rows=[features(k,a,m) for k in pairs(a)];tr=[r for r in rows if r['key'][0]<=4];te=[r for r in rows if r['key'][0]>4];w=d.weights(tr);y=np.array([r['y'] for r in tr]);z=np.array([r['y'] for r in te]);g=np.array([r['key'][0] for r in te]);gs=np.unique(g)
 C,D,cn,_=d.encode(tr,te,'ctx');res=d.context_oof(tr);blocks={f:d.encode(tr,te,k) for f,k in zip(d.FAM[:4],('classic','full','csd','sign'))}
 names=[];parts={};start=0
 for f in d.FAM[:4]:
  n=blocks[f][2];parts[f]=list(range(start,start+len(n)));names.extend(f+'|'+v for v in n);start+=len(n)
 X=np.concatenate([blocks[f][0] for f in d.FAM[:4]],axis=1);Y=np.concatenate([blocks[f][1] for f in d.FAM[:4]],axis=1)
 o={'status':'EXTERNAL_METHOD_PILOT_NOT_TRANSFER','pairs_dev':len(tr),'pairs_held':len(te),'held_cells':gs.tolist(),'pools':{f:len(parts[f]) for f in d.FAM[:4]},'checks':0,'scores':{},'primary':{},'selected':{},'batteries':len(m)*6,'fields':len(m)*6*29};pred={}
 def ck(x):assert bool(x);o['checks']+=1
 def record(label,p):
  ck(np.isfinite(p).all() and len(p)==len(z));err=np.abs(p-z);v=[float(np.mean(err[g==j])) for j in gs];o['scores'][label]={'mae_cell':float(np.mean(v)),'by_cell':v};pred[label]=p.tolist()
 def fitpred(label,col):
  ck(len(set(col))==len(col));xx=np.column_stack((C,X[:,col]));yy=np.column_stack((D,Y[:,col]))
  ck(xx.shape[1]==yy.shape[1]==C.shape[1]+len(col))
  for name in d.MODEL:record(label+'/'+name,d.model(name).fit(xx,y,sample_weight=w).predict(yy))
  o['selected'][label]=[names[i] for i in col]
 record('PERSIST',np.zeros(len(z)));fitpred('CONTEXT',[])
 for f in d.FAM[:4]:fitpred('ALL/'+f,parts[f])
 if min(o['pools'].values())<64:
  o['status']='NO_GO_MATCHED_MENU';return o,pred
 for seed in d.SEEDS:
  menus={f:[parts[f][i] for i in d.rankmenu([names[j] for j in parts[f]],seed,64,f)] for f in d.FAM[:4]}
  menus['MIX']=sum((m[:16] for m in menus.values()),[])
  for f,menu in menus.items():
   ck(len(menu)==len(set(menu))==64);ix=d.choose(X,names,menu,res,w,max(K))
   for k in K:fitpred(f'CAP64/{seed}/{f}/K{k}',ix[:k])
 summary={}
 for f in d.FAM:
  for k in K:
   for name in d.MODEL:
    r=np.array([o['scores'][f'CAP64/{seed}/{f}/K{k}/{name}']['by_cell'] for seed in d.SEEDS]);summary[f'{f}/K{k}/{name}']={'mae':float(r.mean()),'by_cell':r.mean(axis=0).tolist(),'seed_mae':r.mean(axis=1).tolist()}
 for name in d.MODEL:
  a1=np.array(summary[f'CLASSIC/K8/{name}']['by_cell']);b1=np.array(summary[f'EST29/K8/{name}']['by_cell']);o['primary'][name]={'relative_gain':float((a1-b1).mean()/a1.mean()),'improved_cells':int(sum(a1>b1)),'passes':bool((a1-b1).mean()/a1.mean()>=.05 and sum(a1>b1)>=3)}
 o['summary']=summary;o['all_primary_pass']=all(x['passes'] for x in o['primary'].values());o['universal4']=False;o['transfer']=False
 # change held labels only, features and candidate support should remain identical.
 mut=[dict(r,y=r['y']+1000) for r in te];ck(np.array_equal(d.encode(tr,mut,'ctx')[1],D))
 for f,k in zip(d.FAM[:4],('classic','full','csd','sign')):ck(np.array_equal(d.encode(tr,mut,k)[1],blocks[f][1]))
 return o,pred
def main():
 p=argparse.ArgumentParser();p.add_argument('--jobs',type=int,default=5);p.add_argument('--suffix',default='');o=p.parse_args();a,q,t=load()
 keys=pairs(a);counts=collections.Counter(k[0] for k in keys)
 qual={'source_bytes':SRC.stat().st_size,'unit_witness_dev':t,'qualified_pairs':len(keys),'pairs_by_cell':dict(counts),'qualification':dict(collections.Counter(q.values()))}
 dump('qualification'+o.suffix+'.json',qual);print(qual,flush=True)
 assert sum(c<=4 and n>=6 for c,n in counts.items())>=3 and sum(c>4 and n>=6 for c,n in counts.items())>=3
 need=sorted(set(keys)|{(c,k-100) for c,k in keys if (c,k-100) in a and a[c,k-100]['valid']})
 with ProcessPoolExecutor(max_workers=o.jobs) as ex:
  rows=[]
  for i,r in enumerate(ex.map(work,[(k,a[k]) for k in need])):
   rows.append(r)
   if i%10==0:print(i+1,len(need),flush=True)
 m={tuple(r['key']):r for r in rows};dump('measurements'+o.suffix+'.json.gz',rows)
 out,pred=score(a,m);dump('results'+o.suffix+'.json',out);dump('private_predictions'+o.suffix+'.json.gz',pred)
 print(json.dumps({k:out[k] for k in ('status','pairs_dev','pairs_held','pools','batteries','fields','checks','primary')},indent=2),flush=True)
if __name__=='__main__':main()
