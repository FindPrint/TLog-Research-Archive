"""S73-A continuous forced dynamics, fixed equal-count acquisition."""
import os,sys,json,math,hashlib,itertools,importlib.util,warnings
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent
P=Path(os.environ.get('TLOG_SOURCE',str(R/'../root/input/TLog-Research-Archive-a59e7494cd74aebc7088179cac8f352270916d67/TLog_V3_2_5_Universel_Candidate.py'))).resolve()
SHA='e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc'
assert hashlib.sha256(P.read_bytes()).hexdigest()==SHA
s=importlib.util.spec_from_file_location('tlog',P);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
NS=731000;F=('STABLE','DRIFT_NULL','DUFFING','ANHARMONIC','OSC_DRIVE','GATED_ALIAS','PENDULUM_TRANSFER')
H=(64,128,256);ARMS=('REDUNDANT','INTERLEAVED','INDEPENDENT');DT=.01;CUT=512;DTH=1.;CTH=.8
N=list(m.V25_BATTERY_NAMES);U=[n for n in N if n not in ('Hurst','SpectralDimension','SpectralDimensionBruteInfo','SpectralRegime')]
C4={k:[n for n in N if m._OBS_SUPPORT_REGISTRY[n]['class']==k] for k in ('C1','C2','C3','C4')}
C5={'curve':['Higuchi','Katz','Petrosian','Sevcik','BoxCounting'],'geometry':['CorrelationD2','InformationD1','TwoNN','LevinaBickel'],'complexity':['PCAIntrinsic95','LocalPCA','GraphDimension','MFA_Dim','LZ76_Witness','VisibilityGraph','FisherInfo'],'chaos_witness':['MaxLyapunov','PermutationEntropy','SampleEn'],'null_witness':['DFA_Dim','SpectralBeta','SpectralR2','SpectralDimension','SpectralDimensionBruteInfo','SpectralRegime','Hurst','HurstRS_Raw','MultifractalDeltaAlpha','SingularityFmax']}
assert [len(v) for v in C4.values()]==[7,5,6,11] and sorted(sum(C5.values(),[]))==sorted(N)
def rng(*a):return np.random.default_rng(np.random.SeedSequence([NS,*a]))
def write(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(m.clean_json(x),sort_keys=True,separators=(',',':'),allow_nan=False))
def hasharr(x):return hashlib.sha256(np.ascontiguousarray(x,dtype='<f8').tobytes()).hexdigest()
def simulate(role,f,g,branch=0):
 r=rng(role,f,g,0);gamma=float(r.uniform(.5,1.1));phase=float(r.uniform(0,2*np.pi));freq=float(r.uniform(.7,1.4));z0=float(r.choice([-1,1])*r.uniform(.5,1.9));x0=float(r.uniform(-.55,.3));v0=float(r.uniform(-.4,.6))
 onset=float(r.uniform(-.45,.55))
 if f in (2,3,6):
  x0=float(r.uniform(-.65,-.3)) if f==2 else float(r.uniform(-.2,.15));v0=float(r.uniform(-.12,.12));z0=float(r.choice([-1,1])*r.uniform(.45,2.25))
 if f<2:x0=float(r.uniform(-.15,.15));v0=float(r.uniform(-.12,.12));z0=float(r.uniform(-.045,.045))
 if f==5:x0=.2;v0=0.;z0=(1 if branch==0 else -1)*float(r.uniform(1.65,2.0));gamma=.7
 def drive(t):
  if f==4:return z0+.8*math.sin(freq*t+phase)
  return z0
 def grad(x):
  if f<2:return 1.5*x
  if f==2:return x*x*x-x
  if f in (3,4):return .65*x+.35*x*x*x
  if f==5:return .4*x+.1*x*x*x
  return .8*math.sin(x)
 def deriv(t,x,v):
  gate=(0 if f==5 and t<0 else 1) if f not in (2,3,6) else max(0.,min(1.,(t-onset)/.35))
  z=drive(t)*gate
  return v,-gamma*v-grad(x)+z
 out=np.empty((1025,3),float);x,v=x0,v0
 for i in range(len(out)):
  t=(i-CUT)*DT;out[i]=x,v,drive(t)
  if i==len(out)-1:break
  # At gated onset integrate last pre-cutoff step entirely with disabled drive.
  if f==5 and i==CUT-1:
   def d(t,x,v):return v,-gamma*v-grad(x)
  else:d=deriv
  a,b=d(t,x,v);c,e=d(t+DT/2,x+DT*a/2,v+DT*b/2);u,w=d(t+DT/2,x+DT*c/2,v+DT*e/2);j,k=d(t+DT,x+DT*u,v+DT*w)
  x+=DT*(a+2*c+2*u+j)/6;v+=DT*(b+2*e+2*w+k)/6
 return out,{'gamma':gamma,'z0':z0,'x0':x0,'v0':v0,'phase':phase,'freq':freq,'onset':onset}
