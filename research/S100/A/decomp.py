"""Descriptive exact decomposition of endpoint changes, not a fitted law.
Endpoint ratio CI combines independent cell-bootstrap draws with fixed seeds.
"""
import csv,pathlib,json,math
import numpy as np
p=pathlib.Path(__file__).resolve().parent
def read(f):
 with open(f,newline='') as h:return list(csv.DictReader(h))
r=read(p/'aggregate.csv'); s=read(p/'summary.csv'); ext=p/'extension_D4_L20'/'aggregate_HELD.csv'
if ext.exists():s.extend(read(p/'extension_D4_L20'/'summary_HELD.csv'))
def boot(row):
 D,L=int(row['D']),int(row['L']); n=int(row['n_chains']); k=int(row['boot_n'])
 arr=np.array([[float(z[x]) for x in ('m2_mean','m4_mean','sk_mean')] for z in s if int(z['D'])==D and int(z['L'])==L and z['regime']=='critical'])
 assert arr.shape==(n,3)
 rng=np.random.Generator(np.random.PCG64(int(row['boot_seed'])))
 m2,m4,sk=arr[rng.integers(0,n,size=(k,n))].mean(axis=1).T
 U=1-m4/(3*m2*m2)
 x=np.full(k,np.nan);pos=(m2*L**D/sk-1)>0
 x[pos]=np.sqrt((m2*L**D/sk-1)[pos])/(2*L*math.sin(math.pi/L))
 g4=3*U/x**D
 return U,x,g4
rows=[]
for d in (2,3,4,5):
 all4=sorted([x for x in r if int(x['D'])==d],key=lambda x:int(x['L']))
 first=all4[0]; held=all4[-1]
 if d==4 and ext.exists(): helds=[held,*read(ext)]
 else: helds=[held]
 for h in helds:
  D=d; t=math.log(float(h['g4'])/float(first['g4']))
  u=math.log(float(h['binder'])/float(first['binder']))
  xi=-D*math.log(float(h['xi_over_L'])/float(first['xi_over_L']))
  assert abs(t-u-xi)<1e-12
  b=float(h['L'])/float(first['L'])
  U0,x0,g0=boot(first);U1,x1,g1=boot(h)
  sel=np.isfinite(g0)&np.isfinite(g1)&(g0>0)&(g1>0)&(U0>0)&(U1>0)
  ratio_ci=np.quantile(g1[sel]/g0[sel],[.025,.975]).tolist() if sel.any() else [None,None]
  bind_ci=np.quantile(np.log(U1[sel]/U0[sel]),[.025,.975]).tolist() if sel.any() else [None,None]
  xi_ci=np.quantile(-D*np.log(x1[sel]/x0[sel]),[.025,.975]).tolist() if sel.any() else [None,None]
  rows.append(dict(D=d,L0=int(first['L']),L=int(h['L']),b=b,q_0=int(first['qualified']),q_end=int(h['qualified']),
                   u0=float(first['g4']),u_end=float(h['g4']),relative_change_percent=100*(float(h['g4'])/float(first['g4'])-1),
                   delta_ln_g4=t,delta_ln_binder=u,minus_D_delta_ln_xi_over_L=xi,
                   identity_error=t-u-xi,local_power=t/math.log(b),Tlog_D4=(D-4)*math.log(b),
                   ratio_ci95=ratio_ci,delta_ln_binder_ci95=bind_ci,delta_ln_xi_over_L_component_ci95=xi_ci,bootstrap_valid=int(sel.sum()),bootstrap_requested=len(sel)))
with open(p/'ENDPOINT_DECOMPOSITION.json','w') as f:json.dump(rows,f,indent=2,sort_keys=True);f.write('\n')
print(json.dumps(rows,indent=2))
