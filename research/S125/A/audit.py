"""Independent checks of generator contracts, exact aliases, F3 sample and scores."""
import argparse,collections,json
from pathlib import Path
import numpy as np
import measure
def main():
 p=argparse.ArgumentParser();p.add_argument('core',type=Path);p.add_argument('raw',type=Path);p.add_argument('measures',type=Path);p.add_argument('results',type=Path);p.add_argument('diagnostic',type=Path);p.add_argument('catalogue',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 z=np.load(a.raw,allow_pickle=False);rows=json.loads(a.measures.read_text());res=json.loads(a.results.read_text());diag=json.loads(a.diagnostic.read_text());cat=json.loads(a.catalogue.read_text());cnt=collections.Counter()
 def check(k,ok):
  assert bool(ok),k;cnt[k]+=1
 check('core_sha',measure.sha(a.core)==measure.CORE_SHA)
 check('shape',len(rows)==136 and len(set(z['group']))==128)
 measure.init(str(a.core),str(a.raw))
 for i,r in enumerate(rows):
  check('alignment',r['record']==i and all(r[k]==z[k][i] for k in ('group','split','label','level','rep','context','kind','resolution')))
  xx=z['observed'][i];true=z['true_signal'][i]
  if r['context']=='orientation_declared':check('known_orientation',np.array_equal(-z['raw_reading'][i],true) and np.array_equal(xx,true))
  elif r['context']=='quantized':check('quantized',np.array_equal(xx,np.round(true/.5)*.5) and r['resolution']==.5)
  elif r['context']=='hidden_gain_drift':check('hidden_drift',np.array_equal(xx[0],true[0]) and np.array_equal(xx[1],1.8*true[1]+np.linspace(0,1.5,128)))
  else:check('nominal',np.array_equal(xx,true))
  if r['label']==0 and r['kind']=='principal':
   check('reflecting_bound',np.max(abs(true[0]))<=2 and np.max(abs(true[1]))<=(4,12)[r['level']])
  if r['kind']=='principal' and r['label']==3:
   check('return_parameter',np.array_equal(z['oracle'][i],[.45,(.75,.96)[r['level']]]))
  for j,v in enumerate(('PRE','POST')):
   for n in (48,80,128):
    rec=r['views'][v][str(n)]
    check('battery_29',len(rec['fields'])==29)
    for f,t in rec['fields'].items():check('typed_field',set(t)=={'value','status','unit','class'} and isinstance(t['status'],str))
    check('variance',np.isclose(rec['direct']['sd']**2,np.var(xx[j,:n])))
    if i%8==0:
     bb=measure.CORE.s57_qualified_battery(xx[j,:n],backend='f3',order='ordered_time',dt=1.,resolution=r['resolution'] or None,clock_provenance='synthetic declared dt=1; not physical sensor clock')
     for f,t in bb['fields'].items():
      old=rec['fields'][f];check('recalculated_f3_fields',measure.clean(t['value'])==old['value'] and t['status']==old['status'])
 for j in range(120,128):
  ix=np.where(z['group']==j)[0];check('exact_raw_alias',len(ix)==2 and np.array_equal(z['observed'][ix[0]],z['observed'][ix[1]]) and rows[ix[0]]['views']==rows[ix[1]]['views'] and set(z['label'][ix])=={3,6})
 he=[r for r in rows if r['split']=='HELD' and r['kind']=='principal'];y=np.array([r['label'] for r in he])
 for mode,r in res['results'].items():
  for typ,v in r['models'].items():
   pr=np.asarray(v['held_probabilities']);check('simplex',np.allclose(pr.sum(axis=1),1))
   check('brier',np.isclose(np.sum(np.square(np.eye(7)[y]-pr),axis=1).mean(),v['HELD']['brier']))
   check('accuracy',np.isclose(np.mean(pr.argmax(axis=1)==y),v['HELD']['accuracy']))
   pa=np.asarray(v['alias_probabilities']);check('prediction_alias',np.array_equal(pa[::2],pa[1::2]))
 for k,v in diag['cascade_summary'].items():
  lab,cx=k.split('|');r=[r for r in diag['cascades'] if r['label']==int(lab) and r['context']==cx]
  check('cascade_count',len(r)==v['groups'] and sum(bool(x['motifs']) for x in r)==v['any_cascade'] and sum(len(x['motifs']) for x in r)==v['n_cascades'])
 for j in range(120,128):
  a0,b0=[r for r in cat['rows'] if r['group']==j]
  check('catalogue_alias',a0['status']==b0['status'] and a0.get('exact')==b0.get('exact') and a0.get('distance')==b0.get('distance'))
 for r in cat['rows']:
  if r['status']=='AVAILABLE':
   for k,v in r['sample'].items():
    check('catalogue_exact_agreement_bounds',0<=v['exact_distance_agreement']<=v['exact_label_set_agreement']<=v['replicates']==256)
 measure.dump(a.out,{'all_passed':True,'total':sum(cnt.values()),'checks':dict(cnt),'scope':'synthetic input contracts, selected actual F3 re-evaluations, all field slots, Brier and aliases, exploratory catalog checks'})
if __name__=='__main__':main()