def observation(role,f,g,latent,branch):
 n=len(latent);base=latent[:,0].copy()
 if f==1:
  # measurement-only drift; unchanged physical x
  t=np.arange(n)/CUT;base=base*(1+1.2*t)+.7*t*t
 noise=.065 if role==2 and f>=2 else .05
 obs=np.column_stack([base+noise*rng(role,f,g,1).normal(size=n),base+noise*rng(role,f,g,2).normal(size=n),latent[:,2]+noise*rng(role,f,g,3).normal(size=n)])
 return obs
def target(lat,h):
 future=lat[CUT:CUT+2*h+1]
 if future[0,0]>=DTH:return {'passage':None,'waypoint':None,'delay':None,'already_above':True,'cross_index':None,'censor':'PREEXISTING_ABOVE'}
 ix=np.flatnonzero(future[1:,0]>=DTH)
 if not len(ix):return {'passage':0,'waypoint':None,'delay':1.,'already_above':False,'cross_index':None,'censor':'RIGHT_CENSORED'}
 k=int(ix[0]+1);way=int(np.max(np.abs(future[:k,1]))>=CTH)
 return {'passage':1,'waypoint':way,'delay':k/(2*h),'already_above':False,'cross_index':k,'censor':'OBSERVED'}
def battery(x):
 with warnings.catch_warnings(record=True) as w:
  warnings.simplefilter('always');q=m.s57_qualified_battery(x,backend='f3',m_embed=6,tau_override=2,order='ordered_time')
 f=q['fields']
 # Compact but preserve all values/status/type/support qualification summary; source fully regenerable.
 return {'values':{n:f[n]['value'] for n in N},'status':{n:f[n]['status'] for n in N},'typed':{n:f[n]['quantity_type'] for n in N},'warnings':[str(z.message) for z in w]}
def group(role,f,g,compute=True):
 out=[]
 for branch in range(2 if f==5 else 1):
  lat,par=simulate(role,f,g,branch);obs=observation(role,f,g,lat,branch)
  views=[]
  for h in H:
   a=np.arange(CUT-2*h,CUT,2);b=a+1
   streams={'BASE':obs[a,0],'REDUNDANT':obs[a,1],'INTERLEAVED':obs[b,0],'INDEPENDENT':obs[a,2]}
   v={'h':h,'indices_even':a.tolist(),'indices_odd':b.tolist(),'hashes':{k:hasharr(x) for k,x in streams.items()},'target':target(lat,h)}
   if compute:v['batteries']={k:battery(x) for k,x in streams.items()}
   views.append(v)
  out.append({'branch':branch,'params':par,'latent_hash':hasharr(lat),'observation_hash':hasharr(obs),'observation_prefix_hash':hasharr(obs[:CUT]),'observation':obs[:CUT],'views':views})
 if f==5:
  assert np.array_equal(out[0]['observation'][:CUT,:2],out[1]['observation'][:CUT,:2])
 return {'identity':[NS,role,f,g],'family':F[f],'branches':out}
def collect(role,f,g,folder):
 write(folder/f'{role}_{f}_{g:03}.json',group(role,f,g));print(role,f,g,flush=True)
