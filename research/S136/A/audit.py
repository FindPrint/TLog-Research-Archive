"""Independent linear-algebra/region checks and selective LP replay."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,json,hashlib,itertools,collections,math
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
C=collections.Counter()
def ck(x,k):assert x,k;C[k]+=1
def eq(x,y,k):ck(x==y,k)
def close(x,y,k,tol=1e-8):ck(np.allclose(x,y,rtol=1e-10,atol=tol),k)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
I=np.eye(12);D=I[:3];B=I[3:6];A=I[6:9];Q=I[9:];w=np.array([.25,.5,.25]);L=4*w;RT=D-2*A+Q;RG=D-2*A
base={f'Z{k+1}':D[k]+B[k] for k in range(3)}|{'Abar':w@A,'Betabar':w@Q}
acts={'Bbar':w@B,'D12':D[0]-D[1],'D13':D[0]-D[2]}
for i in range(3):acts.update({f'B{i+1}':B[i],f'D{i+1}':D[i],f'A{i+1}':A[i],f'Beta{i+1}':Q[i],f'RET{i+1}':RT[i],f'Zrep{i+1}':D[i]+B[i]})
targets={'Dbar':w@D,'Tret_total':L@RT,'Trg_total':L@RG,'D12':D[0]-D[1],'D13':D[0]-D[2]}
for i in range(3):targets.update({f'D{i+1}':D[i],f'Tret{i+1}':RT[i],f'Trg{i+1}':RG[i]})
bounds=[(2,6)]*3+[(-1,1)]*3+[(1,3)]*3+[(-.5,.5)]*3
groups={'total':('Dbar','Tret_total','Trg_total'),'variation':('D12','D13'),'geometry_local':('D1','D2','D3'),'physical_local':('Tret1','Tret2','Tret3','Trg1','Trg2','Trg3')}
def rank(M):return int(np.linalg.matrix_rank(np.asarray(M),tol=1e-10))
def span(M):
 u,s,v=np.linalg.svd(np.array(M),full_matrices=True);r=sum(s>1e-10);V=v[:r];P=V.T@V
 return r,[k for k,z in targets.items() if np.linalg.norm(z-z@P)<1e-10]
def main():
 p=argparse.ArgumentParser();p.add_argument('--results',required=True);p.add_argument('--output',required=True);a=p.parse_args();J=json.loads(Path(a.results).read_text());st=J['structural'];r0=rank(list(base.values()))
 eq(r0,st['base_rank'],'rank_base')
 deficiency={k:rank([*base.values(),*[targets[t] for t in ts]])-r0 for k,ts in groups.items()}
 deficiency['all']=rank([*base.values(),*targets.values()])-r0
 for row in st['rows']:
  M=[*base.values(),*[acts[k] for k in row['actions']]];r,ids=span(M);eq(r,row['rank'],'rank_set');eq(ids,row['identifiable'],'id_set')
  for k,ts in groups.items():eq(sum(t in ids for t in ts),row['question_counts'][k],'id_questions')
  ck(r-r0<=len(row['actions']),'rank_bound')
 for k,v in st['best_by_question'].items():
  final=[r['question_counts'][k] for r in st['rows'] if len(r['actions'])==3];eq(max(final),v['max'],'oracle_max');eq(final.count(max(final)),v['n_sets'],'oracle_count')
 for k,p0 in st['policy_info'].items():
  for t,lost in p0['lost_on_removal'].items():
   _,ids=span([*base.values(),*[acts[x] for x in p0['actions'] if x!=t]])
   eq(sorted(set(p0['identifiable'])-set(ids)),lost,'removal')
 # Exact row-space witnesses: baseline sees Z but cannot see D shifts against B, nor zero-mean a/β changes.
 h=np.array([1.,0.,-1.]);x=np.r_[h,-h,np.zeros(6)];eq((np.array(list(base.values()))@x).tolist(),[0.]*5,'alias_null')
 eq(float(targets['Dbar']@x),0.,'alias_total');ck(targets['D13']@x!=0,'alias_variation')
 # Scale-profile all ten R exact alias at equal weighted D; partial integrals distinct.
 d0=np.array([4.,4.,4.]);d1=np.array([3.,4.,5.])
 eq([float(L@(d0-r)) for r in range(1,11)],[float(L@(d1-r)) for r in range(1,11)],'all_references_alias')
 ck((d1[0]-4)<0<(d1[2]-4),'local_sign_alias')
 rows={(r['split'],r['i'],r['world'],r['policy']):r['result'] for r in J['decisions']};counters=collections.defaultdict(collections.Counter);spots=0
 for g in J['groups']:
  s,i=g['split'],g['i'];rng=np.random.default_rng(np.random.SeedSequence([1369187,1,int(s!='HELD'),i]))
  d0=rng.uniform(3.85,4.15);v=rng.uniform(.35,.75);a0=rng.uniform(1.8,2.2);b0=rng.uniform(-.1,.1);h=np.array([v,0.,-v]);e=rng.uniform(-.04,.04,len(base))
  for k,(w,world) in enumerate(zip(g['worlds'],('F','V','B','T'))):
   dd=np.full(3,d0)+(h if world in ('V','T') else 0);bb=-h if world=='V' else h.copy() if world=='B' else np.zeros(3)
   if s!='HELD':bb[0]+=.8
   aa=np.full(3,a0)+(np.array([.15,0.,-.15]) if world=='V' else 0);be=np.full(3,b0)
   truth=np.r_[dd,bb,aa,be];close(truth,w['truth'],'truth_seed')
   close(np.array(list(base.values()))@truth+e,[w['base'][k] for k in base],'baseline_rng')
   n=np.random.default_rng(np.random.SeedSequence([1369187,2,int(s!='HELD'),i,k]))
   for name,v0 in acts.items():
    bias=.25 if s!='HELD' and name.startswith('B') and not name.startswith('Beta') else 0.
    close(v0@truth+n.uniform(-.04,.04)+bias,w['acquisition'][name],'acquisition_rng')
   for p0,acqs in st['policies'].items():
    aa0=np.array([*base.values(),*[acts[t] for t in acqs]]);yy=np.array([*[w['base'][k] for k in base],*[w['acquisition'][t] for t in acqs]])
    M=np.vstack([aa0,-aa0]);bb0=np.r_[yy+.04,-yy+.04]
    actual=all(l-1e-8<=z<=h+1e-8 for z,(l,h) in zip(truth,bounds)) and np.max(M@truth-bb0)<=1e-8;r=rows[(s,i,world,p0)]
    eq(bool(actual),r['truth_retained'],'truth_retained')
    counter=counters[s,p0];counter['n']+=1;counter['truth_retained']+=int(actual)
    if i in (0,5):
     zz=linprog(np.zeros(12),A_ub=M,b_ub=bb0,bounds=bounds,method='highs-ds');eq(zz.success,r['status']=='FEASIBLE_DECLARED_REGION','LP_feasible_spot')
    if not r['status'].startswith('FEASIBLE'):continue
    counter['feasible']+=1
    for name,iv in r['extrema'].items():
     c=(D[1]-D[2]) if name=='D23' else targets[name]
     if i in (0,5):
      u=linprog(c,A_ub=M,b_ub=bb0,bounds=bounds,method='highs-ds');v0=linprog(-c,A_ub=M,b_ub=bb0,bounds=bounds,method='highs-ds')
      ck(u.success and v0.success,'LP_spot');close([u.fun,-v0.fun],iv,'LP_bounds');spots+=2
     if name in targets:
      t=r['targets'][name];x=float(c@truth);eq(iv[0]-1e-8<=x<=iv[1]+1e-8,t['covered'],'coverage')
      sg=1 if iv[0]>1e-8 else -1 if iv[1]<-1e-8 else None
      true=1 if x>1e-8 else -1 if x<-1e-8 else 0
      eq([sg,true,sg is not None and sg!=true],[t['sign'],t['true'],t['wrong']],'target_sign')
    hi=max(max(abs(v) for v in r['extrema'][k]) for k in ('D12','D13','D23'));close(hi,r['range'][1],'variation_upper')
    if i in (0,5):
     mm=np.column_stack([M,np.zeros(len(M))]);dd=np.array([np.r_[D[j]-D[k],-1] for j in range(3) for k in range(3) if j!=k]);z=linprog(np.r_[np.zeros(12),1.],A_ub=np.vstack([mm,dd]),b_ub=np.r_[bb0,np.zeros(6)],bounds=bounds+[(0,4)],method='highs-ds')
     ck(z.success,'LP_range');close(z.fun,r['range'][0],'LP_range_min');spots+=1
    true_range=float(np.ptp(truth[:3]));close(true_range,r['true_range'],'true_range')
    if actual:ck(r['range'][0]-1e-8<=true_range<=hi+1e-8,'variation_coverage')
    var=r['variation'];eq(var,'CERTIFIED_VARIABLE' if r['range'][0]>.1+1e-8 else 'CERTIFIED_NEAR_FIXED' if hi<=.1-1e-8 else 'AMBIGUOUS','variation_label')
    eq(bool((var=='CERTIFIED_VARIABLE' and true_range<=.1) or (var=='CERTIFIED_NEAR_FIXED' and true_range>.1)),r['wrong_variation'],'variation_false')
    counter[var]+=1;counter['wrong_variation']+=int(r['wrong_variation'])
    for name,rs in r['grid'].items():
     iv=r['extrema']['Dbar' if name=='TOTAL' else f'D{name}'];z=float(np.dot([.25,.5,.25],truth[:3])) if name=='TOTAL' else truth[int(name)-1]
     mult=4 if name=='TOTAL' else 1
     for i0,t in enumerate(rs,1):
      lo,hi=mult*(iv[0]-i0),mult*(iv[1]-i0);true=mult*(z-i0);sign=1 if lo>1e-8 else -1 if hi<-1e-8 else None
      eq((sign,lo-1e-8<=true<=hi+1e-8),(t['sign'],t['covered']),'grid_certification')
      counter['grid_certified']+=int(sign is not None);counter['grid_wrong']+=int(t['wrong'])
   # base corresponding alias at full group and raw truth differ.
  eq(g['worlds'][0]['base'],g['worlds'][1]['base'],'F_V_alias');eq(g['worlds'][2]['base'],g['worlds'][3]['base'],'B_T_alias')
 for (s,p0),v in counters.items():
  a0=J['summary'][s][p0]
  for k in ('n','truth_retained','feasible','wrong_variation','grid_certified','grid_wrong'):eq(v[k],a0[k],'summary_count')
  for k,n in a0['variation'].items():eq(v[k],n,'summary_var')
 out={'checks':dict(C),'total':sum(C.values()),'independent_LP_spots':spots,'minimum_extra_rank_by_question':deficiency,'source_sha':sha(a.results)}
 Path(a.output).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(out)
if __name__=='__main__':main()
