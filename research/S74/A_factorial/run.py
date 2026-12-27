"""S74-A: exact controlled map/observation witnesses, seven roles not taxonomy."""
import os,sys,json,math,hashlib,itertools,importlib.util,warnings
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent;P=Path(os.getenv('TLOG_SOURCE',str(R/'../../s73/root/kit/TLog_V3_2_5_Universel_Candidate.py'))).resolve()
SHA='e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc';assert hashlib.sha256(P.read_bytes()).hexdigest()==SHA
s=importlib.util.spec_from_file_location('tlog',P);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
NS=741000;H=(64,128,256);F=('IID','FAST','SLOW','FAST_BORDER','SLOW_BORDER','PERIOD','MODULO_ALIAS','WALK_TRANSFER')
N=list(m.V25_BATTERY_NAMES);U=[n for n in N if n not in ('Hurst','SpectralDimension','SpectralDimensionBruteInfo','SpectralRegime')]
C4={c:[n for n in N if m._OBS_SUPPORT_REGISTRY[n]['class']==c] for c in ('C1','C2','C3','C4')}
assert list(map(len,C4.values()))==[7,5,6,11]
A=('bounded_generator','rough_observation','border_event','slow_return','q3_sources','positive_tangent','compact_deterministic_chaos')
TYPED={'curve':['Higuchi','Katz','Petrosian','Sevcik','BoxCounting'],'geometry':C4['C2']+['LevinaBickel'],'complexity':[n for n in U if n not in (set(C4['C2'])|{'Higuchi','Katz','Petrosian','Sevcik','BoxCounting','LevinaBickel','MaxLyapunov'})],'chaos_only':['MaxLyapunov']}
assert set(sum(TYPED.values(),[]))==set(U)
def rng(*a):return np.random.default_rng(np.random.SeedSequence([NS,*a]))
def write(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(m.clean_json(x),sort_keys=True,separators=(',',':'),allow_nan=False))
def hasharr(x):return hashlib.sha256(np.ascontiguousarray(x,dtype='<f8').tobytes()).hexdigest()
def latent(role,f,g):
 r=rng(role,f,g,0);q=1 if g%2==0 else 3;n=512;t=np.arange(n);a=None;event=None;b=None
 if f in (1,2,3,4):a=.55 if f in (1,3) else .97;event=int(r.integers(260,490)) if f in (3,4) else None
 if f==6:b=2 if role!=2 else 3
 all=[];digits=[]
 for i in range(q):
  z=rng(role,f,g,10+i)
  if f==0:x=z.uniform(-1,1,size=n)
  elif f in (1,2,3,4):
   x=np.empty(n);x[0]=z.uniform(-.2,.2);eps=z.uniform(-.18,.18,size=n)
   for j in range(1,n):x[j]=a*x[j-1]+(1-a)*((.7 if event is not None and j>=event else 0)+eps[j])
  elif f==5:x=z.choice([-1.,1.])*(-1.)**t
  elif f==6:
   dig=z.integers(0,b,size=896).tolist();den=b**896;num=int(''.join(map(str,dig)),b);u=[]
   for j in range(n):u.append(num/den);num=(b*num)%den
   x=np.asarray(u);digits.append({'initial_digits_sha':hashlib.sha256(bytes(dig)).hexdigest(),'base':b})
  else:x=.04*np.cumsum(z.choice([-1.,1.],size=n))
  all.append(x)
 X=np.column_stack(all);w=r.normal(size=q);w/=np.linalg.norm(w)
 return X,w,{'q':q,'a':a,'event':event,'base':b,'digits':digits}
def probe_delta(X,w,meta,f,start):
 # True perturbation of first latent source by +.04; subsequent same innovations.
 k=np.arange(8);a=meta['a']
 if f in (1,2,3,4):d=.04*a**k
 elif f==6:
  u=X[start,0];b=meta['base'];d=((u+.04)*(b**k))%1-(u*(b**k))%1
 elif f==7:d=np.full(8,.04)
 else:d=np.r_[.04,np.zeros(7)]
 return d*w[0]
def battery(x):
 with warnings.catch_warnings(record=True) as w:
  warnings.simplefilter('always');r=m.s57_qualified_battery(x,backend='f3',m_embed=6,tau_override=2,order='ordered_time')
 f=r['fields'];return {'values':{n:f[n]['value'] for n in N},'status':{n:f[n]['status'] for n in N},'types':{n:f[n]['quantity_type'] for n in N},'warnings':[str(a.message) for a in w]}
