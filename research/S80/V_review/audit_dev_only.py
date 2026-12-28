"""Additional independent DEV/CAL tests valid even if HELD not opened."""
import argparse,json
from pathlib import Path
import numpy as np
import audit_A as A,audit_B as B,audit_C as C,audit_D as D
p=argparse.ArgumentParser();p.add_argument('--campaign-root',type=Path,required=True);a=p.parse_args().campaign_root
a0=A.load(a/'A/dev/groups.json');ma=0.;na=0
for g in a0:
 x=A.make(g)
 for v in g['views']:
  n=v['n'];x0=x[:n];assert A.dig(x0)==v['cloud_sha256']
  for key,pts in {'full':A.canonical(x0,n),'stride':x0[::int(np.ceil(n/420))],'canon':A.canonical(x0,min(n,420))}.items():
   for metric in ('raw','std'):
    for k,z in zip(('median','pool'),A.estimates(pts,metric=='std')):
     q=v['original'][key+'_'+metric+'_'+k]['value'];A.close(z,q);ma=max(ma,abs(z-q));na+=1
b=a/'B';bp=B.load(b/'protocol.json');dev=B.load(b/'dev/groups.json');f=B.load(b/'dev/fit.json');X=np.asarray(bp['support_t_log_L_over_L0']);Y=np.asarray(bp['target_t_log_L_over_L0']);I=np.asarray(bp['interval_index_pairs']);contr=lambda x:np.diff(x[I],axis=1).ravel();mx=0.;mg=0.;nb=0
for g in dev:B.regenerate(g,X,Y)
for m,rows in f['dev_rows'].items():
 v,d=B.design(m,X);M=np.r_[v/(.04*np.sqrt(2)),d/(.09*np.sqrt(2))]
 for r in rows:
  for g,row in zip(dev,r['fits']):
   y=np.r_[(np.array(g['support_log_q'])-g['support_log_r'])/(.04*np.sqrt(2)),(np.array(g['support_dq'])-g['support_dr'])/(.09*np.sqrt(2))]
   q=12*r['alpha']*np.mean(M*M,axis=0);q[0]=0;cc=np.asarray(row['coef']);grad=M.T@(M@cc-y)+q*cc;mg=max(mg,np.max(abs(grad)));assert max(abs(grad))<2e-7
   pv=contr(B.design(m,Y)[0]@cc);B.close(pv,row['pred']);mx=max(mx,np.max(abs(pv-row['pred'])));nb+=1
f=C.load(a/'C/fit.json');dev=C.load(a/'C/DEV.json');cal=C.load(a/'C/CAL.json');maxgrad=0.;maxridge=0.;nc=0
for g in dev+cal:C.gencheck(g)
for w in [64,128,256]:
 base,ctx,Y,tr,raw,ab=C.data(dev,w,f['keys']);m=f['meta'][str(w)];C.verifies_scale(base,m['base']);C.verifies_scale(raw.reshape(len(raw),-1),m['raw']);aa,bb=ab[:,0],ab[:,1]
 for d0,ss in [(m['cond'],m['condsc']),(m['cross'],m['crosssc'])]+list(zip(m['random'],m['randomsc'])):
  C.check_transform(aa,bb,ctx,Y,d0);_,rr=C.residual(aa,bb,ctx,d0);C.verifies_scale(rr,ss)
 X,_,_,Y,t=C.features(dev,w,f)
 for k,q in f['models'][str(w)].items():
  R=C.lin(X[k],q['reg'])-t;m=np.max(abs(X[k].T@R+10*np.asarray(q['reg']['coef'])));maxridge=max(maxridge,m);assert m<1e-7
  pd=C.expit(C.lin(X[k],q['class']));grad=X[k].T@(pd-Y)+np.asarray(q['class']['coef'])/.05;maxgrad=max(maxgrad,max(abs(grad)));assert max(abs(grad))<.015;nc+=1
gs=D.load(a/'D/dev/groups.json');md=0.;nv=0
for g in gs:
 p,d,c,g0=g['p'],g['D'],g['c'],g['true_initial_g'];b=np.array([r['b'] for r in g['scales']]);y=np.log(g0)-D.logistic(np.log(g0),np.asarray(d),b,4,1.,'log');obs=np.array([r['true_log_g'] for r in g['scales']]);D.close(y,obs,atol=1e-8);md=max(md,np.max(abs(y-obs)))
 for r in g['scales']:D.close(D.var(np.exp(r['true_log_g']),p)[0],r['exact_local_variance'],atol=5e-10);nv+=1
print(json.dumps({'A':{'DEV_groups':len(a0),'factorized_values':na,'max_abs_delta':ma},'B':{'DEV_groups':96,'fits':nb,'pred_max_abs_delta':mx,'max_gradient':mg},'C':{'DEV_groups':len(dev),'CAL_groups':len(cal),'model_pairs':nc,'logistic_max_gradient':maxgrad,'ridge_max_gradient':maxridge},'D':{'DEV_groups':len(gs),'ODE_max_abs_delta':md,'variance_checks':nv},'scope':'DEV/CAL ONLY, no HELD or scientific adoption'},indent=2))
