"""Independent archived fit/score audit, separate algebra implementation. Does not import runner."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path(__file__).resolve().parent);p.add_argument('--dev-only',action='store_true');a=p.parse_args();root=a.root
 read=lambda f:json.loads((root/f).read_text())
 fit=read('dev/fit.json'); protocol=read('protocol.json');dev=read('dev/groups.json')
 t=protocol['support_t_log_L_over_L0']; v=protocol['target_t_log_L_over_L0']; pairs=protocol['interval_index_pairs']
 checks=0; maxp=0.; maxg=0.
 def design(m,points):
  values=[]; slopes=[]
  for x in points:
   L=np.exp(x)
   if m=='LOG_INTEGRAL':v=[1,x,x*x/2,x*x*x/3];s=[0,1,x,x*x]
   elif m=='LENGTH_POLY':
    u=np.expm1(x);v=[1,u,u*u/2,u*u*u/3];s=[0,L,L*u,L*u*u]
   elif m=='POWER':v=[1,x,np.expm1(.55*x),np.expm1(-.55*x)];s=[0,1,.55*np.exp(.55*x),-.55*np.exp(-.55*x)]
   elif m=='SATURATING':v=[1,x,L/(.6+L)-.625,L/(3+L)-.25];s=[0,1,.6*L/(.6+L)**2,3*L/(3+L)**2]
   elif m=='SPLINE':
    h1=max(x,0.);h2=max(x-.65,0.);v=[1,x,h1*h1/2,h2*h2/2];s=[0,1,h1,h2]
   elif m=='CONSTANT':v=[1,x];s=[0,1]
   else:raise ValueError(m)
   values.append(v);slopes.append(s)
  return np.asarray(values),np.asarray(slopes)
 def calc(g,m,alpha,coef):
  nonlocal checks,maxp,maxg
  V,D=design(m,t);T,_=design(m,v); c=np.asarray(coef)
  y=np.array(g['support_log_q'])-np.array(g['support_log_r']); dy=np.array(g['support_dq'])-np.array(g['support_dr'])
  W=np.vstack([V/(np.sqrt(2)*.04),D/(np.sqrt(2)*.09)])
  targ=np.r_[y/(np.sqrt(2)*.04),dy/(np.sqrt(2)*.09)]
  scale2=np.einsum('ij,ij->j',W,W)/len(W)
  grad=(W.T@(W@c-targ))/len(W);grad[1:]+=alpha*scale2[1:]*c[1:]
  maxg=max(maxg,float(np.max(np.abs(grad))));assert max(abs(grad))<1e-7;checks+=len(c)
  pred=np.array([(T[j]-T[i])@c for i,j in pairs])
  target=np.array(g['target_log_q'])-np.array(g['target_log_r']);target=np.array([target[j]-target[i] for i,j in pairs])
  true=np.array(g['true_f_target']);true=np.array([true[j]-true[i] for i,j in pairs])
  return pred,(pred-target)**2,(pred-true)**2
 def compare(x,y,tol=1e-10):
  nonlocal maxp,checks
  delta=np.max(np.abs(np.asarray(x)-np.asarray(y)));maxp=max(maxp,float(delta));assert delta<tol,delta;checks+=np.asarray(x).size
 for m,rows in fit['dev_rows'].items():
  for row in rows:
   losses=[]
   for g,f in zip(dev,row['fits']):
    assert g['seed']==f['seed'];checks+=1
    pred,loss,_=calc(g,m,row['alpha'],f['coef']);compare(pred,f['pred']);compare(loss.mean(),f['mse']);losses.append(loss.mean())
   compare(np.mean(losses),row['mse'])
  best=min(rows,key=lambda r:r['mse']);assert fit['selected'][m]['alpha']==best['alpha'];checks+=1;compare(fit['selected'][m]['mse'],best['mse'])
 best=min([m for m in fit['selected'] if m not in ['CONSTANT','LOG_INTEGRAL']],key=lambda m:fit['selected'][m]['mse'])
 assert best==fit['best_matched_alternative'];checks+=1
 heldpred=0
 if not a.dev_only:
  held=read('held/groups.json');preds=read('held/predictions.json');summary=read('held/summary.json')
  assert len({g['seed'] for g in dev+held})==len(dev)+len(held);checks+=1
  fs=np.array([g['family'] for g in held]); unseen=~np.isin(fs,protocol['groups']['DEV']['families'])
  masks={'all':np.ones(len(fs),bool),'unseen':unseen,**{f:fs==f for f in np.unique(fs)}}
  errors={}
  for m,rows in preds.items():
   e=[];et=[]
   for g,row in zip(held,rows):
    assert g['seed']==row['seed'] and g['family']==row['family'];checks+=2
    pred,loss,true=calc(g,m,fit['selected'][m]['alpha'],row['coef'])
    compare(pred,row['pred']);compare(loss,row['error_measured']);compare(true,row['error_true']);heldpred+=len(pred);e.append(loss);et.append(true)
   e=np.array(e);et=np.array(et);errors[m]=e.mean(axis=1)
   for k,mask in masks.items():
    s=summary['losses'][m][k]
    compare(e[mask].mean(),s['mse']);compare(et[mask].mean(),s['true_mse']);compare(e[mask,:2].mean(),s['interpolation']);compare(e[mask,2:].mean(),s['extrapolation']);assert s['groups']==int(mask.sum());checks+=1
  xs=[errors['CONSTANT']-errors['LOG_INTEGRAL'],errors[best]-errors['LOG_INTEGRAL'],(errors[best]-errors['LOG_INTEGRAL'])[unseen]]
  pvals=[]
  for i,x in enumerate(xs):
   rng=np.random.default_rng(8002911+i)
   # Same random draws specified by protocol, but independent index evaluation/loop form.
   ix=rng.choice(x,(20000,len(x)),replace=True); boot=ix.sum(axis=1)/len(x)
   signs=rng.integers(2,size=(19999,len(x))); score=(2*signs-1)@x/len(x)
   pv=(1+np.count_nonzero(score>=x.mean()))/20000
   gate=summary['gates'][i];compare(x.mean(),gate['gain']);compare(np.quantile(boot,[.025,.975]),gate['ci95']);compare(pv,gate['p'],tol=.000051);pvals.append(gate['p'])
  order=np.argsort(pvals);hm=np.zeros(3);running=0
  for i,k in enumerate(order):running=max(running,min(1.,pvals[k]*(3-i)));hm[k]=running
  for k,g in enumerate(summary['gates'][:3]):compare(hm[k],g['holm']);assert g['pass']==bool(hm[k]<=.05 and g['ci95'][0]>.0025);checks+=1
  pen={f:summary['losses']['LOG_INTEGRAL'][f]['mse']-summary['losses'][best][f]['mse'] for f in np.unique(fs)}
  for f,x in pen.items():compare(x,summary['gates'][3]['penalties'][f])
  assert summary['gates'][3]['pass']==bool(max(pen.values())<=.01);checks+=1
  assert summary['adoption']==all(g['pass'] for g in summary['gates']);checks+=1
 print(json.dumps({'scope':'independent rederivation of fit stationarity, predictions, group losses/selection/gates; no monolith imported','dev_only':a.dev_only,'checks':int(checks),'held_scalar_predictions':heldpred,'max_numeric_delta':maxp,'max_stationarity_gradient':maxg,'passed':True},sort_keys=True))
if __name__=='__main__':main()
