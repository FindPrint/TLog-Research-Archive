"""Independent derived + synthetic pairing audit. No imports from B."""
from pathlib import Path
import math,json,hashlib
from collections import defaultdict,Counter
from fractions import Fraction
from itertools import product
import numpy as np
B=Path(__file__).resolve().parents[3]/'s127/B'
def main():
 checks=0
 def ck(x):
    nonlocal checks
    assert bool(x);checks+=1
 def near(a,b):return math.isclose(a,b,abs_tol=1e-13,rel_tol=1e-13)
 data=json.loads((B/'private/measurements.json').read_text());r=json.loads((B/'public/results.json').read_text());dg=json.loads((B/'public/diagnostic.json').read_text());n=json.loads((B/'public/numeric_diagnostic.json').read_text());scale=json.loads((B/'public/scaling_sensitivity.json').read_text())
 raw=np.load(B/'private/raw.npz',allow_pickle=False)
 ck(len(data)==180);ck(raw['passive'].shape==(180,128));ck(raw['true'].shape==(180,160))
 groups=defaultdict(list);splits=defaultdict(set)
 for row in data:
    g=row['group'];groups[g].append(row);splits[row['split']].add(g);i=row['record']
    for k in ('group','split','label','family','context','kind'):ck(row[k]==raw[k][i])
    ck(np.array_equal(raw['response'][i],raw['treated'][i]-raw['passive'][i],equal_nan=True))
    ck(np.all(raw['response'][i,:32]==0))
    for view in ('PASSIVE','RESPONSE'):
      for h in (48,80,128):
       o=row['views'][view][str(h)];ck(len(o['fields'])==29)
       x=raw['passive' if view=='PASSIVE' else 'response'][i,:h]
       if np.isfinite(x).all():
        ck(near(float(np.std(x)),o['direct']['sd']));ck(near(float(x[-1]-x[0]),o['direct']['signed_disp']))
        ck(near(float(np.mean(np.diff(x))),o['direct']['increment_mean']))
       else:ck(all(v is None for v in o['direct'].values()))
    for h in (48,80,128):
      v=row['recovery'][str(h)];x=raw['response'][i,:h]
      if not np.isfinite(x).all():ck(v['recovery_ticks'] is None);continue
      # Threshold from declared pulse instant, no future maximum.
      a=abs(x[32]);ck(near(a,v['initial_abs']))
      if a<=float(raw['resolution'][i]) or a<=32*np.spacing(max(abs(x))):ck(v['recovery_ticks'] is None);continue
      rec=next((k for k,xx in enumerate(x[33:],1) if abs(xx)<=a/math.e),None)
      ck(v['recovery_ticks']==rec);ck(v['censored']==(rec is None))
 for a,b in product(splits,repeat=2):
    if a!=b:ck(not splits[a]&splits[b])
 for g,rs in groups.items():
    ck(len(rs)==2);ck({x['label'] for x in rs}=={0,1});ck(len({x['split'] for x in rs})==1)
    i,j=[x['record'] for x in rs]
    for k in ['innovation','driver','measurement_noise','pulse_sign','pulse_amplitude']:ck(np.array_equal(raw[k][i],raw[k][j]))
    if rs[0]['kind']=='alias' or rs[0]['context']=='hidden_frame':
      ck(np.array_equal(raw['passive'][i],raw['passive'][j],equal_nan=True));ck(np.array_equal(raw['response'][i],raw['response'][j],equal_nan=True))
 ck(len(groups)==90)
 principals={s:[q for q in data if q['kind']=='principal' and q['split']==s] for s in ['DEV','CAL','HELD','TRANSFER']}
 ck([len(v)//2 for v in principals.values()]==[24,12,24,24])
 alias=[x for x in data if x['kind']=='alias'];ck(len(alias)==12)
 def score(y,p):return math.fsum((float(z)-(i==y))**2 for i,z in enumerate(p))
 for mode,res in r['results'].items():
  for model,x in res['models'].items():
    pp=x['cal_probabilities'];yy=[v['label'] for v in principals['CAL']];c=[]
    for t in [0,.5,.6,.7,.8,.9]:
      acc=[a==max(range(2),key=z.__getitem__) for a,z in zip(yy,pp) if max(z)>=t]
      if acc and Fraction(sum(not v for v in acc),len(acc))<=Fraction(1,5):c.append((-len(acc),t))
    th=min(c)[1] if c else None;ck(th==x['threshold_CAL'])
    for sp,slot in [('CAL','cal_probabilities'),('HELD','held_probabilities'),('TRANSFER','transfer_probabilities')]:
      v=principals[sp];p=x[slot];y=[z['label'] for z in v];ck(len(p)==len(v))
      ck(near(math.fsum(score(a,b) for a,b in zip(y,p))/len(y),x[sp]['brier']))
      pred=[max(range(2),key=q.__getitem__) for q in p];ck(near(sum(a==b for a,b in zip(y,pred))/len(y),x[sp]['accuracy']))
      ac=[(a,b) for a,b,q in zip(y,pred,p) if th is not None and max(q)>=th];s=x['selective_'+sp]
      ck(s['accepted']==len(ac));ck(s['errors_accepted']==sum(a!=b for a,b in ac));ck(s['accepted_null_false_positive']==sum(a==0 and b!=0 for a,b in ac))
      if sp=='TRANSFER':
        g=defaultdict(list)
        for z,q in zip(v,p):g[z['group']].append((z,q))
        for rr in g.values():
          if rr[0][0]['context']=='hidden_frame':ck(rr[0][1]==rr[1][1])
    ap=x['alias_probabilities'];ck(len(ap)==12)
    for j in range(0,12,2):ck(ap[j]==ap[j+1])
 for model in ['LR','ET']:
   expected=min((m for m in r['results'] if m.startswith(('IND_','FAM_'))),key=lambda m:(r['results'][m]['models'][model]['CAL']['brier'],m))
   ck(expected==r['selected_only_CAL'][model])
 # Independent exact group bootstrap using paired scores and same documented seed.
 hh=principals['HELD']
 for k,v in r['gates_HELD'].items():
  a,b=k.split('->')
  for model in ['LR','ET']:
    p=r['results'][a]['models'][model]['held_probabilities'];q=r['results'][b]['models'][model]['held_probabilities']
    d=[score(row['label'],p0)-score(row['label'],q0) for row,p0,q0 in zip(hh,p,q)]
    gp=defaultdict(list)
    for row,e in zip(hh,d):gp[(row['family'],row['group'])].append(e)
    rng=np.random.default_rng(1270218);draw=[]
    for f in range(6):
      vals=np.array([sum(gp[k])/len(gp[k]) for k in sorted(gp) if k[0]==f])
      draw.append(vals[rng.integers(0,len(vals),(2000,len(vals)))].mean(1))
    ci=np.quantile(np.mean(draw,axis=0),[.0025,.9975]);st=v[model]
    ck(near(sum(d)/len(d),st['gain']));ck(all(near(a,b) for a,b in zip(ci,st['ci_simultaneous_per_contrast'])));ck(st['passes']==(ci[0]>0))
  ck(v['joint']==all(v[m]['passes'] for m in ['LR','ET']))
 # Top numerical feature statistics directly from train measurements, no model refit.
 vals=np.asarray([row['views']['RESPONSE']['128']['direct']['signed_disp'] for row in principals['DEV']])
 iq=np.quantile(vals,.75)-np.quantile(vals,.25);span=np.ptp(vals);mx=max(abs((vals-np.median(vals))/iq))
 a=n['modes']['BASE_PROBE']['largest_numeric_features'][0]
 ck(a[1]==['direct','RESPONSE','128','signed_disp']);ck(near(a[2],iq));ck(near(a[3],span));ck(near(a[0],mx))
 ck(n['modes']['BASE_PROBE@80']['n_iter']==2000 and n['modes']['BASE_PROBE@80']['convergence_warning'])
 ck(scale['scope'].startswith('POST HOC'));ck(scale['results']['BASE_PROBE29']['HELD']['brier']<r['results']['BASE_PROBE29']['models']['LR']['HELD']['brier'])
 # Null-cascade threshold recomputation and counts (same field across prefix).
 available={'AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY'}
 names=[v for f in r['families'].values() for v in f]
 def vals(row):
    out={}
    for role in ('PASSIVE','RESPONSE'):
      for a,b in [(48,80),(80,128)]:
        for f in names:
          x,y=[row['views'][role][str(h)]['fields'][f] for h in (a,b)]
          if all(z['status'] in available and type(z['value']) in (int,float) for z in (x,y)):out[(role,a,b,f)]=y['value']-x['value']
    return out
 th=defaultdict(list)
 for row in principals['DEV']:
    if row['label']==0:
      for k,v in vals(row).items():th[(row['family'],*k)].append(abs(v))
 for k,v in th.items():
    z=dg['thresholds']['|'.join(map(str,k))];ck(z['max_abs']==max(v));ck(z['count']==len(v))
 rs={r['record']:r for r in dg['records']}
 for s,rr in principals.items():
    for row in rr:
      z=vals(row);motifs=[]
      for role in ['PASSIVE','RESPONSE']:
        for f in names:
          ks=[(role,48,80,f),(role,80,128,f)]
          if all(k in z and (row['family'],*k) in th and abs(z[k])>max(th[(row['family'],*k)]) for k in ks):motifs.append((role,f,tuple((1 if z[k]>0 else -1) for k in ks)))
      ck(set(motifs)=={(v['role'],v['field'],tuple(v['signs'])) for v in rs[row['record']]['motifs']})
 # Existing full reproducibility receipts / exact byte pairs, no independent refit claimed.
 files={'private/raw.npz':'private/raw_replay.npz','private/measurements.json':'private/meas_replay.json','public/results.json':'private/results_replay.json','public/diagnostic.json':'private/diagnostic_replay.json','public/numeric_diagnostic.json':'private/numeric_replay.json','public/scaling_sensitivity.json':'private/scaling_replay.json','public/audit.json':'private/audit_replay.json','public/measurement_summary.json':'private/summary_replay.json'}
 for a,b in files.items():ck((B/a).read_bytes()==(B/b).read_bytes())
 return {'assertions':checks,'worlds':180,'principal_groups':84,'alias_groups':6,'model_fits':118,'replay_pairs':len(files),'numeric_IQR':float(iq),'numeric_span':float(span),'numeric_max_scaled':float(mx),'scope':'independent synthetic pair, aggregate scores, thresholds/bootstraps, motif diagnostics and archived replays; no F3/model refit'}
if __name__=='__main__':print(json.dumps(main(),sort_keys=True,indent=2))
