"""Actual finite inverse catalogue plus separate simulator intervention Monte Carlo."""
import argparse,hashlib,importlib.util,json,math,sys
from pathlib import Path
import numpy as np
from scipy.special import gamma
from scipy.integrate import quad
def main():
 p=argparse.ArgumentParser();p.add_argument('core',type=Path);p.add_argument('raw',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
 spec=importlib.util.spec_from_file_location('s133_core',str(a.core));c=importlib.util.module_from_spec(spec);sys.modules[spec.name]=c;spec.loader.exec_module(c)
 z=np.load(a.raw,allow_pickle=False);rng=np.random.default_rng(1330211);count=0;cases=[];moments=[]
 def ck(v):
  nonlocal count
  assert v;count+=1
 def coord(cid,level,role):
  return {'id':cid,'level':level,'scale':level,'role':role,'field':None,'backend':'external','kind':'numeric','quantity_type':'exact_simulator_bank_token','unit':'dimensionless','support':'declared simulator hypothesis'}
 def pkt(x,obs=False):
  r={'status':'declared_bound','provenance':'simulator bank token, not measured spectrum','bounds':[int(x),int(x)]}
  if obs:r.update(available_at_exclusive=128,resolution_declared=True,independence_declared=False)
  return r
 for g in sorted(set(z['group'])):
  ii=np.where(z['group']==g)[0];sp=str(z['split'][ii[0]]);cx=str(z['context'][ii[0]])
  # Full simulator potential outcomes: truth label changes under T, not S;
  # observation bank changes under either toggle. These are do-operations
  # only in the stated simulator, not estimated from measured signatures.
  ix={(int(z['T'][i]),int(z['S'][i])):i for i in ii};label=np.array([[z['label'][ix[(T,S)]] for S in (0,1)] for T in (0,1)])
  O=np.array([[z['O'][ix[(T,S)]] for S in (0,1)] for T in (0,1)])
  ck(np.all(label[:,0]==label[:,1]));ck(np.all(label[0]<label[1]));ck(np.array_equal(O,[[0,1],[1,0]]))
  for T in (0,1):
   i=ix[T,0];rate=z['rates'][i];q=float(z['q'][i]);finite=float(gamma(q+1)*np.mean(rate**(-(q+1))))
   integral=quad(lambda t: t**q*np.exp(-t*rate).mean(),0,np.inf,epsabs=1e-9,epsrel=1e-9,limit=200)[0]
   ck(abs(finite-integral)/finite<1e-8)
   ck(np.all(rate>0));ck(abs(z['r'][i]-(z['D'][i]+z['beta'][i])/z['a'][i])<1e-14)
   moments.append({'group':int(g),'split':sp,'T':T,'q':q,'D':float(z['D'][i]),'a':float(z['a'][i]),'beta':float(z['beta'][i]),'L':int(z['L'][i]),'floor':float(z['floor'][i]),'r':float(z['r'][i]),'reference_D':float((q+1)*z['a'][i]-z['beta'][i]),'label':int(z['label'][i]),'finite_moment':finite,'independent_integral_relative_error':abs(finite-integral)/finite,'minimum_discrete_rate':float(rate.min())})
  hyps=[{'id':f'T{T}S{S}','labels':{'target':str(T),'sensor':str(S),'marginality':str(int(label[T,S]))},
         'predictions':{'raw':pkt(O[T,S]),'pulse':pkt(T)}} for T in (0,1) for S in (0,1)]
  names=[h['id'] for h in hyps]
  for i in ii:
   T,S=int(z['T'][i]),int(z['S'][i]);o=int(z['O'][i]);pulse=int(z['pulse_target'][i])
   req={'schema':'tlog-finite-inverse-v1','cutoff_exclusive':128,'questions':['target','sensor','marginality'],
    'coordinates':[coord('raw','micro','flux'),coord('pulse','macro','target')],
    'observations':{'raw':pkt(o,True),'pulse':pkt(pulse,True)},'views':[{'id':'raw','coordinates':['raw'],'extends':[]},{'id':'joint','coordinates':['pulse'],'extends':['raw']}],
    'catalog':{'id':f'simulator-group-{g}','provenance':'fully specified simulator; finite hypothesis universe only','available_at_exclusive':0,'frozen_before_observation_declared':True,'hypotheses':hyps},
    'mc':{'draws':4,'seed':133}}
   out=c.finite_inverse_catalog(req);v=out['views']
   exact=[h['id'] for h in hyps if h['predictions']['raw']['bounds']==[o,o]]
   joint=[h for h in exact if int(h[1])==pulse]
   ck(v['raw']['not_excluded_ids']==sorted(exact));ck(v['joint']['not_excluded_ids']==sorted(joint));ck(len(exact)==2 and len(joint)==1)
   ck((f'T{T}S{S}' in joint)==(pulse==T))
   # Uniform resampling conditional on catalogue row membership is observational
   # only, and its sample counts have no role in exact elimination.
   mc=[]
   for draws in (8,32,128):
    sample=rng.integers(0,4,size=draws);raw_counts=[int(sum(names[j]==h for j in sample)) for h in exact]
    joint_counts=[int(sum(names[j]==h for j in sample)) for h in joint]
    mc.append({'draws':draws,'raw_member_counts':raw_counts,'joint_member_counts':joint_counts,'fraction_of_catalog_draws_raw':sum(raw_counts)/draws,'fraction_of_catalog_draws_joint':sum(joint_counts)/draws})
   cases.append({'group':int(g),'split':sp,'context':cx,'world':f'T{T}S{S}','target_label':int(z['label'][i]),'observation_token':o,'pulse_token':pulse,'raw_exact_ids':exact,'joint_exact_ids':joint,'truth_in_joint':f'T{T}S{S}' in joint,'MC':mc,'scope':'exact simulator bank tokens, not acquired noisy trajectory inference'})
 # Separate Monte Carlo intervention estimates, over independent groups sampled
 # with replacement and fixed S or T. No conditioning on post-intervention O.
 # All group sets explicitly stratified; both effects of T and S are known.
 effects={}
 for sp in ('DEV','CAL','HELD','TRANSFER'):
  groups=sorted(set(z['group'][z['split']==sp]));d=[]
  for g in groups:
   i=np.where(z['group']==g)[0];d.append(int(z['label'][i[-1]]-z['label'][i[0]]))
  d=np.array(d,float);sample=rng.integers(len(d),size=(4000,len(d)));draw=d[sample].mean(axis=1)
  effects[sp]={'target_toggle_mean_label_delta':float(d.mean()),'group_bootstrap_interval':np.quantile(draw,[.025,.975]).tolist(),'sensor_toggle_physical_label_delta':0,'target_toggle_observed_bank_delta_at_S_normal':1,'target_toggle_observed_bank_delta_at_S_swap':-1,'sensor_toggle_observed_bank_delta_at_T_A':1,'sensor_toggle_observed_bank_delta_at_T_B':-1,'scope':'simulator do actions only; label ordinal index not physical magnitude'}
 out={'assertions':count,'moments':moments,'cases':cases,'interventions':effects,'core_sha256':hashlib.sha256(a.core.read_bytes()).hexdigest(),'scope':'finite simulator tokens and causal potential outcomes separately; no causal inference from observed fields'}
 a.output.write_text(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+'\n')
if __name__=='__main__':main()
