"""Independent structural arithmetic, target checks and LP spot checks for A."""
import json,math,hashlib,sys,itertools
from fractions import Fraction
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.optimize import linprog
P=Path(__file__).resolve().parents[2]/'A/public';x=json.loads((P/'results.json').read_text());checks=0
def ck(b):
 global checks
 assert b
 checks+=1
def near(a,b,t=1e-7):ck(abs(a-b)<t)
# Coefficients reconstructed solely from the declared physical model.
E=np.eye(12,dtype=int);D=E[:3];B=E[3:6];A=E[6:9];be=E[9:];ret=D-2*A+be;rg=D-2*A;ww=np.array([1,2,1]);w=ww/4
base={'Z'+str(i+1):D[i]+B[i] for i in range(3)};base.update(Abar=w@A,Betabar=w@be)
act={'Bbar':w@B,'D12':D[0]-D[1],'D13':D[0]-D[2]}
target={'Dbar':w@D,'Tret_total':ww@ret,'Trg_total':ww@rg,'D12':D[0]-D[1],'D13':D[0]-D[2]}
for k in range(3):
 i=k+1;act.update({f'B{i}':B[k],f'D{i}':D[k],f'A{i}':A[k],f'Beta{i}':be[k],f'RET{i}':ret[k],f'Zrep{i}':D[k]+B[k]});target.update({f'D{i}':D[k],f'Tret{i}':ret[k],f'Trg{i}':rg[k]})
qs={'total':['Dbar','Tret_total','Trg_total'],'variation':['D12','D13'],'geometry_local':['D1','D2','D3'],'physical_local':['Tret1','Tret2','Tret3','Trg1','Trg2','Trg3']}
# independent row reduction: exact Gaussian pivot by column, reduced echelon.
def basis(rows):
 m=[[Fraction(float(v)) for v in r] for r in rows];pivs=[];r=0
 for c in range(12):
  ix=next((i for i in range(r,len(m)) if m[i][c]),None)
  if ix is None:continue
  m[r],m[ix]=m[ix],m[r];q=m[r][c];m[r]=[v/q for v in m[r]]
  for i in range(len(m)):
   if i!=r and m[i][c]:
    q=m[i][c];m[i]=[u-q*v for u,v in zip(m[i],m[r])]
  pivs.append(c);r+=1
 return m[:r],pivs
def identified(rows):
 mat,pivs=basis(rows);names=[]
 for k,v in target.items():
  q=[Fraction(float(s)) for s in v]
  for p,r in zip(pivs,mat):
   h=q[p];q=[a-h*b for a,b in zip(q,r)]
  if not any(q):names.append(k)
 return len(mat),set(names)
st=x['structural'];ck(identified(base.values())==(st['base_rank'],set(st['base_targets'])))
best={k:(-1,0) for k in qs};allsets={}
for row in st['rows']:
 acts=tuple(row['actions']);ck(acts not in allsets);rank,names=identified([*base.values(),*[act[v] for v in acts]])
 ck(rank==row['rank']);ck(names==set(row['identifiable']));cnt={k:len(names&set(v)) for k,v in qs.items()};ck(cnt==row['question_counts'])
 allsets[acts]=(rank,names)
 if len(acts)==3:
  for k,count in cnt.items():
   mx,n=best[k];best[k]=(count,1) if count>mx else (mx,n+1) if count==mx else (mx,n)
ck(set(allsets)=={v for n in range(4) for v in itertools.combinations(sorted(act),n)})
for k,(m,n) in best.items():ck((m,n)==(st['best_by_question'][k]['max'],st['best_by_question'][k]['n_sets']))
# Verify each policy's exact loss on action removal and rank-only sequential choice.
for p,s in st['policy_info'].items():
 names=st['policies'][p];rank,z=allsets[tuple(sorted(names))];ck(rank==s['rank']);ck(z==set(s['identifiable']))
 for k in names:ck(z-allsets[tuple(sorted(t for t in names if t!=k))][1]==set(s['lost_on_removal'][k]))
seq=[]
for j in range(3):
 start=allsets[tuple(sorted(seq))][1]
 q=min((-(len(allsets[tuple(sorted([*seq,a]))][1]-start)),a) for a in act if a not in seq)[1]
 seq.append(q)
ck(seq==st['policies']['RANK_POLICY'])
groups={(g['split'],g['i']):g for g in x['groups']};ck(len(groups)==36)
for g in groups.values():
 vv=g['worlds'];ck([v['world'] for v in vv]==['F','V','B','T']);ck(vv[0]['base']==vv[1]['base']);ck(vv[2]['base']==vv[3]['base'])
 for p,q in [(0,1),(2,3)]:
  z1=np.array(vv[p]['truth']);z2=np.array(vv[q]['truth'])
  ck(np.allclose(z1[:3]+z1[3:6],z2[:3]+z2[3:6],rtol=0,atol=1e-14));near(w@z1[:3],w@z2[:3])
  ck(np.ptp(z1[:3])==0 and np.ptp(z2[:3])>.1)
