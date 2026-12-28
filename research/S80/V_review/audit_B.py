"""Independent S80-B fit/score/gate audit; no import of bank runner."""
from pathlib import Path
import argparse,json,hashlib
import numpy as np
from common_audit import sha,load,close,holm
from scipy.special import expit
def design(m,t):
 t=np.asarray(t);q=np.exp(t);o=np.ones_like(t);z=0*o
 if m=='LOG_INTEGRAL': return np.array([o,t,t**2/2,t**3/3]).T,np.array([z,o,t,t**2]).T
 if m=='LENGTH_POLY':
  x=np.expm1(t);return np.array([o,x,x**2/2,x**3/3]).T,np.array([z,q,q*x,q*x*x]).T
 if m=='POWER':return np.array([o,t,np.expm1(.55*t),np.expm1(-.55*t)]).T,np.array([z,o,.55*q**.55,-.55*q**-.55]).T
 if m=='SATURATING':
  x=q/(.6+q);y=q/(3+q);return np.array([o,t,x-.625,y-.25]).T,np.array([z,o,x*(1-x),y*(1-y)]).T
 if m=='SPLINE':
  x=t.clip(0);y=(t-.65).clip(0);return np.array([o,t,.5*x**2,.5*y**2]).T,np.array([z,o,x,y]).T
 if m=='CONSTANT':return np.array([o,t]).T,np.array([z,o]).T
 raise ValueError(m)
def regenerate(g,X,Y):
 rng=np.random.default_rng(g['seed']);r=float(rng.choice([2,4,6]));b,br=map(float,rng.uniform(-.4,.4,2));l0=float(rng.choice([.125,.5,1,4,16]));a,c,e=rng.uniform(-.4,.4,3)
 freq=rng.uniform(2.2,4.2);k=rng.uniform(.65,1.8);knot=rng.uniform(.1,1.4);phase=rng.uniform(-1,1)
 close([a,c,e,b,br,freq,k,knot,phase],g['parameters']);assert (r,l0)==(g['r'],g['L0'])
 def curve(t):
  q=np.exp(t);fam=g['family']
  if fam=='log_flow':F=t*(a+t*(c*.5+e*t/3));D=a+t*(c+e*t)
  elif fam=='length_power':F=a*t+c*np.expm1(.55*t)+e*np.expm1(-.55*t);D=a+.55*c*q**.55-.55*e*q**-.55
  elif fam=='saturating':F=a*t+c*(q/(q+.6)-.625)+e*(q/(q+3)-.25);D=a+c*.6*q/(q+.6)**2+e*3*q/(q+3)**2
  elif fam=='log_periodic':F=a*t+(.25+.3*c)*(np.sin(freq*t+phase)-np.sin(phase))+e*t*t/6;D=a+(.25+.3*c)*freq*np.cos(freq*t+phase)+e*t/3
  elif fam=='smooth_crossover':
   u=4*k*(t-knot);F=a*t+(c+.35)*(np.logaddexp(0,u)-np.logaddexp(0,-4*k*knot))/(4*k)+e*t*t/4;D=a+(c+.35)*expit(u)+.5*e*t
  elif fam=='two_crossover':
   u=4*k*(t-knot);v=5*k*(t-knot-.6);F=a*t+(c+.45)*(np.logaddexp(0,u)-np.logaddexp(0,-4*k*knot))/(4*k)-(e+.45)*(np.logaddexp(0,v)-np.logaddexp(0,-5*k*(knot+.6)))/(5*k);D=a+(c+.45)*expit(u)-(e+.45)*expit(v)
  else:raise AssertionError(fam)
  return F+b,D
 fx,dx=curve(X);fy,dy=curve(Y);rx=br+r*X;ry=br+r*Y
 for k,target in [('support_log_q',rx+fx+rng.normal(0,.04,len(X))),('support_log_r',rx+rng.normal(0,.04,len(X))),('support_dq',r+dx+rng.normal(0,.09,len(X))),('support_dr',r+rng.normal(0,.09,len(X))),('target_log_q',ry+fy+rng.normal(0,.04,len(Y))),('target_log_r',ry+rng.normal(0,.04,len(Y))),('true_f_target',fy),('true_d_target',dy)]:close(target,g[k],atol=1e-12)
