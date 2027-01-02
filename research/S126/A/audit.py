"""Independent audit of all slots, matched intervention/nulls, and predictive/catalogue scores."""
import argparse,collections,json
from pathlib import Path
import numpy as np, measure
def main():
 p=argparse.ArgumentParser()
 for k in ('core','raw','measures','results','diagnostic','catalogue','prototype','out'):p.add_argument(k,type=Path)
 a=p.parse_args();z=np.load(a.raw,allow_pickle=False);rows=json.loads(a.measures.read_text());res=json.loads(a.results.read_text());di=json.loads(a.diagnostic.read_text());cat=json.loads(a.catalogue.read_text());proto=json.loads(a.prototype.read_text());cnt=collections.Counter()
 def ck(k,ok):assert bool(ok),k;cnt[k]+=1
 ck('core_sha',measure.sha(a.core)==measure.CORE_SHA);ck('shape',len(rows)==216 and len(set(z['group']))==112)
 measure.init(str(a.core),str(a.raw))
 for i,r in enumerate(rows):
  ck('alignment',r['record']==i and all(r[k]==z[k][i] for k in ('group','split','label','family','level','rep','context','kind','resolution')))
  x=z['observed'][i];true=z['true_signal'][i]
  if r['context']=='orientation_declared':ck('orientation',np.array_equal(-z['raw_reading'][i],true) and np.array_equal(x,true))
  elif r['context']=='quantized':ck('quantization',np.array_equal(x,np.round(true/.25)*.25) and r['resolution']==.25)
  elif r['context']=='hidden_gain_drift':ck('hidden_drift',np.array_equal(x[0],true[0]) and np.array_equal(x[1],1.7*true[1]+np.linspace(0,.9,128)))
  elif r['context']=='missing':ck('missing_sample',np.array_equal(x[0],true[0]) and np.isnan(x[1,54]) and np.array_equal(np.delete(x[1],54),np.delete(true[1],54)))
  else:ck('nominal',np.array_equal(x,true))
  for j,v in enumerate(('PRE','POST')):
   for n in (48,80,128):
    b=r['views'][v][str(n)];ck('field_count',len(b['fields'])==29)
    for f,t in b['fields'].items():
     ck('typed_slot',set(t)=={'value','status','unit','class'} and isinstance(t['status'],str))
     if r['context']=='missing' and j==1 and n>54:ck('no_compaction',t['status']=='REFUSED_PREFLIGHT' and t['value'] is None)
    if np.isfinite(x[j,:n]).all():ck('variance',np.isclose(b['direct']['sd']**2,np.var(x[j,:n])))
    else:ck('direct_refused',all(v0 is None for v0 in b['direct'].values()))
    if i%12==0:
     q=measure.CORE.s57_qualified_battery(x[j,:n],backend='f3',order='ordered_time',dt=1.,resolution=r['resolution'] or None,clock_provenance='synthetic declared dt=1; not physical sensor clock')
     for f,t in q['fields'].items():ck('actual_F3_recheck',measure.clean(t['value'])==b['fields'][f]['value'] and t['status']==b['fields'][f]['status'])
 for g in range(96):
  ix=np.where(z['group']==g)[0];ck('paired_group',len(ix)==2 and z['label'][ix[0]]==z['family'][ix[0]] and z['label'][ix[1]]==6 and np.array_equal(z['observed'][ix[0],0],z['observed'][ix[1],0]) and rows[ix[0]]['views']['PRE']==rows[ix[1]]['views']['PRE'])
 for g in range(104,112):
  ix=np.where(z['group']==g)[0];ck('raw_alias',len(ix)==2 and np.array_equal(z['observed'][ix[0]],z['observed'][ix[1]]) and rows[ix[0]]['views']==rows[ix[1]]['views'])
 for mode,o in res['results'].items():
  for typ,t in o['models'].items():
   for sp in ('CAL','HELD','TRANSFER'):
    rr=[r for r in rows if r['split']==sp and r['kind']=='principal'];y=np.array([r['label'] for r in rr]);pr=np.array(t[sp.lower()+'_probabilities']);ck('simplex',np.allclose(pr.sum(axis=1),1))
    ck('brier',np.isclose(np.sum((np.eye(7)[y]-pr)**2,axis=1).mean(),t[sp]['brier']));ck('accuracy',np.isclose(np.mean(pr.argmax(axis=1)==y),t[sp]['accuracy']))
    th=t['threshold_CAL'];ac=np.max(pr,axis=1)>=th if th is not None else np.zeros(len(y),bool)
    ck('selective_counts',ac.sum()==t['selective_'+sp]['accepted'] and np.sum(ac&(pr.argmax(axis=1)!=y))==t['selective_'+sp]['errors_accepted'])
   pa=np.array(t['alias_probabilities']);ck('probability_alias',np.array_equal(pa[::2],pa[1::2]))
 ck('prototype_count',len(proto['profiles'])==72 and len(proto['calibration_DEV'])==cat['n_coordinates'])
 for r in proto['profiles']:
  ck('DEV_only',r['split']=='DEV' and len(r['fields'])==87)
  for k,q in r['fields'].items():
   n,f=k.split('|');p0=rows[r['record']]['views']['PRE'][n]['fields'][f];p1=rows[r['record']]['views']['POST'][n]['fields'][f]
   ck('prototype_value',p0['value']==q['pre'] and p1['value']==q['post'] and p0['status']==q['pre_status'] and p1['status']==q['post_status'])
 for c in proto['calibration_DEV']:
  v=[r['fields'][f"{c['scale']}|{c['field']}"]['delta'] for r in proto['profiles']]
  ck('DEV_scale',np.median(v)==c['center'] and np.ptp(v)==c['range'])
 for g in range(104,112):
  r,t=[r for r in cat['records'] if r['group']==g];ck('catalogue_alias',r['status']==t['status'] and r.get('exact')==t.get('exact') and r.get('distance')==t.get('distance') and r['accepted']==t['accepted'])
 for r in cat['records']:
  if r['status']=='AVAILABLE':
   ck('catalogue_threshold',r['accepted']==(len(r['exact'])==1 and cat['threshold_CAL_distance'] is not None and r['distance']<=cat['threshold_CAL_distance']))
   for k,v in r['sample'].items():ck('sample_agreement_bounds',0<=v['exact_distance_agreement']<=v['exact_set_agreement']<=v['trials']==128)
 for k,s in di['summary'].items():
  sp,fa,la=k.split('|');r=[r for r in di['records'] if r['split']==sp and r['family']==int(fa) and r['label']==int(la)]
  ck('cascade_counts',len(r)==s['groups'] and sum(bool(x['motifs']) for x in r)==s['motif_groups'] and sum(len(x['motifs']) for x in r)==s['motifs'])
 measure.dump(a.out,{'all_passed':True,'total':sum(cnt.values()),'checks':dict(cnt),'scope':'synthetic pairing, typed slots, actual F3 recheck, predictive probabilities/coverage, prototype integrity and catalogue exact alias'})
if __name__=='__main__':main()
