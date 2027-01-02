"""Cross-review F mathematical constructive alias, and C-R1 endpoint/certification."""
import hashlib,json,math,itertools,collections,os
from fractions import Fraction as F
from pathlib import Path
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'F';C=collections.Counter()
def ck(x,k):assert x,k;C[k]+=1
def eq(x,y,k):ck(x==y,k)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def sign(x):return (x>0)-(x<0)
def verify_manifest(p):
 for line in p.read_text().splitlines():
  h,n=line.split();eq(sha(p.parent/n),h,'manifest')
r=json.loads((P/'results.json').read_text());verify_manifest(P/'SHA256SUMS.txt')
# Distinct method: canonical rate-mass tuples instead of 120 x 25 moment loops.
rates=[F(1,4096),F(1,64),F(1),F(64),F(4096)]
models=[]
for a,d,nu in itertools.product((1,2,3,6),range(1,11),(1,2,3)):
 b=a*nu-d
 # exact support in k from six-divisible integer powers
 ks=[F(2)**(j*6//a) for j in (-2,-1,0,1,2)]
 obs=tuple((k**a,k**(d+b)) for k in ks)
 canonical=tuple((rr,rr**nu) for rr in rates)
 eq(obs,canonical,'rate_mass')
 eq(obs[2],(F(1),F(1)),'normalization')
 models.append((a,d,b,nu,obs))
eq(len(models),r['models'],'models');eq(len({m[4] for m in models}),3,'canonical_distinct')
# q=0 λ=1 alone suffices in *this catalogue*. Pair reciprocal rates; strict monotonic ν>=1.
def m0(nu):
 return F(1,2)+sum((rr**nu+rr**(1-nu))/(1+rr) for rr in (64,4096))
ms=[m0(nu) for nu in (1,2,3)]
ck(ms[0]<ms[1]<ms[2],'single_moment_distinct')
for nu,m in zip((1,2,3),ms):eq(m,sum(rr**nu/(1+rr) for rr in rates),'paired_expression')
# Normalizing total mass also preserves each nu's alias, changes cross-nu normalization.
def normalized_m0(nu):return m0(nu)/sum(rr**nu for rr in rates)
mn=[normalized_m0(n) for n in (1,2,3)]
ck(mn[0]>mn[1]>mn[2],'alternative_total_mass')
names=['a','D','beta'];out={}
for n in range(4):
 for sub in itertools.combinations(range(3),n):
  groups=collections.Counter((m[3],*(m[i] for i in sub)) for m in models)
  counts=[groups[(m[3],*(m[i] for i in sub))] for m in models]
  o={'min':min(counts),'max':max(counts),'unique':counts.count(1),'total':len(counts)}
  name=' & '.join(names[i] for i in sub) or 'response_only';eq(o,r['conditional_identification'][name],'identification_count');out[name]=o
# Integer residual and signs, no use author moment signature.
st=collections.Counter()
for a,d,b,nu,_ in models:
 for q in range(5):
  dx=a*(nu-q-1);eq(dx,d-((q+1)*a-b),'R_identity')
  x,y=sign(dx),sign(d-4)
  st['comparisons']+=1
  st['identical']+=int(x==y);st['opposite']+=int(x*y==-1);st['zero_mismatch']+=int((x==0)!=(y==0))
eq(dict(st),r['sign_comparison'],'sign_counts')
# Support differs in k despite identical rates. Check finite slowest rate means every q moment finite.
supports={a:[str(F(2)**(-12//a)),str(F(2)**(12//a))] for a in (1,2,3,6)}
eq(len(set(map(tuple,supports.values()))),4,'k_support_distinct')
ck(min(rates)>0,'all_finite_band')
# C-R1 independent decimal rational closed intervals and all decision certification.
Q=ROOT.parent/'C'/'public'/'R1';E=json.loads((Q/'evidence.json').read_text());S=json.loads((Q/'summary.json').read_text())
verify_manifest(Q/'GEL.sha256');eq(sha(Q/'evidence.json'),S['source_sha'],'C_source')
states=list(itertools.product((-1,0,1),(-1,0,1),(1,2)));n=len(states);acts=('O','P','M','Q','N','A','B','G')
cost=dict(zip(acts,(100,180,180,180,180,260,260,180)))
def label(s):a,b,g=s;return (str(a),str(b),str(g),str(int(a==b==0)),f'{a}|{b}|{g}')
labs=[label(s) for s in states]+[('UNKNOWN',)*5]
def center(s,x):
 a,b,g=s;return dict(O=0,P=g*(a+b),M=g*(-a+b),Q=g*(a-b),N=g*(-a-b),A=a,B=b,G=g)[x]
def bounds(cx,i,x):
 if i==n or (cx=='missing' and x in ('A','B')):return None
 s=states[i];ex=not(cx=='outer' and x in ('P','M','Q','N') and s[2]==2)
 rad=F(8,100) if ex else F(3,10);z=F(center(s,x));return (z-rad,z+rad,ex)
def eps(cx,x):return F(14,100) if cx=='wide' and x in ('A','B','G') else F(25,1000)
def intervalsets(cx,x,z):
 y=F(str(z)) if not isinstance(z,F) else z;lo,hi=y-eps(cx,x),y+eps(cx,x)
 u=set();l=set();k=set()
 for i in range(n+1):
  b=bounds(cx,i,x)
  if b is None:u.add(i);continue
  if not (hi<b[0] or lo>b[1]):
   u.add(i)
   if b[2]:
    l.add(i)
    if lo>=b[0] and hi<=b[1]:k.add(i)
 return u,l,k
def proj(U):return [sorted({labs[i][j] for i in U}) for j in range(5)]
def nlab(U):return sum(map(len,proj(U)))
initial=set(range(n));eq(nlab(initial),28,'C_O_initial')
# Closed-boundary O witnesses at both +/- .105, interior and one rational step beyond.
for z in (F(-105,1000),F(105,1000),F(0)):
 u,l,k=intervalsets('nominal','O',z);eq(u&initial,initial,'C_O_boundary')
for z in (F(-106,1000),F(106,1000)):
 eq(intervalsets('nominal','O',z)[0]&initial,set(),'C_O_outside')
# pseudo-mid and quarter endpoints used by model stay K-compatible, so expected score is zero, not .28.
for z in (F(-4,100),F(0),F(4,100)):
 u,l,k=intervalsets('nominal','O',z);eq(k&initial,initial,'C_O_pseudo_K')
score=[(2*28-28-28-0)/100,28,28.,0.]
eq(score,[0.,28,28.,0.],'C_O_score')
# R1 model score directly verified once against independent witness, no full model replay.
import sys
sys.path.insert(0,str(Q));import run as R1
pr=R1.prep('nominal');mask=R1.np.array([True]*n+[False]);eq(R1.score(pr,'O',R1.np.flatnonzero(mask),mask),score,'C_R1_actual_O_score')
groups=E['groups'];eq(len(groups),64,'C_groups')
results=[]
for g in groups:
 cx=g['context'];sp=g['split'];rep=g['rep'];eq(len(g['worlds']),18,'C_states')
 eq(len({json.dumps(w['observations']['O'],sort_keys=True) for w in g['worlds']}),1,'C_O_alias')
 for w in g['worlds']:
  obs=w['observations'];truth=w['truth']
  for p in w['policies']:
   U=initial.copy() if cx!='incomplete' else {i for i,s in enumerate(states) if s[2]==1}|{n};L=U-{n};K=L.copy();acq=debit=0;path=[]
   for t in p['trace']:
    x=t['action'];ck(x not in path,'C_no_repeated');path.append(x);acq+=cost[x];debit+=t['debit']
    u,l,k=intervalsets(cx,x,obs[x]['z']);U&=u;L&=l;K&=k
    eq([sorted(U),sorted(L),sorted(K)],[t['U'],t['L'],t['K']],'C_trace');ck(K<=L<=U,'C_set_nesting')
   eq([acq,debit,acq+debit,4*len(path),path],[p['acq'],p['planning'],p['total'],p['readings'],p['path']],'C_budget_counts')
   ck(acq+debit<=800 and len(path)<=3,'C_budget')
   pl=proj(U);ans=[x[0] if len(x)==1 and L and K and cx!='incomplete' and x[0]!='UNKNOWN' else None for x in pl]
   eq(pl,p['labels'],'C_projection');eq(ans,p['ans'],'C_answer')
   eq([x==y for x,y in zip(ans,label(truth))],p['correct'],'C_correct')
   eq([x is not None and x!=y for x,y in zip(ans,label(truth))],p['false'],'C_false')
   if sp==1:ck(not any(p['false']),'C_no_wrong_HELD')
   if p['policy']=='OBS':ck(all(x is None for x in ans),'C_O_no_answer')
   if cx=='incomplete':ck(n in U and all(x is None for x in ans),'C_unknown')
   results.append((sp,cx,rep,p))
# Summaries; group bootstrap in exact study order of an independently read per-replicate ledger.
for context,tab in S['tables'].items():
 for pol,o in tab.items():
  rr=[p for sp,cx,rep,p in results if p['policy']==pol and (sp==1 if context=='HELD' else sp>0 and cx==context)]
  eq(len(rr),o['n'],'C_summary_n')
  eq(np.sum([p['correct'] for p in rr],axis=0).tolist(),o['correct'],'C_summary_correct')
  eq(np.sum([p['false'] for p in rr],axis=0).tolist(),o['false'],'C_summary_false')
  eq(np.sum([[x is None for x in p['ans']] for p in rr],axis=0).tolist(),o['abstained'],'C_summary_abstain')
  for k in ('acq','planning','total','readings'):ck(abs(np.mean([p[k] for p in rr])-o[k])<1e-12,'C_summary_cost')
# Independent primary group-bootstrap and CAL rank; G-extra loss mechanism from trace prefixes.
held=[g for g in groups if g['split']==1];rng=np.random.default_rng(13149752)
ix=np.concatenate([rng.choice([i for i,g in enumerate(held) if g['context']==cx],size=(10000,8),replace=True) for cx in ('nominal','wide','outer','missing')],axis=1)
for c in S['contrasts']:
 ds=np.array([sum(int(next(p for p in w['policies'] if p['policy']==c['P'])['correct'][-1])-int(next(p for p in w['policies'] if p['policy']==c['Q'])['correct'][-1]) for w in g['worlds'])/18 for g in held])
 ci=np.quantile(ds[ix].mean(1),[.05/6,1-.05/6])
 ck(np.allclose(ci,c['CI'],rtol=0,atol=1e-12),'C_bootstrap');ck(abs(ds.mean()-c['delta'])<1e-12,'C_delta')
 eq(bool(ci[0]>0),c['gate'],'C_gate')
ca=[g['cal_score'] for g in groups if g['split']==0]
eq(E['calibration']['rank'],math.ceil(17*.9),'C_CAL_rank');eq(E['calibration']['width'],max(ca),'C_CAL_width')
for split in range(3):eq(sum(g['cal_score']<=max(ca) for g in groups if g['split']==split),S['calibration'][str(split)]['covered'],'C_CAL_coverage')
G_loss={}
for cx in ('nominal','wide','outer','missing'):
 ww=[w for g in held if g['context']==cx for w in g['worlds']]
 cnt=collections.Counter()
 for w in ww:
  a=next(p for p in w['policies'] if p['policy']=='FIX_PAIR');b=next(p for p in w['policies'] if p['policy']=='FIX_PAIR_G')
  x=a['trace'][-1];y=b['trace'][-1]
  eq(x,b['trace'][-2],'C_same_prefix')
  ck(set(y['U'])<=set(x['U']),'C_extra_U_subset');ck(set(y['K'])<=set(x['K']),'C_extra_K_subset')
  cnt['pair_correct']+=int(a['correct'][-1]);cnt['pair_G_correct']+=int(b['correct'][-1])
  cnt['lost_correct_when_G']+=int(a['correct'][-1] and not b['correct'][-1]);cnt['loss_correct_G_empty_K']+=int(a['correct'][-1] and not b['correct'][-1] and not y['K'])
  cnt['gained_correct_when_G']+=int(not a['correct'][-1] and b['correct'][-1])
 G_loss[cx]=dict(cnt)
out={'checks':dict(C),'total':sum(C.values()),'F_single_moment_values':[str(x) for x in ms],'F_unit_total_moment_values':[str(x) for x in mn],'F_spatial_supports':supports,'F_identifiability':out,'F_sign_comparison':dict(st),'C_O_exact_score':score,'C_R1_source_sha':sha(Q/'evidence.json'),'C_R1_HELD_joint':{k:v['correct'][-1] for k,v in S['tables']['HELD'].items()},'C_R1_contrasts':S['contrasts'],'C_G_loss':G_loss,'scope':'F exact alternative canonical proof; C-R1 all U/L/K and budgets, projected scores; no full planning replay'}
Path(__file__).with_name('review.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(out['total'],dict(C))
