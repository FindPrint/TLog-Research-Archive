"""Independent S80-C metrology, residual-model, abstention and gate audit."""
from pathlib import Path
import argparse,json
import numpy as np
from scipy.special import expit
from common_audit import sha,load,close,holm,wilson_upper
def val(k,f,qualified):
 x=f['value']
 if k=='SpectralRegime':
  return {'powerlaw_fbm':1.,'nonqualified_spectrum':0.}.get(x,np.nan)
 if not isinstance(x,(float,int)) or not np.isfinite(x):return np.nan
 if qualified and k=='LevinaBickel' and (((f.get('known_support') or {}).get('qualification') or {}).get('status')!='AVAILABLE_DESCRIPTIVE'):return np.nan
 if qualified and k=='MaxLyapunov' and f.get('support_qualification')!='AVAILABLE_LOCAL_DESCRIPTIVE':return np.nan
 return float(x)
def standard(x,s):
 a=np.asarray(s['a'],bool);m=np.asarray(s['m']);sd=np.asarray(s['s']);z=(np.where(np.isfinite(x),x,m)-m)/sd
 return z*a
def mask(x):
 ok=np.isfinite(x);return np.concatenate([np.nan_to_num(x,nan=0.,posinf=0.,neginf=0.),ok.astype(float)],axis=1)
def lin(X,r):return X@np.asarray(r['coef'])+np.asarray(r['intercept'])
def verifies_scale(x,s):
 m=np.array([np.mean(v[np.isfinite(v)]) if np.isfinite(v).any() else 0 for v in x.T]);z=np.where(np.isfinite(x),x,m);sd=np.std(z,axis=0);active=sd>np.maximum(1e-12,np.abs(m)*1e-12)
 close(m,s['m']);close(np.where(active,sd,1),s['s']);assert np.array_equal(active,s['a'])
def check_transform(a,b,ctx,Y,m):
 ix=Y==0;verifies_scale(np.r_[a[ix],b[ix]],m['scale']);verifies_scale(ctx[ix],m['ctxscale'])
 az,bz,c=standard(a,m['scale']),standard(b,m['scale']),standard(ctx,m['ctxscale'])
 for i,z in enumerate(m['fits']):
  j=m['perm'][i];ok=ix&np.isfinite(a[:,j])&np.isfinite(b[:,i]);assert ok.sum()==z['available_n']
  X=np.c_[az,c,np.isfinite(a)] if m['cross'] else np.c_[az[:,j],c]
  if ok.sum()<8:assert z['fit'] is None and z['sd'] is None;continue
  X=X[ok];y=bz[ok,i];coef=np.asarray(z['fit']['coef']);err=lin(X,z['fit'])-y
  assert np.max(np.abs(X.T@err+10*coef))<1e-7;assert abs(np.mean(err))<1e-8
  sd=np.std(err)
  if sd>1e-8:close(sd,z['sd'])
  else:assert z['sd'] is None
def residual(a,b,ctx,m):
 z=standard(a,m['scale']);y=standard(b,m['scale']);c=standard(ctx,m['ctxscale'])
 R=np.full(a.shape,np.nan);D=np.full(a.shape,np.nan)
 for i,r in enumerate(m['fits']):
  j=m['perm'][i];ok=np.isfinite(a[:,j])&np.isfinite(b[:,i])
  D[ok,i]=y[ok,i]-z[ok,j]
  if r['fit'] is not None and r['sd'] is not None:
   X=np.concatenate([z,c,np.isfinite(a)],1) if m['cross'] else np.column_stack([z[:,j],c])
   R[ok,i]=(y[ok,i]-lin(X[ok],r['fit']))/r['sd']
 return D,R
def data(groups,w,keys):
 v=[(g,c,c['views'][[64,128,256].index(w)]) for g in groups for c in g['cases']]
 base=np.array([a['base'] for g,c,a in v]);ctx=np.array([g['ctx'] for g,c,a in v]);Y=np.array([c['label'] for g,c,a in v]);target=np.array([c['target'] for g,c,a in v])
 raw=np.array([[[val(k,a[ch][k],False) for k in keys] for ch in ('a','b')] for g,c,a in v])
 ab=np.array([[[val(k,a[ch][k],True) for k in keys] for ch in ('a','b')] for g,c,a in v])
 return base,ctx,Y,target,raw,ab