def summary(x):
 x=np.array(x);d=np.diff(x);z=x-x.mean()
 return [x.mean(),x.std(),x[0],x[-1],x[-1]-x[0],np.mean(abs(d)),np.mean(d*d),np.mean(x[:len(x)//2])-np.mean(x[len(x)//2:]),np.corrcoef(x[:-1],x[1:])[0,1],np.corrcoef(x[:-4],x[4:])[0,1],x.max(),x.min()]
def pack(gs,hi,arm,levels=None):
 X=[];V=[];M=[];cats=[];Y=[];ids=[];branches=[]
 for g in gs:
  for b in g['branches']:
   v=b['views'][hi];o=np.asarray(b['observation']);a=np.array(v['indices_even']);odd=np.array(v['indices_odd'])
   x=o[a,0];z=o[a,1] if arm=='REDUNDANT' else o[odd,0] if arm=='INTERLEAVED' else o[a,2]
   fusion=(x+z)/2 if arm=='REDUNDANT' else np.column_stack((x,z)).ravel() if arm=='INTERLEAVED' else x
   X.append(np.r_[summary(x),summary(z),summary(fusion),np.corrcoef(x,z)[0,1]])
   vals=[];ms=[];cs=[]
   for q in (v['batteries']['BASE'],v['batteries'][arm]):
    vals.extend([q['values'][n] if n!='SpectralRegime' else None for n in N]);ms.extend([q['values'][n] is not None for n in N]);cs.append(q['values']['SpectralRegime'])
   V.append(vals);M.append(ms);cats.append(cs)
   Y.append([[q['target']['passage'],q['target']['waypoint'],q['target']['delay']] for q in b['views']]);ids.append(g['identity']);branches.append(b['branch'])
 cats=np.array(cats,object)
 if levels is None:levels=sorted({str(v) for v in cats.ravel() if v is not None})
 cat=np.column_stack([(cats[:,i]==q).astype(float) for i in range(2) for q in levels]+[(cats[:,i]==None).astype(float) for i in range(2)])
 return {'X':np.array(X,float),'V':np.array(V,float),'M':np.array(M,float),'cat':cat,'Y':np.array(Y,float),'ids':ids,'branches':branches,'levels':levels}
def variants():
 d={'SIMPLE':{'meta':False,'blocks':[]},'META':{'meta':True,'blocks':[]},'ALL25':{'meta':True,'blocks':[U]}}
 for tag,G in [('H4',C4),('H5',C5)]:
  gu={k:[n for n in v if n in U] for k,v in G.items()}
  d[tag]={'meta':True,'blocks':list(gu.values())}
  for k,v in gu.items():
   d['ADD_'+tag+'_'+k]={'meta':True,'blocks':[v]};d['DROP_'+tag+'_'+k]={'meta':True,'blocks':[[n for n in U if n not in v]]}
 return d
def mat(p,v):
 base=np.c_[p['X'],p['M'],p['cat']] if v['meta'] else p['X']
 blocks=[b for b in v['blocks'] if b];cols=[N.index(n)+j*29 for block in blocks for n in block for j in (0,1)]
 w=np.r_[np.ones(base.shape[1]),[1/np.sqrt(len(blocks)*len(block)*2) for block in blocks for _ in range(2*len(block))]]
 return np.c_[base,p['V'][:,cols]],w
def prep(x):
 ok=np.isfinite(x);n=ok.sum(0);mu=np.divide(np.where(ok,x,0).sum(0),n,out=np.zeros(x.shape[1]),where=n>0);sd=np.sqrt(np.divide(np.where(ok,(x-mu)**2,0).sum(0),n,out=np.zeros_like(mu),where=n>0));g=(n>=5)&(sd>64*np.finfo(float).eps*np.maximum(1,abs(mu)));return mu,sd,g
def trans(x,mu,sd,g,w):
 g=np.array(g,bool);z=np.zeros_like(x);z[:,g]=np.where(np.isfinite(x[:,g]),np.clip((x[:,g]-np.asarray(mu)[g])/np.asarray(sd)[g],-10,10),0);return z*np.array(w)
def ridge(x,y):
 ok=np.isfinite(y);y=y[ok];x=x[ok]
 if len(y)<8:return {'status':'NON_ESTIMABLE_TARGET','coef':np.zeros(x.shape[1]),'bias':0.,'df':0,'n':len(y)}
 xm=x.mean(0);ym=y.mean();u,s,v=np.linalg.svd(x-xm,full_matrices=False);sq=s*s;rank=int(np.sum(s>max(1,s.max())*1e-12))
 if not rank:return {'status':'INTERCEPT','coef':np.zeros(x.shape[1]),'bias':ym,'df':0,'n':len(y)}
 lo=0.;hi=max(sq)*1e7
 for _ in range(70):
  a=(lo+hi)/2
  if np.sum(sq/(sq+a))>min(6,rank):lo=a
  else:hi=a
 a=max((lo+hi)/2,1e-15);b=v.T@((s/(sq+a))*(u.T@(y-ym)))
 return {'status':'FIT','coef':b,'bias':ym-xm@b,'df':float(np.sum(sq/(sq+a))),'n':len(y)}
def predict(M,Z):
 return np.column_stack([np.clip(Z@np.array(mo['coef'])+mo['bias'],.001,.999) if mo['status']!='NON_ESTIMABLE_TARGET' else np.full(len(Z),np.nan) for mo in M])
def groups(ids):
 keys=list(dict.fromkeys(tuple(k) for k in ids));return keys,[np.array([tuple(k)==v for k in ids]) for v in keys]
def avg(x,ix):
 return np.array([np.nanmean(x[i],axis=0) if np.any(np.isfinite(x[i])) else np.full(x.shape[1:],np.nan) for i in ix])
def mx(x,ix):return np.array([np.nanmax(x[i]) if np.any(np.isfinite(x[i])) else np.nan for i in ix])
def fit(train,cal):
 assert not list((R/'held').glob('*.json'));assert len(train)==120 and len(cal)==118
 assert all(v['target']['passage']==0 for g in cal if g['identity'][2]<2 for b in g['branches'] for v in b['views'])
 vs=variants();models={};cp={}
 for arm in ARMS:
  for hi,h in enumerate(H):
   pt=pack(train,hi,arm);pc=pack(cal,hi,arm,pt['levels'])
   for fi,f in enumerate(H):
    key=f'{arm}:{h}:{f}';models[key]={};cp[key]={}
    for name,v in vs.items():
     x,w=mat(pt,v);z,_=mat(pc,v);mu,sd,good=prep(x);xt=trans(x,mu,sd,good,w);xc=trans(z,mu,sd,good,w);M=[ridge(xt,pt['Y'][:,fi,i]) for i in range(3)]
     models[key][name]={'variant':v,'mu':mu,'sd':sd,'good':good,'w':w,'models':M,'levels':pt['levels']};cp[key][name]=predict(M,xc)[:,0]
 keys,ix=groups(pc['ids']);sel=np.array([k[2]<2 for k in keys]);calmax={}
 for arm in ARMS:
  for name in vs:
   v=np.nanmax(np.stack([z[name] for k,z in cp.items() if k.startswith(arm+':')]),axis=0);calmax[arm+':'+name]=mx(v,ix)[sel];assert len(calmax[arm+':'+name])==78
 write(R/'FIT.json',{'source':SHA,'models':models,'calmax':calmax,'train_ids':[g['identity'] for g in train],'cal_ids':[g['identity'] for g in cal],'variants':vs})
def evaluate(held,fo):
 preds={};Y=None
 for key,models in fo['models'].items():
  arm,hh,ff=key.split(':');hi=H.index(int(hh));fi=H.index(int(ff));pk=pack(held,hi,arm,next(iter(models.values()))['levels']);Y=pk['Y'];preds[key]={}
  for name,o in models.items():
   x,w=mat(pk,o['variant']);preds[key][name]=predict(o['models'],trans(x,o['mu'],o['sd'],o['good'],o['w']))
 keys,ix=groups(pk['ids']);fam=np.array([k[2] for k in keys]);truth=mx(Y[:,-1,0],ix)
 scores={};ss={};alert={}
 def rate(k,n):
  if not n:return None
  q=k/n;z=1.96;d=1+z*z/n
  return dict(k=int(k),n=int(n),rate=q,wilson95=[max(0,(q+z*z/(2*n)-z*np.sqrt(q*(1-q)/n+z*z/(4*n*n)))/d),min(1,(q+z*z/(2*n)+z*np.sqrt(q*(1-q)/n+z*z/(4*n*n)))/d)])
 for arm in ARMS:
  for name in fo['variants']:
   rows=[];detail={};prob=[]
   for key,d in preds.items():
    if not key.startswith(arm+':'):continue
    fi=H.index(int(key.split(':')[2]));y=Y[:,fi];p=d[name];loss=(y-p)**2;z=avg(loss,ix);rows.append(z[:,0]);valid=np.isfinite(y[:,0]);prob.append(p[:,0])
    b0=np.nanmean(z[:,0]);bw=np.nanmean(z[:,1]) if np.any(np.isfinite(z[:,1])) else None;delay=np.nanmean(avg(abs(y[:,2]-p[:,2]),ix))
    detail[key]={'passage_Brier':b0,'waypoint_Brier_conditional':bw,'delay_restricted_MAE':delay,'passage_truth_available':int(valid.sum()),'waypoint_truth_available':int(np.isfinite(y[:,1]).sum()),'pred_coverage':np.sum(valid&np.isfinite(p[:,0]))/max(1,valid.sum())}
   code=arm+':'+name;A=np.stack(rows);den=np.isfinite(A).sum(0);scores[code]=np.divide(np.nansum(A,axis=0),den,out=np.full(len(keys),np.nan),where=den>0)
   v=mx(np.nanmax(np.stack(prob),axis=0),ix);cal=np.asarray(fo['calmax'][code]);pv=(1+np.sum(cal[:,None]>=v[None,:],axis=0))/79;al=(pv<=.05)&np.isfinite(v);rr={F[i]:rate(np.sum(al&(fam==i)),np.sum(fam==i)) for i in range(7)}
   power=rate(np.sum(al&(truth==1)),np.sum(truth==1));coverage=float(np.mean(np.isfinite(v)))
   global_gate=all(rr[F[i]]['rate']<=.05 and rr[F[i]]['wilson95'][1]<=.1 for i in (0,1)) and power['rate']>=.5 and coverage>=.9
   ss[code]={'Brier':np.nanmean(scores[code]),'detail':detail,'global':{'families':rr,'power':power,'coverage':coverage,'gate':global_gate}}
   alert[code]={'p':pv,'score':v}
 gates=[];pairs=[('INDEPENDENT:SIMPLE','REDUNDANT:SIMPLE'),('INTERLEAVED:SIMPLE','REDUNDANT:SIMPLE'),('INDEPENDENT:ALL25','INDEPENDENT:META'),('INDEPENDENT:ALL25','REDUNDANT:ALL25')]
 for i,(a,b) in enumerate(pairs):
  d=scores[b]-scores[a];ok=np.isfinite(d);strata=[np.where(ok&(fam==j))[0] for j in range(7)];rr=rng(99,i);ii=np.hstack([rr.choice(z,(4000,len(z)),replace=True) for z in strata if len(z)])
  ci=np.percentile(d[ii].mean(1),[2.5,97.5]);wins=int(np.sum(d[ok]>0));loss=int(np.sum(d[ok]<0));n=wins+loss;pval=sum(math.comb(n,k) for k in range(wins,n+1))/2**n if n else 1
  by={F[j]:np.nanmean(d[fam==j]) if np.any(np.isfinite(d[fam==j])) else None for j in range(7)}
  gates.append({'candidate':a,'baseline':b,'gain':np.mean(d[ok]),'CI95':ci,'p':pval,'coverage':np.mean(ok),'by_family':by})
 running=0
 for i,j in enumerate(sorted(range(4),key=lambda j:gates[j]['p'])):
  g=gates[j];running=max(running,min(1,(4-i)*g['p']));g['holm']=running;g['pass']=bool(g['gain']>=.01 and g['CI95'][0]>0 and running<.05 and g['coverage']>=.9 and g['by_family']['PENDULUM_TRANSFER'] is not None and g['by_family']['PENDULUM_TRANSFER']>=0 and ss[g['candidate']]['global']['gate'])
 # exact alias comparison from all future horizons; redundant/interleaved x identical pre-cutoff across branches.
 alias={}
 for arm in ARMS:
  for name in fo['variants']:
   maxdiff=0.;ct=0
   for key,z in preds.items():
    if not key.startswith(arm+':'):continue
    p=z[name]
    for j,k in enumerate(keys):
     if k[2]==5:
      q=p[ix[j]];maxdiff=max(maxdiff,float(np.nanmax(abs(q[0]-q[1]))));ct+=1
   alias[arm+':'+name]={'pairs_grid':ct,'max_prediction_difference':maxdiff}
 write(R/'SUMMARY.json',{'scores':ss,'gates':gates,'alias':alias,'group_ids':keys,'truth_passage_long':truth,'truth_availability_by_horizon':np.sum(np.isfinite(Y),axis=0),'truth_positive_by_horizon':np.nansum(Y[:,:,:2],axis=0),'trajectory_count':len(Y),'group_count':len(keys)})
 write(R/'PREDICTIONS.json',{'ids':pk['ids'],'branches':pk['branches'],'truth':Y,'predictions':preds,'alerts':alert})
def load(folder):return [json.loads(p.read_text()) for p in sorted((R/folder).glob('*.json'))]
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='group':collect(int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),Path(sys.argv[5]))
 elif cmd=='fit':fit(load('train'),load('cal'))
 elif cmd=='evaluate':evaluate(load('held'),json.loads((R/'FIT.json').read_text()))
