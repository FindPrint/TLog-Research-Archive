"""Independent S74-C-R1 review; no fit, import of campaign code, or new estimators."""
import pathlib,json,hashlib,math,collections
import numpy as np
from scipy.stats import binomtest
V=pathlib.Path(__file__).resolve().parent; B=V.parent/'C_R1'; R=V.parent/'C'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def j(p):return json.loads(p.read_text())
N=0
def ck(x):
 global N
 assert x;N+=1
for line in (B/'FREEZE_R1.sha256').read_text().splitlines():
 digest,path=line.split(maxsplit=1);ck(h(B/path)==digest)
ck((B/'FIT_FROZEN.json').read_bytes()==(R/'DEV/FIT.json').read_bytes())
ck((B/'run_R0.py').read_bytes()==(R/'run.py').read_bytes())
fit=j(B/'FIT_FROZEN.json');schema=j(B/'FEATURE_ORDER.json');dAudit=j(B/'DEV_DESIGN_AUDIT.json')
ck(len(fit['models'])==len(schema)==len(dAudit['models'])==94);ck(dAudit['refit'] is False)
def added(k):
 return 'red' if k in ['S_red','UniformRed','H7red'] else 'extra' if k in ['S_extra','UniformExtra','H7extra','Chain'] or k.startswith('Pseudo') else 'none'
def features(rows,context):
 output={}
 for k,w in fit['prep'][context].items():
  vals=[]
  for r in rows:
   if 'S'==k[0] and k[1:].isdigit():v=r['simple'][int(k[1:])]
   elif k in ['L_slope','L_shift','R_ac1','R_diff_norm']:v=r[context][k]
   else:
    q=r['qualified']['fields'][k];v=q['value'] if q['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY') else None
   if 'cat' in w:vals.append([float(v==c) for c in w['cat']]+[float(v is None),float(v is not None and v not in w['cat'])])
   else:vals.append([0. if v is None or w['s']==0 else min(8.,max(-8.,(v-w['m'])/w['s'])),float(v is None)])
  output[k]=np.array(vals)
 return output
def mat(k,features,lex=False):
 f=fit['models'][k];base=[f'S{i}' for i in range(11)];order=(sorted(base) if lex else base)+[p for g in f['groups'] for p in g]
 ck(schema[k]==base+[p for g in f['groups'] for p in g])
 ck(len(order)==len(set(order)));ck(set(order)==set(f['weights']))
 norms={q:1/math.sqrt(11*features[q].shape[1]) for q in base}
 for g in f['groups']:
  for q in g:norms[q]=1/math.sqrt(len(f['groups'])*len(g)*features[q].shape[1])
 ck(norms==f['weights'])
 X=np.concatenate([features[q]*norms[q] for q in order],axis=1)
 ck(X.shape[1]==len(f['ridge']['coef']))
 return X
def pred(k,X):
 v=fit['models'][k]['ridge'];p=X@np.array(v['coef'])+v['intercept']
 return np.array(fit['chain_centroids'])[p.argmax(1)] if k=='Chain' else np.clip(p,0,1)