for row in x['decisions']:
 r=row['result'];g=groups[row['split'],row['i']];v=next(t for t in g['worlds'] if t['world']==row['world']);truth=np.asarray(v['truth'])
 actions=st['policies'][row['policy']]
 H=np.array([*base.values(),*[act[a] for a in actions]])
 y=np.array([v['base'][p] for p in base]+[v['acquisition'][a] for a in actions])
 bounds=[(2.,6.)]*3+[(-1.,1.)]*3+[(1.,3.)]*3+[(-.5,.5)]*3
 true=bool(all(l-1e-8<=z<=u+1e-8 for z,(l,u) in zip(truth,bounds)) and np.max(abs(H@truth-y))<=.04+1e-8)
 ck(r['truth_retained']==true)
 if row['split']=='HELD':ck(true)
 if r['status']=='EMPTY_DECLARED_REGION':ck(not true);continue
 for k,iv in r['extrema'].items():
  ck(iv[0]<=iv[1]+1e-8)
  if k=='D23':continue
  z=float(target[k]@truth);q=r['targets'][k];actual=(1 if z>1e-8 else -1 if z<-1e-8 else 0);sign=(1 if iv[0]>1e-8 else -1 if iv[1]<-1e-8 else None)
  ck(q=={'true':actual,'sign':sign,'covered':bool(iv[0]-1e-8<=z<=iv[1]+1e-8),'wrong':sign is not None and sign!=actual})
 for k,zz in r['grid'].items():
  iv=r['extrema']['Dbar'] if k=='TOTAL' else r['extrema']['D'+k];a=float(w@truth[:3]) if k=='TOTAL' else truth[int(k)-1];mul=4 if k=='TOTAL' else 1
  for j,entry in enumerate(zz,1):
   lo,hi=(mul*(iv[0]-j),mul*(iv[1]-j));z=mul*(a-j)
   tr=1 if z>1e-8 else -1 if z<-1e-8 else 0;sg=1 if lo>1e-8 else -1 if hi<-1e-8 else None
   ck(entry=={'true':tr,'sign':sg,'covered':bool(lo-1e-8<=z<=hi+1e-8),'wrong':sg is not None and sg!=tr})
 # Independently solve a systematic subset of LPs using variable shift and two-sided constraints.
 if g['i']%11==0 and row['world'] in ('V','T'):
  M=np.vstack([H,-H]);u=np.r_[y+.04,-y+.04]
  lo=np.array([a for a,b in bounds]);hi=np.array([b for a,b in bounds]);ub=u-M@lo;bounds_shift=list(zip(np.zeros(12),hi-lo))
  for k in ('D1','D12','Tret_total','Trg2'):
   c=target[k];rlo=linprog(c,A_ub=M,b_ub=ub,bounds=bounds_shift,method='highs-ds');rhi=linprog(-c,A_ub=M,b_ub=ub,bounds=bounds_shift,method='highs-ds')
   ck(rlo.success and rhi.success);near(rlo.fun+c@lo,r['extrema'][k][0]);near(-rhi.fun+c@lo,r['extrema'][k][1])
 low,high=r['range'];true_range=float(np.ptp(truth[:3]));near(r['true_range'],true_range)
 ck(r['variation']==('CERTIFIED_VARIABLE' if low>.10+1e-8 else 'CERTIFIED_NEAR_FIXED' if high<=.10-1e-8 else 'AMBIGUOUS'))
 ck(r['fixed_compatible']==(low<=1e-8));ck(r['wrong_variation']==((r['variation']=='CERTIFIED_VARIABLE' and true_range<=.10) or (r['variation']=='CERTIFIED_NEAR_FIXED' and true_range>.10)))
# Summary independently recompute counts for every group/policy.
for s,ps in x['summary'].items():
 for p,v in ps.items():
  rr=[z['result'] for z in x['decisions'] if z['split']==s and z['policy']==p];b=[z for z in rr if z['status']=='FEASIBLE_DECLARED_REGION']
  ck(v['n']==len(rr));ck(v['feasible']==len(b));ck(v['truth_retained']==sum(z['truth_retained'] for z in rr));ck(v['wrong_variation']==sum(z['wrong_variation'] for z in b));ck(v['fixed_compatible']==sum(z['fixed_compatible'] for z in b))
  for q,names in qs.items():
   rrq=[z['targets'][a] for z in b for a in names];d=v['question'][q]
   ck(d['n_slots']==len(rrq));ck(d['certified']==sum(z['sign'] is not None for z in rrq));ck(d['covered']==sum(z['covered'] for z in rrq));ck(d['wrong']==sum(z['wrong'] for z in rrq))
   if b:near(d['mean_width'],sum(z['extrema'][a][1]-z['extrema'][a][0] for z in b for a in names)/len(rrq))
  gg=[q for z in b for z1 in z['grid'].values() for q in z1]
  ck(v['grid_slots']==len(gg));ck(v['grid_certified']==sum(z['sign'] is not None for z in gg));ck(v['grid_wrong']==sum(z['wrong'] for z in gg));ck(v['grid_covered']==sum(z['covered'] for z in gg))
 ck(s!='HELD' or all(p['truth_retained']==p['n'] and p['wrong_variation']==p['grid_wrong']==0 for p in ps.values()))
out={'checks':checks,'structural_sets':len(allsets),'best_q':best,'rank_policy':seq,'decision_rows':len(x['decisions']),'scope':'Exact rational RREF, exported LP/target and sign summaries plus independently shifted LP spot checks. No physical validation.'}
Path(sys.argv[1]).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(out)