def features(g,w,f):
 base,ctx,Y,target,raw,ab=data(g,w,f['keys']);m=f['meta'][str(w)]
 x=standard(base,m['base']);r=raw.reshape(len(raw),-1);r=mask(np.where(np.isfinite(r),standard(r,m['raw']),np.nan));a,b=ab[:,0],ab[:,1]
 D,R=residual(a,b,ctx,m['cond']);_,C=residual(a,b,ctx,m['cross']);DS=mask(D);RS=mask(np.where(np.isfinite(R),standard(R,m['condsc']),np.nan));CS=mask(np.where(np.isfinite(C),standard(C,m['crosssc']),np.nan))
 core=np.column_stack([x,r]);X={'BASE':x,'RAW':core,'SIGN':np.column_stack([core,DS]),'COND':np.column_stack([core,RS]),'CROSS':np.column_stack([core,CS])}
 for i,(q,s) in enumerate(zip(m['random'],m['randomsc'])):
  _,z=residual(a,b,ctx,q);X['P'+str(i)]=np.column_stack([core,mask(np.where(np.isfinite(z),standard(z,s),np.nan))])
 if w==128:
  for k,ix in f['sub'].items():X[k]=np.column_stack([core,RS[:,np.r_[ix,np.array(ix)+len(f['keys'])]]])
 return X,D,R,Y,target
def nullscore(R):
 vals=[]
 for r in R:
  ok=np.isfinite(r);a=np.max(np.where(ok,abs(r),0),axis=1);a[np.sum(ok,axis=1)<10]=np.nan;vals.append(a)
 return np.max(np.array(vals),axis=0)
def ranks(z,null):
 null=np.sort(null);return np.where(np.isfinite(z),(1+len(null)-np.searchsorted(null,z,side='left'))/(1+len(null)),np.nan)
def kernel(t,pars,f,ph,amp):
 d,q,m=pars;e=np.exp(-d*t);u=q*t+ph
 if f=='damped':return amp*e*np.cos(u)
 if f=='stretched':return amp*np.exp(-(d*t)**.72)*np.cos(u)
 if f=='doublet':return amp*e*(.72*np.cos(u)+.28*np.cos((q+.13)*t-ph))
 if f=='chirp':return amp*e*np.cos(u+m*t*t/65000)
 if f=='twomode':return amp*(.65*e*np.cos(u)+.35*np.exp(-.45*d*t)*np.cos(q*1.72*t-ph))
 if f=='modulated':return amp*e*np.cos(u)*(1+.3*np.sin(m*t/30))
 raise ValueError(f)
def gencheck(g):
 r=np.random.default_rng(g['seed']);p=np.array([r.uniform(.006,.036),r.uniform(.07,.4),r.uniform(.4,1.5)]);dp=np.array([r.choice([-1,1])*r.uniform(.002,.014),r.choice([-1,1])*r.uniform(.012,.13),r.uniform(-.25,.25)])
 q=np.maximum(p+dp,[.002,.02,-np.inf]);ph=r.uniform(-.6,.6);amp=r.uniform(.8,1.2)
 close(p,g['params']);close(q,g['changed']);close([ph,amp],[g['phase'],g['amplitude']])
 t=np.arange(256);a=kernel(t,p,g['family'],ph,amp);b=kernel(t,q,g['family'],ph,amp)
 gain=r.uniform(.5,1.9);off=r.uniform(-.24,.24);blur=r.uniform(0,.62);delay=int(r.integers(0,3));fir=np.zeros(4);fir[delay:delay+2]=np.array([1-blur,blur])*gain
 close(fir,g['fir']);close(off,g['offset'])
 def instr(v,e):
  # explicit causal zero-padding FIR
  w=sum(h*np.pad(v,(i,0))[:len(v)] for i,h in enumerate(fir))+off
  return np.clip(w,-.45,.45)+e if g['clip'] else w+e
 x=a+r.normal(0,.025,256);noise=r.normal(0,.025,256);close(x,g['xa']);close(instr(a,noise),g['cases'][0]['xb']);close(instr(b,noise),g['cases'][1]['xb'])
 probe=r.choice([-1.,1.],64);pa=probe+r.normal(0,.025,64);pb=instr(probe,r.normal(0,.025,64));close(probe,g['probe']);close(pa,g['probe_a']);close(pb,g['probe_b'])
 ph=r.uniform(-1,1);amp=r.uniform(.85,1.3);close([ph,amp],[g['secondary_phase'],g['secondary_amplitude']]);t=np.arange(193)
 close(kernel(t,p,g['family'],ph,amp)+r.normal(0,.015,len(t)),g['future_a']);noise=r.normal(0,.015,len(t))
 close(kernel(t,p,g['family'],ph,amp)+noise,g['cases'][0]['future_b']);close(kernel(t,q,g['family'],ph,amp)+noise,g['cases'][1]['future_b'])