dev=j(R/'DEV/RAW.json');r0=j(R/'HELD/RAW.json');fresh=j(B/'FRESH_RAW.json');post=j(B/'POSTHOC_RESULTS.json');res=j(B/'FRESH_RESULTS.json');old=j(R/'HELD/RESULTS.json')
ck(post['scope']=='POSTHOC_EXPOSED_HELD_SOFTWARE_CORRECTION_NOT_FRESH_CONFIRMATION');ck(post['original_held_SHA256']==h(R/'HELD/RAW.json'))
ck(res['scope']=='FRESH_INDEPENDENT_RESERVE_NO_REFIT');ck(res['seed_namespace']==7403991 and res['phase']==1)
ck(post['fit_sha256']==res['fit_sha256']==h(B/'FIT_FROZEN.json'))
# all raw arrays differ from previous exposed reserve; confirm exact known seeds from metadata/code
# independent replay of generating draws on fresh and both previous banks, not battery computation.
def sim(seed,phase,i):
 rng=np.random.default_rng(np.random.SeedSequence([seed,phase,i]));bit=[i//(2**k)%2 for k in range(6)]
 conf,sat,trans,slow,compl,chaos=bit; t=np.arange(256);u=t/256
 sign=rng.choice([-1.,1.]);p=rng.uniform(0,2*np.pi,8)
 l=(np.sin(2*np.pi*u*1.7+p[0]) if conf else sign*(3*u-1.5)) if phase==0 else (np.tanh(5*np.sin(2*np.pi*u*1.4+p[0])) if conf else sign*(3*u*u-1))
 driver=(1.9 if phase==0 else 2.4)*np.sin(2*np.pi*u*(3.1 if phase==0 else 4.7)+p[1]);s=np.tanh(driver) if sat else driver
 tpha=2*np.pi*(3 if phase==0 else 5)*u+p[2]+trans*2*np.pi*np.maximum(u-.5,0)*(4 if phase==0 else -2.5)
 tt=np.sin(tpha) if phase==0 else np.cos(tpha)+.25*np.sin(2*tpha)
 pole=([.25,.92] if phase==0 else [.50,.97])[slow];rr=np.empty(256);rr[0]=rng.normal()
 for z in range(1,256):rr[z]=pole*rr[z-1]+np.sqrt(1-pole*pole)*rng.normal()
 q=1+2*compl;f=[7.2,13.7,23.9] if phase==0 else [6.3,15.4,20.7]
 km=sum(np.cos(2*np.pi*u*f[z]+p[z+3]) for z in range(q))/np.sqrt(q)
 mod=2**53-111; mult=2+phase;a=int(rng.integers(1,mod));seq=[]
 for z in t:seq.append(a/mod);a=(mult*a)%mod
 ph=np.array(seq) if chaos else (p[7]/(2*np.pi)+t*(np.sqrt(2) if phase==0 else np.sqrt(5)))%1
 ch=2*np.sin(np.pi*ph)**2-1 if phase==0 else np.cos(2*np.pi*ph)
 c=rng.uniform(.65,1.35,6);b=np.vstack([l,s,tt,rr,km,ch]).T@c/np.sqrt(6)
 noise=.12 if phase==0 else .20;A=b+rng.normal(0,noise,256);idx=np.arange(1,256,2);e=rng.normal(0,noise,(2,128))
 return A,np.array([l[idx],rr[idx]])+e,np.array([b[idx],b[idx]])+e,bit
raw_compare={};seeds=set();statuses={}
for rows,seed,phase,scope in [(dev,7403001,0,'dev'),(r0,7403001,1,'r0'),(fresh,7403991,1,'fresh')]:
 ck(len(rows)==64);chk=0;Q=collections.Counter()
 for i,r in enumerate(rows):
  ck(r['i']==i and r['phase']==phase);ck((seed,phase,i) not in seeds);seeds.add((seed,phase,i))
  A,E,D,bit=sim(seed,phase,i);ck(bit==r['bits'])
  for name,x in [('raw_A',A),('raw_extra',E),('raw_red',D)]:ck(np.array_equal(x,r[name]));chk+=1
  ck(len(r['qualified']['fields'])==29)
  for q in r['quality']:
   typ=q['type'];status=q['qualified']['status'];Q[typ+':'+status]+=1;ck(len(q['qualified']['fields'])==29)
   if typ=='gap':ck(sum(x is None for x in q['values'])==4);ck(status=='REFUSED_PREFLIGHT')
   elif typ=='constant':ck(status=='REFUSED_PREFLIGHT')
   else:ck(status=='AVAILABLE_DESCRIPTIVE')
 ck(sum(Q.values())==8);raw_compare[scope]=chk;statuses[scope]=dict(Q)
ck(all(a['raw_A']!=b['raw_A'] for a,b in zip(r0,fresh)))
def audit_models(rows,reference,scope):
 fs={a:features(rows,a) for a in ['none','extra','red']};Y=np.array([r['bits'] for r in rows]);maxerr=0;wrong=0;probs={}
 for k in fit['models']:
  X=mat(k,fs[added(k)]);p=pred(k,X);probs[k]=p
  if scope=='dev':
   chk=hashlib.sha256(np.asarray(p,dtype='<f8').tobytes()).hexdigest()
   # Python scalar clip and NumPy matrix operations ought to match archive exactly.
   ck(chk==dAudit['models'][k]['pred_sha256'])
  else:
   q=np.array(reference['predictions'][k]);e=float(np.max(np.abs(q-p)));maxerr=max(maxerr,e);ck(e<1e-13)
   d=(p-Y)**2;v=reference['results'][k];ck(abs(d.mean()-v['brier'])<1e-13);ck(np.max(np.abs(d.mean(0)-v['axis_brier']))<1e-13);ck(np.array_equal(((p>=.5)!=Y).sum(0),v['errors']))
   if scope=='post':
    w=pred(k,mat(k,fs[added(k)],lex=True));ck(np.max(np.abs(w-np.array(old['predictions'][k])))<1e-13)
    wrong+=int(np.max(np.abs(w-p))>1e-10)
 ck(np.array_equal(probs['H4'],probs['H5']) and np.array_equal(probs['H4'],probs['H7core']))
 return {'max_abs_prediction_error':maxerr,'legacy_disordered_models_affected':wrong}
metrics={s:audit_models(x,y,s)for s,x,y in [('dev',dev,None),('post',r0,post),('fresh',fresh,res)]}
Y=np.array([r['bits'] for r in fresh]);boot=np.random.default_rng(np.random.SeedSequence([7403001,100])).integers(0,64,(5000,64))
gates={};pvals=[]
for k in ['UniformExtra','H7red','H7core','S_extra']:
 d=((Y-np.array(res['predictions'][k]))**2-(Y-np.array(res['predictions']['H7extra']))**2).mean(1);ci=np.quantile(d[boot].mean(1),[.025,.975]);pos=int((d>1e-12).sum());neg=int((d<-1e-12).sum());p=float(binomtest(pos,pos+neg,.5,alternative='greater').pvalue) if pos+neg else 1.;gates[k]={'gain':float(d.mean()),'CI95':ci.tolist(),'wins':pos,'losses':neg,'p':p};pvals.append((p,k))
adj=0
for m,(p,k) in enumerate(sorted(pvals)):
 adj=max(adj,min(1,p*(4-m)));g=gates[k];g['holm']=adj;g['passed']=bool(g['gain']>=.01 and g['CI95'][0]>0 and adj<=.05);ck(g==res['tests'][k])
for name in ['FRESH_RAW.json','FRESH_RESULTS.json']:ck((B/name).read_bytes()==(B/'REPLAY_FRESH'/name).read_bytes())
out={'assertions':N,'fit_sha256':h(B/'FIT_FROZEN.json'),'raw_array_regenerations':raw_compare,'unique_seed_tuples':len(seeds),'new_seed_namespace':7403991,'archived_seed_namespace':7403001,'metrics':metrics,'models':94,'fresh_predictions':94*64*6,'gates':gates,'C7':statuses,'posthoc_not_confirmatory':True,'fresh_replay_exact':2,'r0_fit_unchanged':True,'scope':'Technical correction diagnostic on old exposed reserve; independent fresh groups under same frozen generator, no refit, no changes of scientific criteria, no physical generalization.'}
(V/'C_R1_AUDIT.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2))
