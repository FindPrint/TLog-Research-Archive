import hashlib,json,sys
from pathlib import Path
import numpy as np
from scipy.special import expit
P=Path(__file__).resolve().parent
def load(n):return json.loads((P/n).read_text())
def sha(n):return hashlib.sha256((P/n).read_bytes()).hexdigest()
p=load('PROTOCOL_D.json'); f=load('FIT.json'); d=load('DEV.json'); h=load('HELD.json'); q=load('predictions.json'); z=load('summary.json')
assert f['protocol_sha']==sha('PROTOCOL_D.json') and f['code_sha']==sha('s79d.py') and f['dev_sha']==sha('DEV.json')
assert z['fit_sha']==sha('FIT.json') and z['predictions_sha']==sha('predictions.json') and z['held_sha']==sha('HELD.json')
assert set(r['state'] for r in d)==set(p['dev_states']) and set(r['state'] for r in h)==set(p['held_states'])
assert len(h)==70 and len(d)==100
count=0
def check(a,b,atol=1e-11):
 global count
 a=np.asarray(a);b=np.asarray(b);assert a.shape==b.shape;np.testing.assert_allclose(a,b,rtol=1e-11,atol=atol);count+=a.size
def rowvec(r,w,c,e):
 s=r['windows'][w]['sensors'][str(c)]
 out=list(s['rich'])
 if e:
  for name,rec in sorted(s['f3']['fields'].items()):
   v=rec['value']
   if name=='SpectralRegime':
    out.extend([v=='powerlaw_fbm',v=='nonqualified_spectrum',v is None])
   else:
    valid=isinstance(v,(int,float)) and np.isfinite(v)
    if name=='LevinaBickel':valid &= rec.get('qualification')=='AVAILABLE_DESCRIPTIVE'
    out.extend([v if valid else np.nan,not valid])
 return out
def prob(x,fit):
 x=np.asarray(x,float)
 x[~np.isfinite(x)]=np.broadcast_to(fit['med'],x.shape)[~np.isfinite(x)]
 # Explicit sum; same formula but not import campaign.
 a=np.sum((x-fit['mu'])/fit['sd']*fit['active']*fit['coef'],axis=-1)+fit['bias']
 return expit(a) if fit['kind']=='logit' else a
yy=np.array([r['target'] for r in h]); gg=np.array([r['state'] for r in h]);dy=np.array([r['target'] for r in d])
for r in d+h:
 assert r['target']==int(r['state']>=10);assert r['state']==r['index']//10+1;count+=2
 for ns,win in r['windows'].items():
  assert int(ns) in p['windows'] and len(win['sensors'])==4
  for s in win['sensors'].values():
   assert len(s['f3']['fields'])==29 and s['f3']['status']=='OK';count+=30
for n,m in f['models'].items():
 w,e=n.split('_');r=q[n];s=z['scores'][n]
 first=[rowvec(a,w,1,int(e)) for a in h]
 pp={};aa={};u=[]
 for ch in [2,3,4]:
  k=str(ch)
  second=[rowvec(a,w,ch,int(e)) for a in h]
  f_rich=[rowvec(a,w,1,0) for a in h]
  s_rich=[rowvec(a,w,ch,0) for a in h]
  X=[ar+br+a[len(ar):]+b[len(br):] for a,b,ar,br in zip(first,second,f_rich,s_rich)]
  Xalias=[ar+ar+a[len(ar):]+a[len(ar):] for a,ar in zip(first,f_rich)]
  pp[ch]=prob(X,m['pairs'][k]);aa[ch]=prob(Xalias,m['pairs'][k])
  check(pp[ch],r['each_pair_predictions'][k]);check(aa[ch],r['alias_each_pair_predictions'][k])
  u.append(prob(first,m['policy'][k]))
 u=np.stack(u,axis=1);check(u,r['policy_expected_loss'])
 act=np.argmin(u,axis=1)+2;check(act,r['adaptive_choice'])
 a=np.array([pp[int(k)][i] for i,k in enumerate(act)])
 b=np.array([aa[int(k)][i] for i,k in enumerate(act)])
 check(a,r['adaptive_probability']);check(b,r['adaptive_alias_probability'])
 cv=[np.asarray(m['cv'][k]['probabilities']) for k in ('2','3','4')]
 check(m['best_fixed'],np.argmin([((dy-x)**2).mean() for x in cv])+2)
 c7=np.sort(cv[2][dy==0])[int(np.ceil(.95*(len(cv[2][dy==0])-1)))]
 check(c7,r['C7_threshold'])
 check(((yy==0)&(pp[4]>c7)).sum(),r['C7_false_reject'])
 plans={'fixed':pp[4],'best_fixed':pp[m['best_fixed']],'adaptive':a,'alias_fixed':aa[4],'alias_best_fixed':aa[m['best_fixed']],'alias_adaptive':b}
 for k,v in plans.items():
  l=(yy-v)**2;e=(v>=.5)!=yy
  check(l.mean(),s[k]['brier']);check(e.sum(),s[k]['errors'])
  for g in p['held_states']:
   check(l[gg==g].mean(),s[k]['groups'][str(g)]['brier']);check(e[gg==g].sum(),s[k]['groups'][str(g)]['errors'])
 l=np.stack([(yy-x)**2 for x in pp.values()],0).mean(0)
 e=np.stack([(x>=.5)!=yy for x in pp.values()],0).mean(0)
 check(l.mean(),s['balanced_expected']['brier']);check(e.sum(),s['balanced_expected']['expected_errors'])
 for g in p['held_states']:
  check(l[gg==g].mean(),s['balanced_expected']['groups'][str(g)]['brier']);check(e[gg==g].sum(),s['balanced_expected']['groups'][str(g)]['expected_errors'])
for w in p['windows']:
 x=z['scores'][f'{w}_0'];y=z['scores'][f'{w}_1']
 for k in ['fixed','best_fixed','adaptive','balanced_expected']:
  dg=[x[k]['groups'][str(g)]['brier']-y[k]['groups'][str(g)]['brier'] for g in p['held_states']]
  check(dg,z['comparisons'][f'{w}_plus29_{k}']['state_gains']);check(np.mean(dg),z['comparisons'][f'{w}_plus29_{k}']['mean_gain'])
 for e,m in [(0,x),(1,y)]:
  dg=[m['best_fixed']['groups'][str(g)]['brier']-m['adaptive']['groups'][str(g)]['brier'] for g in p['held_states']]
  check(dg,z['comparisons'][f'{w}_adaptive_{e}']['state_gains']);check(np.mean(dg),z['comparisons'][f'{w}_adaptive_{e}']['mean_gain'])
# Distinct original/copy support: exact record hashes checked, not physical calibration.
dup=sum(r['windows'][str(w)]['sensors']['1']['sha256']==r['windows'][str(w)]['sensors'][str(ch)]['sha256'] for r in h for w in p['windows'] for ch in [2,3,4])
check(dup,z['C8']['clean_exact_duplicate_first_second_across_all_pairs_windows'])
check(len(h)*3*3,z['C8']['alias_constructed_duplicate'])
out={'passed':True,'checks':count,'scope':'independent reconstruction of frozen linear probability/utility calculations, target metadata and group losses, no rerun TLog or scientific confirmation','held_records':70,'held_configurations':7,'physical_rigs':1}
print(json.dumps(out,sort_keys=True))
