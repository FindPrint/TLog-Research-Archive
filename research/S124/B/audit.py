"""Independent consistency checks over labels, synthetic allocation, scores, and representative F3 batteries."""
import argparse,json,hashlib,collections,math,sys
from pathlib import Path
import numpy as np
import measure
def main():
 p=argparse.ArgumentParser();p.add_argument('core',type=Path);p.add_argument('raw',type=Path);p.add_argument('measures',type=Path);p.add_argument('results',type=Path);p.add_argument('intervention',type=Path);p.add_argument('cascades',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 z=np.load(a.raw,allow_pickle=False);rows=json.loads(a.measures.read_text());res=json.loads(a.results.read_text());inter=json.loads(a.intervention.read_text());cas=json.loads(a.cascades.read_text())
 counts=collections.Counter()
 def check(k,x):
  assert bool(x),k
  counts[k]+=1
 check('core_hash',measure.sha(a.core)==measure.CORE_SHA)
 check('shape',len(rows)==192 and len(inter['rows'])==576 and len(cas['rows'])==192)
 for g in range(64):
  q=z['Q'][g];r=z['ratio'][g];s,c,i=[z[k][g] for k in ('S0','C0','I0')]
  check('relative_rms',np.isclose(np.linalg.norm(q),float(r)*max(np.linalg.norm(s),np.linalg.norm(c),np.linalg.norm(i)),rtol=1e-14,atol=1e-14))
  check('direction_norm',np.isclose(np.linalg.norm(z['direction'][g]),1))
  check('raw_alias',np.array_equal(z['raw'][g,0],z['raw'][g,1]) and np.array_equal(z['raw'][g,1],z['raw'][g,2]))
  check('raw_decomposition',np.array_equal(z['raw'][g,0],s+c+i+q))
  for lab in range(3):
   rr=rows[g*3+lab];check('label_alignment',(rr['group'],rr['label'],rr['ratio'],rr['background'],rr['context'])==(g,lab,r,int(z['background'][g]),str(z['context'][g])))
   allocation=(lab+1)%3 if z['context'][g]=='hidden_bias' else lab
   check('fixed',np.array_equal(z['fixed'][g,lab],i+z['noise_f'][g]+(q if allocation==2 else 0)))
   if z['valid'][g,lab,1]:
    check('mobile',np.array_equal(z['mobile'][g,lab],c+i+z['noise_m'][g]+(q if allocation!=0 else 0)))
   for view,v in rr['views'].items():
    for n,t in v.items():
     for axis,b in t.items():
      check('battery_fields',len(b['fields'])==29)
      for field,k in b['fields'].items():
       check('typed_slot',isinstance(k['status'],str) and isinstance(k['class'],str) and ('value' in k))
       if view=='RES' and not z['valid'][g,lab,1]:check('missing_refusal',k['status']=='REFUSED_MISSING_REFERENCE' and k['value'] is None)
   if g%8==0:
    for vv,n,axis in (('RAW',48,0),('REL',80,1),('RES',128,0)):
     if vv=='RES' and not z['valid'][g,lab,1]:continue
     measure.init(str(a.core),str(a.raw)) if counts['actual_f3_fields']==0 else None
     xx=z['raw'][g,lab] if vv=='RAW' else z['raw'][g,lab]-z['fixed' if vv=='REL' else 'mobile'][g,lab]
     bb=measure.CORE.s57_qualified_battery(xx[:n,axis],backend='f3',order='ordered_time',dt=1.,clock_provenance='synthetic declared dt=1; not physical sensor clock')
     for f,k in bb['fields'].items():
      ex=rr['views'][vv][str(n)][str(axis)]['fields'][f]
      check('actual_f3_fields',measure.clean(k['value'])==ex['value'] and k['status']==ex['status'])
  if r==0:
   check('null_marker_alias',np.array_equal(z['fixed'][g,0],z['fixed'][g,1]) and np.array_equal(z['mobile'][g,1],z['mobile'][g,2]))
 for x in inter['rows']:
  g,l,n=x['group'],x['label'],x['n']
  if x['status']!='AVAILABLE':
   check('refused_intervention',not z['valid'][g,l,1]);continue
  def lay(pref):
   raw=z[pref+'raw'][g,l,:n];f=z[pref+'fixed'][g,l,:n];m=z[pref+'mobile'][g,l,:n]
   return np.array([raw-m,m-f,f])
  obs=lay('');ctrl=obs-lay('control_')
  for mode,v in [('OBS',obs),('CTRL',ctrl)]:
   d=z['direction'][g];tt=np.arange(n)
   sc=[]
   for layer in v:
    vals=[]
    for tau in (12,32):
     h=np.where(tt>=12,np.exp(-np.maximum(tt-12,0)/tau),0.)
     vals.append(sum((layer@d)*h)/np.linalg.norm(h))
    sc.append(max(vals))
   check('matched_filter',np.allclose(sc,x[mode]['score'],rtol=1e-11,atol=1e-12))
   check('argmax',np.argmax(sc)==x[mode]['prediction'])
   check('detection_threshold',x[mode]['detected']==(max(x[mode]['score'])>inter['thresholds_DEV_null'][mode][str(n)]))
 ys=np.array([r['label'] for r in rows if r['group']>=32])
 for name,o in res['results'].items():
  for typ,t in o['models'].items():
   probs=np.array(t['held_probabilities']);check('probability_simplex',np.allclose(probs.sum(axis=1),1.0))
   check('held_brier',np.isclose(np.square(np.eye(3)[ys]-probs).sum(axis=1).mean(),t['HELD']['brier']))
   check('held_accuracy',np.isclose(np.mean(probs.argmax(axis=1)==ys),t['HELD']['accuracy']))
   if name.startswith('RAW'):
    check('probability_raw_alias',np.array_equal(probs[0::3],probs[1::3]) and np.array_equal(probs[1::3],probs[2::3]))
 for k,v in cas['summary'].items():
  ratio,cx=k.split('|');rs=[r for r in cas['rows'] if r['group']>=32 and r['ratio']==float(ratio) and r['context']==cx]
  check('cascade_count',sum(len(r['cascades']) for r in rs)==v['cascade_count'])
  check('cascade_worlds',sum(bool(r['cascades']) for r in rs)==v['any_cascade'])
 measure.dump(a.out,{'checks':dict(counts),'total':sum(counts.values()),'all_passed':True,'scope':'representative F3 re-computation; all slots, groups, scores, independent matched-filter implementation; no causal/physical qualification'})
if __name__=='__main__':main()