def run(bank):
 p=load(bank/'protocol.json');dev=load(bank/'DEV.json');cal=load(bank/'CAL.json');held=load(bank/'HELD.json');f=load(bank/'fit.json');pr=load(bank/'predictions.json');s=load(bank/'summary.json');W=p['windows'];H=p['horizons']
 assert len(f['keys'])==29 and len(set(f['keys']))==29
 count=0;mx=0.
 for split,gs in [('DEV',dev),('CAL',cal),('HELD',held)]:
  a,b=p['split'][split];fs=p['families'][split]
  assert [(g['seed'],g['family']) for g in gs]==[(k,fs[(k-a)%len(fs)]) for k in range(a,b+1)]
  for g in gs:
   gencheck(g);count+=3*256+3*64+3*193+20
   assert [c['label'] for c in g['cases']]==[0,1]
   probe=np.asarray(g['probe']);X=np.c_[np.ones(len(probe)),*[np.pad(probe,(i,0))[:len(probe)] for i in range(4)]]
   aa=np.linalg.pinv(X)@g['probe_a'];bb=np.linalg.pinv(X)@g['probe_b']
   ra=np.sqrt(np.mean((g['probe_a']-X@aa)**2));rb=np.sqrt(np.mean((g['probe_b']-X@bb)**2))
   close(np.r_[aa,bb,ra,rb],g['ctx']);assert g['c8']==bool(ra<=.06 and rb<=.06 and aa[1:].sum()>=.2 and bb[1:].sum()>=.2)
   ac=np.asarray(g['future_a']);assert len(ac)>=max(H)
   for c in g['cases']:
    bc=np.asarray(c['future_b']);truth=[np.log((.001+np.dot(bc[:h],bc[:h]))/(.001+np.dot(ac[:h],ac[:h]))) for h in H];close(truth,c['target']);count+=3
    for v in c['views']:
     assert set(v['a'])==set(v['b'])==set(f['keys']);count+=58
   count+=13
 # DEV-only check stationary actual final classifiers and Ridge fits, all windows/models.
 cal_R=[];held_R=[];held_D=[]
 for w in W:
  name=str(w);base,ctx,Y,tr,raw,ab=data(dev,w,f['keys']);m=f['meta'][name];verifies_scale(base,m['base']);verifies_scale(raw.reshape(len(raw),-1),m['raw']);a,b=ab[:,0],ab[:,1]
  for d0,ss in [(m['cond'],m['condsc']),(m['cross'],m['crosssc'])]+list(zip(m['random'],m['randomsc'])):
   check_transform(a,b,ctx,Y,d0);_,rr=residual(a,b,ctx,d0);verifies_scale(rr,ss);count+=29*7
  xd,_,_,yd,td=features(dev,w,f);xc,_,rc,yc,_=features(cal,w,f);xh,dh,rh,yh,th=features(held,w,f)
  cal_R.append(rc);held_R.append(rh);held_D.append(dh)
  assert set(xd)==set(f['models'][name])==set(pr[name]['prob'])==set(pr[name]['reg'])
  cal_scores={}
  for k,q in f['models'][name].items():
   pa=expit(lin(xh[k],q['class']));rr=lin(xh[k],q['reg']);close(pa,pr[name]['prob'][k]);close(rr,pr[name]['reg'][k])
   mx=max(mx,float(max(abs(pa-np.array(pr[name]['prob'][k])))))
   close(np.mean((pa-yh)**2),s['scores'][name][k]['brier'])
   assert int(np.count_nonzero((pa>=.5)!=yh))==s['scores'][name][k]['errors']
   if 'mse_by_horizon' not in s['scores'][name][k]:raise AssertionError(k)
   close(np.mean((rr-th)**2,axis=0),s['scores'][name][k]['mse_by_horizon'])
   # Ridge normal-equation stationarity; logistic gradient (C=.05) checked with actual fitted tolerances.
   R=lin(xd[k],q['reg'])-td;coef=np.asarray(q['reg']['coef']);assert np.max(abs(xd[k].T@R+10*coef))<1e-7+1e-8*np.max(abs(xd[k]));close(R.mean(axis=0),0,atol=1e-9)
   pdev=expit(lin(xd[k],q['class']));grad=xd[k].T@(pdev-yd)+np.asarray(q['class']['coef'])/.05
   assert np.max(abs(grad))<.015+1e-6*np.max(abs(xd[k]));assert abs(np.sum(pdev-yd))<.015
   cal_scores[k]=np.mean((expit(lin(xc[k],q['class']))-yc)**2);count+=len(yh)*4+8
  if w==p['primary_window']:
   for k,v in cal_scores.items():close(v,f['cal_scores'][k]);count+=1
   assert min([k for k in cal_scores if k in {'P'+str(i) for i in range(16)}],key=cal_scores.get)==f['selected']==s['selected_placebo']
 # C7 empirical group rank on same-mechanism calibration; C8 and supervision of CAL errors.
 Y=np.tile([0,1],len(cal));z=nullscore(cal_R);null=z[(Y==0)&np.isfinite(z)];close(null,f['null'])
 z=nullscore(held_R);v=ranks(z,null);record=np.array([np.nan if q is None else q for q in s['C7_p']]);close(v,record)
 c8=np.repeat([r['c8'] for r in held],2);close(c8,s['C8_accept']);r=held_R[1];pp=np.asarray(pr['128']['prob']['RAW'])
 q=np.isfinite(r);ef=np.column_stack([abs(pp-.5),np.max(np.where(q,abs(r),0),1),q.sum(axis=1),c8,np.where(np.isfinite(v),v,0),np.isfinite(v)])
 esc=expit(lin(standard(ef,f['errorscale']),f['errorfit']));close(esc,s['error_score']);N=len(pp);k=N//2
 sel1=np.zeros(N,bool);sel2=np.zeros(N,bool);sel1[np.argsort(-abs(pp-.5),kind='stable')[:k]]=True;sel2[np.argsort(esc,kind='stable')[:k]]=True
 assert np.array_equal(sel1,s['selection_confidence']) and np.array_equal(sel2,s['selection_diagnostics'])
 Y=np.tile([0,1],len(held));err=(pp>=.5)!=Y;close(err[sel1].mean(),s['abstention']['risk_confidence']);close(err[sel2].mean(),s['abstention']['risk_diagnostic'])
 pv=pr['128']['prob'];gm=lambda a:np.asarray(a).reshape(-1,2).mean(1);loss={m:gm((np.array(v)-Y)**2) for m,v in pv.items()};unseen=np.array([g['family'] not in p['families']['DEV'] for g in held])
 tests=[loss['RAW']-loss['COND'],loss['RAW']-loss['CROSS'],loss[f['selected']]-loss['COND'],(loss['RAW']-loss['COND'])[unseen],2*gm((sel1.astype(float)-sel2.astype(float))*err)]
 ps=[]
 for i,delta in enumerate(tests):
  rng=np.random.default_rng(80038100+i);n=len(delta);boot=delta[rng.integers(n,size=(5000,n))].mean(axis=1);pv=(1+np.count_nonzero(np.mean(rng.choice([-1,1],size=(9999,n))*delta,axis=1)>=delta.mean()))/10000
  row=s['gates'][i];close(delta.mean(),row['gain']);close(np.quantile(boot,[.025,.975]),row['ci']);close(pv,row['p']);assert n==row['n'];ps.append(pv);count+=4
 for i,ph in enumerate(holm(ps)):
  row=s['gates'][i];close(ph,row['holm']);assert bool(tests[i].mean()>=(.05 if i==4 else .01) and row['ci'][0]>0 and ph<=.05)==row['passed'];count+=2
 elig=np.isfinite(v);rej=elig&(v<=.05);nullmask=Y==0;n=int(nullmask.sum());fp=int(np.sum(rej&nullmask));cov=elig[nullmask].mean()
 close(rej,s['C7_reject']);close(elig,s['C7_eligible']);row=s['gates'][5];assert fp==row['false_reject'] and n==row['null_n'];close(cov,row['coverage']);close(wilson_upper(fp,n),row['wilson_upper']);assert row['passed']==bool(fp/n<=.05 and wilson_upper(fp,n)<=.12 and cov>=.9)
 clip=np.repeat([g['clip'] for g in held],2);row=s['gates'][6];sens=(~c8[clip]).mean();spec=c8[~clip].mean();close(sens,row['sensitivity']);close(spec,row['specificity']);assert row['passed']==bool(sens>=.9 and spec>=.9)
 return dict(checks=count+N*8,DEV=len(dev),CAL=len(cal),HELD=len(held),held_class_and_reg_predictions=sum(len(v['prob'])*N*4 for v in pr.values()),max_prediction_delta=mx,primary_gates={x['gate']:x['passed'] for x in s['gates']},qualification='Paired same-generator parameter-change labels and separate synthetic secondary pulse; residuals deterministic from acquired fields and context, not new information; marginal C7 and specific C8 calibration.')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--bank',type=Path,required=True);print(json.dumps(run(p.parse_args().bank),indent=2))