def truth(meta,f,branch,rough,h):
 return [int(f!=7 and not(f==6 and branch==1)),int(rough),int(meta['event'] is not None and 256<=meta['event']<256+h),int(meta['a']>=.95) if meta['a'] is not None else None,int(meta['q']==3),int(f==6) if f in (1,2,3,4,6) else None,int(f==6 and branch==0)]
def group(role,f,g,compute=True):
 X,w,meta=latent(role,f,g);base=X@w;rows=[]
 for rough in (0,1):
  sigma=.01 if rough==0 else .25
  obs=base+sigma*rng(role,f,g,30+rough).normal(size=len(base));v=[]
  for hi,h in enumerate(H):
   start=256-h;x=obs[start:256];dp=probe_delta(X,w,meta,f,start)
   du=base[start:start+8]+sigma*rng(role,f,g,40+rough,hi).normal(size=8)
   pr=base[start:start+8]+dp+sigma*rng(role,f,g,50+rough,hi).normal(size=8)
   o={'h':h,'hash':hasharr(x),'probe_truth_response':dp,'base':x,'duplicate':du,'probe':pr}
   if compute:o['battery']=battery(x)
   v.append(o)
  # Two branches share EXACT values; physical boundedness and compact chaos labels differ.
  for branch in range(2 if f==6 else 1):
   rows.append({'rough':rough,'branch':branch,'views':v,'labels':[truth(meta,f,branch,rough,h) for h in H]})
 return {'identity':[NS,role,f,g],'family':F[f],'metadata':meta,'projected_latent_hash':hasharr(base),'rows':rows}
def collect(role,f,g,folder):
 write(folder/f'{role}_{f}_{g:03}.json',group(role,f,g));print(role,f,g,flush=True)
def refs(null):
 # Each reference library uses one view per group for a given roughness, independent groups.
 out={}
 for f in (0,1,5):
  gs=[g for g in null if g['identity'][2]==f];assert len(gs)==39
  for rough in (0,1):
   for hi,h in enumerate(H):
    out[f'{f}:{rough}:{h}']=[next(r for r in g['rows'] if r['rough']==rough)['views'][hi]['battery']['values'] for g in gs]
 return out
