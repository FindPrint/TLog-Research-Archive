"""Independent rational atlas and alternative rescaled-operator / flow identities."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,math,collections,hashlib,json,copy,itertools
from pathlib import Path
from fractions import Fraction as F
import numpy as np
from scipy.special import logsumexp
from scipy.optimize import linprog
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
C=collections.Counter()
def ck(x,k):assert x,k;C[k]+=1
def eq(x,y,k):ck(x==y,k)
def close(x,y,k,atol=1e-10):ck(np.allclose(x,y,rtol=1e-10,atol=atol),k)
def LP(m):
 x,y=np.asarray(m['x']),np.asarray(m['y']);r=m['epsilon'];A=np.column_stack([x,np.ones(len(x))]);A=np.vstack([A,-A]);b=np.r_[y+r,-y+r]
 lo=linprog([1,0],A_ub=A,b_ub=b,bounds=[(None,None)]*2)
 hi=linprog([-1,0],A_ub=A,b_ub=b,bounds=[(None,None)]*2)
 assert lo.success and hi.success;return [lo.x[0],hi.x[0]]
def main():
 p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--results',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 E=json.loads(Path(a.evidence).read_text());R=json.loads(Path(a.results).read_text());eq(sha(a.evidence),R['source_sha'],'source')
 atlas=E['atlas']['rows'];eq(len(atlas),2070,'atlas_count')
 for r in atlas:
  D,p,m,h=r['D'],r['p'],r['m'],r['h'];aa=F(r['a'])
  # Dimension by scaled measure (sum over coordinate weights), independent of published d-m/2 formula.
  exponents=[F(2,4)]*m+[F(1)]*(D-m) if r['kind']=='ANISO' else [F(1)]*D
  Dstar=sum(exponents);y=aa*p/2-(F(p,2)-1)*Dstar-h
  eq(Dstar,F(r['D_eff']),'atlas_measure')
  eq(y,F(r['y']),'atlas_y')
  eq((aa*p-2*h)/(p-2),F(r['R']),'atlas_reference')
  eq((y<0)-(y>0),r['tension_sign'],'atlas_tension')
  eq(Dstar<=aa,r['IR_variance_diverges'],'atlas_IR')
 for r in E['atlas']['isotropic_return_comparison']:
  a0=F(r['a']);b=F(r['beta']);p0=r['p'];q=r['q']
  eq(F(r['R_RG']),a0*p0/(p0-2),'atlas_RG')
  eq(F(r['R_return']),a0*(q+1)-b,'atlas_return')
  eq(F(q)==F(2,p0-2)+b/a0,r['coincide'],'atlas_coincidence')
 for r in E['atlas']['multi_interaction']:
  for p,y in r['y'].items():eq(F(y),F(int(p))-(F(int(p),2)-1)*r['D'],'multi_operator')
 max_flow=0.
 for r in E['flows']:
  y,c,g0,t=r['y'],r['c'],r['g0'],r['ell']
  den=1+c*g0*(t if y==0 else math.expm1(y*t)/y)
  if den<=0:eq(r['g'],None,'pole')
  else:
   z=g0*math.exp(y*t)/den;close(z,r['g'],'flow_identity');er=abs(r['numerical']-z)/max(z,1e-12);max_flow=max(max_flow,er);ck(er<1e-7,'flow_numeric')
 groups=E['groups'];eq(len(groups),1734,'group_count');eq(E['readings'],55488,'readings_budget');eq(len({g['id'] for g in groups}),1734,'unique')
 rr={d['id']:d for d in R['rows']}
 splits=('DEV','HELD_ISO','HELD_ANISO','HIDDEN_FIELD','DECLARED_FIELD','HIDDEN_DERIVATIVE','DECLARED_DERIVATIVE','HIDDEN_RESPONSE_GAIN')
 import analyze as original
 nlp=0;max_yerr=0.
 for g in groups:
  sp,D,j,rep=g['id'].split('|');D,j,rep=map(int,(D,j,rep));t=g['truth'];p=g['p'];r=rr[g['id']];x=np.log([1.,2.,4.,8.])
  rng=np.random.default_rng(np.random.SeedSequence([1328519,splits.index(sp),D,j,rep]))
  amp=rng.uniform(-1,1,3);base=rng.uniform(.5,1.5,16)
  de=sum(t['a_ref']/ax for ax in t['axes']);dy=(de-t['a_ref']+t['eta_shift'])/2
  # direct independent log-integral by logsumexp, not product and sampled field used by generator.
  y0=logsumexp(p*np.log(base))-math.log(len(base))
  y=[y0+sum(math.log(math.exp(z*t['a_ref']/ax)) for ax in t['axes'])-p*dy*z-t['h']*z for z in x]
  max_yerr=max(max_yerr,max(abs(np.array(y)-t['Y_response'])))
  close(y,t['Y_response'],'direct_response')
  for k,ideal in [('G',amp[0]+de*x),('K',amp[1]+t['a_ref']*x),('F',amp[2]-dy*x),('Y',np.array(y)+t['gain']*x)]:
   noise=rng.uniform(-.02,.02,8);close(np.repeat(ideal,2)+noise,g[k]['y'],'rng_readings');ck(max(abs(noise))<=.02,'bounded_noise')
  # Independent LP on one deterministic replicate per configuration sampled across D.
  if rep==0 and D in (1,5,10):
   for k in ('G','K','F','Y'):close(LP(g[k]),r['iv'][k],'LP',1e-8);nlp+=1
   if sp!='DEV':
    poison=copy.deepcopy(g);poison['Y']['y']=[z+100.*v for z,v in zip(g['Y']['y'],g['Y']['x'])]
    z=original.observations(poison)
    for k in ('canonical','field','canonical_qualified','sign_can_raw','sign_can_qualified','sign_field'):eq(z[k],r[k],'Y_poison')
  # Independent interval corner enumeration.
  G,K,phi=r['iv']['G'],r['iv']['K'],r['delta']
  ca=[p*k/2-(p/2-1)*d for d,k in itertools.product(G,K)]
  f=[d-p*z-g['declared_h'] for d,z in itertools.product(G,phi)]
  close(r['canonical'],[min(ca),max(ca)],'canonical_interval')
  close(r['field'],[min(f),max(f)],'field_interval')
  close(t['y'],de-p*dy-t['h'],'y_identity')
  for k,ii,v in [('canonical',r['canonical'],t['y']),('field',r['field'],t['y']),('Y_received',r['iv']['Y'],t['y']+t['gain']),('Y_physical',r['iv']['Y'],t['y'])]:
   eq(ii[0]<=v<=ii[1],r['coverage'][k],'coverage')
  for k,v in r['predictions'].items():
   close(abs(v-t['y']),r['loss'][k]['abs_y'],'latent_score')
   close(abs(v-sum(r['iv']['Y'])/2),r['loss'][k]['abs_received'],'received_score')
 train=[r for r in rr.values() if r['split']=='DEV']
 val=np.mean([sum(r['iv']['Y'])/(r['p']-2)+sum(r['iv']['G'])/2 for r in train]);close(val,R['free_R_DEV'],'DEV_fit')
 for sp,s in R['summary'].items():
  rows=[r for r in rr.values() if r['split']==sp];eq(len(rows),s['n'],'summary')
  for k,z in s['model'].items():
   for q,v in z.items():close(np.mean([r['loss'][k][q] for r in rows]),v,'summary_model')
  for k,z in s['coverage'].items():eq(sum(r['coverage'][k] for r in rows),z,'summary_coverage')
  for k,v in s['certificates'].items():
   a0=[r for r in rows if r[k] is not None];eq(len(a0),v['certified'],'summary_certified')
   eq(sum(r[k]!=(0 if abs(r['truth_y'])<1e-12 else int(np.sign(r['truth_y']))) for r in a0),v['errors'],'summary_errors')
 out={'checks':dict(C),'total':sum(C.values()),'LP_calls':nlp,'maximum_flow_rel_error':max_flow,'maximum_log_integral_error':max_yerr,'source_sha':sha(a.evidence),'results_sha':sha(a.results)}
 Path(a.output).write_text(json.dumps(out,sort_keys=True,indent=2,default=lambda x:x.item())+'\n');print(out)
if __name__=='__main__':main()
