"""Deterministic per-chain diagnostics assembled after frozen primary analysis."""
from run import R,csvread,csvwrite,run,moment,ess,sha
import numpy as np
rows=[]
for p in csvread('CONFIRM_PLAN.csv'):
    a=run(p);e,m,m2,m4,sk=moment(a)
    z={**p,'E_mean':e,'M_mean':m,'m2_mean':m2,'m4_mean':m4,'sk_mean':sk,
       'ess_E':ess(a[:,1]),'ess_m2':ess(a[:,2]**2),'ess_S':ess(a[:,3]),'ess_m':ess(a[:,2]),'sha256':sha(R/p['raw'])}
    z['qualified_chain']=int(min(z[k] for k in ['ess_E','ess_m2','ess_S']+(['ess_m'] if p['idx']=='FIELD' else []))>=30)
    rows.append(z)
csvwrite('summary.csv',rows)