def rank(v,kind):
 if any(x is None for x in v):return None
 if kind=='category':
  sc=[-v.count(x) for x in v];return sum(x>=sc[0] for x in sc)/len(sc)
 a=np.asarray(v,float);order=np.argsort(a,kind='stable');p=np.empty(len(a),int);p[order]=np.arange(len(a));z=a[order];n=len(z)
 # n=40 even; leave-one median on n-1=39.
 med=np.where(p<n//2,z[n//2],z[n//2-1]);sc=abs(a-med);return np.mean(sc>=sc[0])
def rankrow(v,refs,h):
 out={}
 for f in (0,1,5):
  for rough in (0,1):
   k=f'{f}:{rough}:{h}';q=refs[k];o={}
   for n in N:
    a=[v[n]]+[z[n] for z in q];o[n]={'p':rank(a,'category' if n=='SpectralRegime' else 'numeric'),'available':sum(x is not None for x in a),'p_avail':rank([x is not None for x in a],'category')}
   out[k]=o
 return out
def simple(x):
 x=np.asarray(x);d=np.diff(x);return [x.mean(),x.std(),x.min(),x.max(),np.ptp(x),np.max(abs(x)),x[-1]-x[0],np.mean(abs(d)),np.mean(d*d),np.corrcoef(x[:-1],x[1:])[0,1],np.corrcoef(x[:-4],x[4:])[0,1],np.mean(x[len(x)//2:])-np.mean(x[:len(x)//2])]
def response(base,extra):
 d=np.asarray(extra)-np.asarray(base[:8]);ok=abs(d)>.02;sg=np.sign(d[ok]);qualified=len(sg)>=4 and np.all(sg==sg[0])
 slope=float(np.polyfit(np.arange(8)[ok],np.log(abs(d[ok])),1)[0]) if qualified else None
 return [d[0],d[-1],np.mean(abs(d)),np.std(d),float(ok.sum()),int(qualified),slope]
def pack(gs,hi,ref,levels=None):
 X=[];dup=[];probe=[];vals=[];mask=[];cats=[];ranks=[];rankmask=[];Y=[];ids=[];rough=[];branch=[]
 for g in gs:
  for r in g['rows']:
   v=r['views'][hi];b=v['battery'];X.append(simple(v['base']));dup.append(response(v['base'],v['duplicate']));probe.append(response(v['base'],v['probe']))
   vals.append([b['values'][n] if n!='SpectralRegime' else None for n in N]);mask.append([b['values'][n] is not None for n in N]);cats.append(b['values']['SpectralRegime'])
   rr=rankrow(b['values'],ref,H[hi]);z=[rr[k][n]['p'] for k in sorted(rr) for n in N];ranks.append(z);rankmask.append([x is not None for x in z])
   Y.append(r['labels']);ids.append(g['identity']);rough.append(r['rough']);branch.append(r['branch'])
 cats=np.array(cats,object)
 if levels is None:levels=sorted({str(x) for x in cats if x is not None})
 cat=np.column_stack([(cats==x).astype(float) for x in levels]+[(cats==None).astype(float)])
 return dict(X=np.array(X,float),dup=np.array(dup,float),probe=np.array(probe,float),V=np.array(vals,float),M=np.array(mask,float),cat=cat,ranks=np.array(ranks,float),rankmask=np.array(rankmask,float),Y=np.array(Y,float),ids=ids,rough=rough,branch=branch,levels=levels)
def variants():
 d={}
 def a(n,p='dup',meta=False,rank=False,mode='none',fields=None):d[n]={'probe':p,'meta':meta,'rank':rank,'mode':mode,'fields':fields}
 a('SIMPLE_DUP');a('SIMPLE_PROBE','probe');a('META','dup',True);a('ALL25','dup',True,False,'all')
 for n in ('H4','H5_LITERAL','H7_LITERAL'):a(n,'dup',True,False,'group')
 for n in ('H5_NULL','H7_NULL'):a(n,'dup',True,True,'group')
 a('PROBE_META','probe',True);a('PROBE_ALL_UNGROUPED','probe',True,False,'raw_all');a('H7_GROUP_PROBE','probe',True,False,'raw_group');a('H7_TYPED_PROBE','probe',True,False,'typed')
 for c,ns in C4.items():
  a('ADD_'+c,'dup',True,False,'fields',[n for n in U if n in ns]);a('DROP_'+c,'dup',True,False,'fields',[n for n in U if n not in ns])
 return d
def matrix(p,v):
 x=p['X'];z=p[v['probe']];mode=v['mode'];base=[x,z]
 if v['meta']:base.extend([p['M'],p['cat']])
 if v['rank']:base.extend([p['ranks'],p['rankmask']])
 base=np.column_stack(base);w=np.ones(base.shape[1])
 fields=U if mode in ('all','group','raw_all','raw_group','typed') else v['fields'] or []
 if fields:
  # C1 extent (x indices2..5), C4 measured response 7 features; same inputs in raw_all/group/typed.
  wm={}
  if mode in ('all','fields'):wm={n:1/np.sqrt(len(fields)) for n in fields}
  elif mode=='group':
   for block in C4.values():
    q=[n for n in block if n in U]
    for n in q:wm[n]=1/np.sqrt(4*len(q))
  elif mode=='raw_all':
   norm=4+7+len(U);w[[2,3,4,5]+list(range(x.shape[1],x.shape[1]+7))]=1/np.sqrt(norm);wm={n:1/np.sqrt(norm) for n in U}
  else:
   # six literal numeric/raw blocks; or typed chaos-only alternative. No duplicate columns.
   blocks=C4 if mode=='raw_group' else TYPED
   nb=2+len(blocks);w[[2,3,4,5]]=1/np.sqrt(nb*4);w[x.shape[1]:x.shape[1]+7]=1/np.sqrt(nb*7)
   for block in blocks.values():
    q=[n for n in block if n in U]
    for n in q:wm[n]=1/np.sqrt(nb*len(q))
  return np.c_[base,p['V'][:,[N.index(n) for n in fields]]],np.r_[w,[wm[n] for n in fields]]
 return base,w
def prep(x):
 ok=np.isfinite(x);n=ok.sum(0);mu=np.divide(np.where(ok,x,0).sum(0),n,out=np.zeros(x.shape[1]),where=n>0);sd=np.sqrt(np.divide(np.where(ok,(x-mu)**2,0).sum(0),n,out=np.zeros_like(mu),where=n>0));g=(n>=5)&(sd>64*np.finfo(float).eps*np.maximum(1,abs(mu)));return mu,sd,g
def trans(x,mu,sd,g,w):
 g=np.asarray(g,bool);z=np.zeros_like(x);z[:,g]=np.where(np.isfinite(x[:,g]),np.clip((x[:,g]-np.asarray(mu)[g])/np.asarray(sd)[g],-10,10),0);return z*np.asarray(w)
def ridge(x,y,cache):
 ok=np.isfinite(y);a=y[ok];xx=x[ok]
 if len(a)<8:return {'beta':np.zeros(x.shape[1]),'bias':0.,'df':0,'n':len(a),'status':'NON_ESTIMABLE'}
 key=ok.tobytes()
 if key not in cache:
  xm=xx.mean(0);u,s,vt=np.linalg.svd(xx-xm,full_matrices=False);cache[key]=xm,u,s,vt
 xm,u,s,vt=cache[key];rank=int(np.sum(s>max(1,s.max())*1e-12));sq=s*s;ym=a.mean()
 if not rank:return {'beta':np.zeros(x.shape[1]),'bias':ym,'df':0,'n':len(a),'status':'INTERCEPT'}
 lo=0.;hi=max(sq)*1e7
 for _ in range(70):
  z=(lo+hi)/2
  if np.sum(sq/(sq+z))>min(6,rank):lo=z
  else:hi=z
 z=max((lo+hi)/2,1e-15);beta=vt.T@((s/(sq+z))*(u.T@(a-ym)))
 return {'beta':beta,'bias':ym-xm@beta,'df':np.sum(sq/(sq+z)),'n':len(a),'status':'FIT'}
def pred(M,Z):return np.column_stack([np.clip(Z@np.asarray(o['beta'])+o['bias'],.001,.999) if o['status']!='NON_ESTIMABLE' else np.full(len(Z),np.nan) for o in M])
def groups(ids):
 keys=list(dict.fromkeys(tuple(k) for k in ids));return keys,[np.array([tuple(k)==q for k in ids]) for q in keys]
def avg(a,ix):return np.array([np.nanmean(a[i],axis=0) if np.any(np.isfinite(a[i])) else np.full(a.shape[1:],np.nan) for i in ix])
def mx(a,ix):return np.array([np.nanmax(a[i]) if np.any(np.isfinite(a[i])) else np.nan for i in ix])
def fit(train,cal,null):
 assert not list((R/'held').glob('*.json'));assert len(train)==112 and len(cal)==141 and len(null)==117
 ref=refs(null);write(R/'NULL_LIBRARY.json',ref);vs=variants();models={};calpred={}
 for hi,h in enumerate(H):
  pt=pack(train,hi,ref);pc=pack(cal,hi,ref,pt['levels'])
  for fi,f in enumerate(H):
   key=f'{h}:{f}';models[key]={};calpred[key]={}
   for name,v in vs.items():
    xt,w=matrix(pt,v);xc,_=matrix(pc,v);mu,sd,g=prep(xt);z=trans(xt,mu,sd,g,w);zc=trans(xc,mu,sd,g,w)
    cache={};M=[ridge(z,pt['Y'][:,fi,i],cache) for i in range(len(A))]
    models[key][name]={'variant':v,'mu':mu,'sd':sd,'good':g,'w':w,'models':M,'levels':pt['levels']};calpred[key][name]=pred(M,zc)[:,-1]
 keys,ix=groups(pc['ids']);sel=np.array([k[2]<3 for k in keys]);calmax={}
 for name in vs:
  calmax[name]=mx(np.nanmax(np.stack([z[name] for z in calpred.values()]),axis=0),ix)[sel];assert len(calmax[name])==117
 write(R/'FIT.json',{'source':SHA,'models':models,'calmax':calmax,'train_ids':[g['identity'] for g in train],'cal_ids':[g['identity'] for g in cal],'variants':vs})
def evaluate(held,fo,ref):
 preds={};Y=None
 for key,models in fo['models'].items():
  hi=H.index(int(key.split(':')[0]));fi=H.index(int(key.split(':')[1]));pk=pack(held,hi,ref,next(iter(models.values()))['levels']);Y=pk['Y'];preds[key]={}
  for name,o in models.items():
   x,w=matrix(pk,o['variant']);preds[key][name]=pred(o['models'],trans(x,o['mu'],o['sd'],o['good'],o['w']))
 keys,ix=groups(pk['ids']);fam=np.array([k[2] for k in keys]);scores={};summary={};alerts={}
 def rate(k,n):
  if not n:return None
  p=k/n;z=1.96;d=1+z*z/n
  return dict(k=int(k),n=int(n),rate=p,wilson95=[max(0,(p+z*z/(2*n)-z*np.sqrt(p*(1-p)/n+z*z/(4*n*n)))/d),min(1,(p+z*z/(2*n)+z*np.sqrt(p*(1-p)/n+z*z/(4*n*n)))/d)])
 for name in fo['variants']:
  rows=[];detail={};vals=[]
  for key,p in preds.items():
   fi=H.index(int(key.split(':')[1]));y=Y[:,fi];z=p[name];l=(y-z)**2
   rr=avg(np.nanmean(l,axis=1),ix);rows.append(rr);detail[key]={'Brier':np.nanmean(rr),'axis_Brier':np.nanmean(avg(l,ix),axis=0),'coverage':np.sum(np.isfinite(l))/np.sum(np.isfinite(y))}
   vals.append(z[:,-1])
  scores[name]=np.mean(rows,axis=0);mx0=np.nanmax(np.stack(vals),axis=0);g=mx(mx0,ix);cal=np.asarray(fo['calmax'][name]);pv=(1+np.sum(cal[:,None]>=g[None,:],axis=0))/118;al=pv<=.05
  rr={F[i]:rate(np.sum(al&(fam==i)),np.sum(fam==i)) for i in range(8)}
  # Paired alias: branch positives and negatives share one input, group alert must be the same; branch FPR equals power.
  power=rr['MODULO_ALIAS'];global_gate=all(rr[F[i]]['rate']<=.05 and rr[F[i]]['wilson95'][1]<=.1 for i in (0,1,2)) and power['rate']>=.5 and power['rate']<=.05
  summary[name]={'Brier':scores[name].mean(),'detail':detail,'global':{'families':rr,'compact_chaos_power':power,'lift_false_alert':power,'gate':global_gate}}
  alerts[name]={'p':pv,'max':g}
 pairs=[('SIMPLE_PROBE','SIMPLE_DUP'),('H7_GROUP_PROBE','PROBE_ALL_UNGROUPED'),('H5_NULL','H5_LITERAL'),('H7_TYPED_PROBE','H7_GROUP_PROBE')]
 gates=[]
 for i,(a,b) in enumerate(pairs):
  d=scores[b]-scores[a];r=rng(98,i);idx=np.hstack([r.choice(np.where(fam==j)[0],(4000,np.sum(fam==j)),replace=True) for j in range(8)]);ci=np.percentile(d[idx].mean(1),[2.5,97.5]);w=int(np.sum(d>0));l=int(np.sum(d<0));pval=sum(math.comb(w+l,k) for k in range(w,w+l+1))/2**(w+l) if w+l else 1
  gates.append({'candidate':a,'baseline':b,'gain':d.mean(),'CI95':ci,'p':pval,'by_family':{F[j]:d[fam==j].mean() for j in range(8)}})
 running=0
 for i,j in enumerate(sorted(range(4),key=lambda j:gates[j]['p'])):
  g=gates[j];running=max(running,min(1,(4-i)*g['p']));g['holm']=running;g['score_gate']=bool(g['gain']>=.005 and g['CI95'][0]>0 and running<.05 and g['by_family']['WALK_TRANSFER']>=0);g['full_gate']=g['score_gate'] and summary[g['candidate']]['global']['gate']
 exact={}
 for a,b in (('H4','H5_LITERAL'),('H4','H7_LITERAL'),('H5_NULL','H7_NULL')):
  exact[a+'='+b]=all(np.array_equal(z[a],z[b],equal_nan=True) for z in preds.values())
 # Preserve per-field null rank details for all 29 measured on held.
 nr=[]
 for g in held:
  for r in g['rows']:
   for hi,h in enumerate(H):nr.append({'id':g['identity'],'rough':r['rough'],'branch':r['branch'],'h':h,'ranks':rankrow(r['views'][hi]['battery']['values'],ref,h)})
 write(R/'NULL_RANKS.json',nr)
 write(R/'SUMMARY.json',{'scores':summary,'gates':gates,'exact_renames':exact,'group_count':len(keys),'row_count':len(Y),'label_defined':np.sum(np.isfinite(Y),axis=0),'label_positive':np.nansum(Y,axis=0),'group_ids':keys})
 write(R/'PREDICTIONS.json',{'ids':pk['ids'],'rough':pk['rough'],'branch':pk['branch'],'truth':Y,'predictions':preds,'alerts':alerts})
def load(folder):return [json.loads(p.read_text()) for p in sorted((R/folder).glob('*.json'))]
if __name__=='__main__':
 c=sys.argv[1]
 if c=='group':collect(int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),Path(sys.argv[5]))
 elif c=='fit':fit(load('train'),load('cal'),load('null'))
 elif c=='evaluate':evaluate(load('held'),json.loads((R/'FIT.json').read_text()),json.loads((R/'NULL_LIBRARY.json').read_text()))
