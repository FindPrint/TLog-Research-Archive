"""Independent rational spectral consistency check for candidate, including tiny steps and hidden forcing."""
import argparse,copy,json,hashlib,runpy
from pathlib import Path
from fractions import Fraction as F
from itertools import product
p=argparse.ArgumentParser();p.add_argument('candidate');p.add_argument('out');a=p.parse_args()
m=runpy.run_path(a.candidate);fixture=m['_s130_response_fluctuation_fixture']();run=lambda x:m['_h8_response_fluctuation'](x,cutoff=64)
checks=0
def ck(x):
 global checks
 assert x;checks+=1
def iv(x,eps=F(0)):return [str(max(F(0),x-eps)),str(x+eps)]
def contains(xs,x):return F(xs[0])<=x<=F(xs[1])
cases=0;short=0;wide=0
for rates,lam,mult,q,eps in product(((0,2,9),(0,1,1,2,11),(3,),(1,3,9,27)),(F(1,5),F(5),F(17,3)),(F(1,10**30),F(1,10**12),F(1,1024),F(3,4)),(F(2,7),F(11)),(F(0),F(1,10**8),F(1,10**2))):
 h=lam*mult
 r=lambda p,l:sum(F(1)/(F(k)+l)**p for k in rates)/len(rates)
 R0,R1=r(1,lam),r(2,lam)
 x=copy.deepcopy(fixture)
 x['model'].update({'lambda':str(lam),'h':str(h),'state_dimension':len(rates)})
 x['response'].update({'lambda':str(lam),'r0':iv(R0,R0*eps),'r1':iv(R1,R1*eps)})
 x['fluctuations'].update(dict(minus=iv(q*r(1,lam-h),q*r(1,lam-h)*eps),center=iv(q*R0,q*R0*eps),plus=iv(q*r(1,lam+h),q*r(1,lam+h)*eps),lambda_minus=str(lam-h),lambda_center=str(lam),lambda_plus=str(lam+h)))
 x['noise']['q']=iv(q,q*eps)
 try: z=run(x)
 except ValueError as e:
  # String fractions over parser's explicit length bound are a documented refusal, not an approximation.
  if not any('exact integer or decimal/fraction string required' in str(v) or 'invalid exact' in str(v) for v in [e]): raise
  short+=1;continue
 ck(z['status']=='NOT_EXCLUDED_BY_OUTER_BOUNDS')
 f=z['fluctuation_outer_bounds'];ck(contains(f['R0'],R0));ck(contains(f['R1_raw_secant_bracket'],R1));ck(contains(f['R1_with_model_nonnegative_upper'],R1))
 ck(z['independence_verified'] is False and z['bounds_verified'] is False)
 ck(z['physical_qualification']=='NOT_ESTABLISHED' and z['causal_inference']=='NOT_ESTABLISHED')
 ck(z['reference_4_unchanged'] and not z['automatic_dimension_or_reference'])
 cases+=1
 if F(f['R1_raw_secant_bracket'][0])<0:wide+=1
# Hidden forcing: suppose rates actually lambda+1, noise q_real=lambda+1 on scaled energy so stationary variance matches 1/lambda by varying q_real=(lambda+1)/lambda. User-provided response may be mismatched, not verified.
x=copy.deepcopy(fixture);x['noise']['fixed_across_controls_declared']=False;z=run(x);ck(z['status']=='REFUSED')
# A second system with actual response from lambda+1 supplied while hidden noise/actual model mislabeled: disjoint, never a causal verdict.
x=copy.deepcopy(fixture);x['response']['r0']=['1/3','1/3'];x['response']['r1']=['1/9','1/9'];z=run(x);ck(z['status']=='DISJOINT_CONDITIONAL')
# Same numerical input packet from hidden observational alias, even though real provenance is false: not excluded, independence NOT verified.
z=run(fixture);ck(z['status']=='NOT_EXCLUDED_BY_OUTER_BOUNDS');ck(not z['independence_verified']);ck(not z['bounds_verified'])
# Duplicate support string and distinct IDs not sufficient for independent acquisition.
# Check future-only packet and logical unit mismatch.
x=copy.deepcopy(fixture);x['noise']['available_at_exclusive']=100;x['noise']['q']='NOT_DECODED'
ck(run(x)['reasons']==['EXTERNAL_AVAILABILITY_OUTSIDE_DECLARED_PAST'])
x=copy.deepcopy(fixture);x['model']['time_unit']='ms';ck(run(x)['status']=='REFUSED')
out=dict(sha256=hashlib.sha256(Path(a.candidate).read_bytes()).hexdigest(),checks=checks,accepted_valid_spectra=cases,too_long_exact_representation_refused=short,wide_interval_raw_negative_lower=wide,scope='conditional outer consistency, not causal identification; declared covariances can be false')
Path(a.out).write_text(json.dumps(out,indent=2)+'\n');print(out)