def run(b):
 p=load(b/'protocol.json');dev=load(b/'dev/groups.json');held=load(b/'held/groups.json');fit=load(b/'dev/fit.json');preds=load(b/'held/predictions.json');s=load(b/'held/summary.json')
 assert sha((b/'protocol.json').read_bytes())==fit['protocol_sha'];assert sha((b/'run_s80b.py').read_bytes())==fit['source_sha']
 for split,groups in [('DEV',dev),('HELD',held)]:
  q=p['groups'][split]
  assert [(g['seed'],g['family']) for g in groups]==[(q['seed_start']+i*q['per_family']+j,f) for i,f in enumerate(q['families']) for j in range(q['per_family'])]
 assert not {g['seed'] for g in dev}&{g['seed'] for g in held}
 X=np.array(p['support_t_log_L_over_L0']);Y=np.array(p['target_t_log_L_over_L0']);I=np.array(p['interval_index_pairs']);contr=lambda x:np.diff(x[I],axis=1).ravel()
 assert not set(X)&set(Y)
 count=0;maxdelta=0.;maxgrad=0.
 for g in dev+held:regenerate(g,X,Y);count+=len(X)*4+len(Y)*4+11
 def audit_record(m,g,a,row,held_flag):
  nonlocal count,maxdelta,maxgrad
  v,d=design(m,X);M=np.r_[v/(.04*np.sqrt(2)),d/(.09*np.sqrt(2))]
  y=np.r_[(np.array(g['support_log_q'])-g['support_log_r'])/(.04*np.sqrt(2)),(np.array(g['support_dq'])-g['support_dr'])/(.09*np.sqrt(2))]
  q=12*a*np.mean(M*M,axis=0);q[0]=0;coef=np.array(row['coef'])
  error=M@coef-y;grad=M.T@error+q*coef
  maxgrad=max(maxgrad,float(np.max(abs(grad))))
  assert np.max(abs(grad))<2e-7,(m,g['seed'],a,grad)
  pv=contr(design(m,Y)[0]@coef);close(pv,row['pred']);maxdelta=max(maxdelta,float(max(abs(pv-np.array(row['pred'])))))
  mv=contr(np.array(g['target_log_q'])-g['target_log_r']);et=(pv-mv)**2;tt=(pv-contr(np.asarray(g['true_f_target'])))**2
  assert g['seed']==row['seed']
  if held_flag: assert g['family']==row['family'];close(et,row['error_measured']);close(tt,row['error_true'])
  else:close(et.mean(),row['mse'])
  count+=len(grad)+len(pv)+len(et)+len(tt)+1
  return et,tt
 sel={}
 for m,rows in fit['dev_rows'].items():
  losses=[]
  for r in rows:
   es=np.array([audit_record(m,g,r['alpha'],f,False)[0] for g,f in zip(dev,r['fits'])])
   close(es.mean(),r['mse']);losses.append(es.mean());count+=1
  i=np.argmin(losses);assert rows[i]['alpha']==fit['selected'][m]['alpha'];close(losses[i],fit['selected'][m]['mse']);sel[m]=float(losses[i])
 best=min([m for m in sel if m not in {'CONSTANT','LOG_INTEGRAL'}],key=sel.get);assert fit['best_matched_alternative']==best==s['best_matched_alternative']
 losses={};f=np.array([r['family'] for r in held]);unseen=~np.isin(f,p['groups']['DEV']['families']);parts={'all':np.ones(len(f),bool),'unseen':unseen}|{k:f==k for k in set(f)}
 for m,ps in preds.items():
  et,tt=map(np.asarray,zip(*(audit_record(m,g,fit['selected'][m]['alpha'],row,True) for g,row in zip(held,ps))))
  losses[m]=et.mean(axis=1)
  for k,mask in parts.items():
   expected=dict(groups=mask.sum(),mse=et[mask].mean(),true_mse=tt[mask].mean(),interpolation=et[mask,:2].mean(),extrapolation=et[mask,2:].mean())
   for key,v in expected.items():close(v,s['losses'][m][k][key]);count+=1
 gains=[losses['CONSTANT']-losses['LOG_INTEGRAL'],losses[best]-losses['LOG_INTEGRAL'],(losses[best]-losses['LOG_INTEGRAL'])[unseen]];ps=[]
 for i,x in enumerate(gains):
  row=s['gates'][i];r=np.random.default_rng(8002911+i)
  boot=np.mean(x[r.choice(len(x),size=(20000,len(x)),replace=True)],axis=1)
  # np.choice indices and np.choice values consume same RNG for replace=True.
  ci=np.quantile(boot,[.025,.975]);pval=(1+np.count_nonzero(np.mean((2*r.integers(2,size=(19999,len(x)))-1)*x,axis=1)>=x.mean()))/20000
  close(x.mean(),row['gain']);close(ci,row['ci95']);close(pval,row['p']);ps.append(pval);count+=4
 for i,ph in enumerate(holm(ps)):
  close(ph,s['gates'][i]['holm']);assert bool(ph<=.05 and s['gates'][i]['ci95'][0]>.0025)==s['gates'][i]['pass'];count+=2
 penalties={k:np.mean((losses['LOG_INTEGRAL']-losses[best])[mask]) for k,mask in parts.items() if k not in {'all','unseen'}}
 for k,v in penalties.items():close(v,s['gates'][3]['penalties'][k]);count+=1
 assert bool(max(penalties.values())<=.01)==s['gates'][3]['pass']
 return dict(checks=count,DEV=len(dev),HELD=len(held),unseen=int(unseen.sum()),held_predictions=sum(len(r)*4 for r in preds.values()),DEV_selected=fit['selected'],comparator=best,gates=s['gates'],max_independent_prediction_delta=maxdelta,max_stationarity_residual=maxgrad,qualification='Synthetic held scale targets measured separately from fit; model class test, not proof of universal log law')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--bank',type=Path,required=True);print(json.dumps(run(p.parse_args().bank),indent=2))
