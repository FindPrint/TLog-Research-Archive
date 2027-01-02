"""Actual V3.6.3 inverse catalogue CLI: exact support, duplicate frequencies and refusal."""
import argparse,hashlib,json,copy,subprocess,sys,os,tempfile
from pathlib import Path
from collections import Counter
from fractions import Fraction
SHA='cdad29e3536431c08cfa080cf4b96793baf575ba41c575f4fe096720e7acc5d4'
def main(core,results,out):
 assert hashlib.sha256(core.read_bytes()).hexdigest()==SHA
 d=json.loads(results.read_text());cs=d['center'];r=d['radius']
 def packet(lo,hi,obs=False):
    p={'status':'declared_bound','provenance':'synthetic measurement','bounds':[lo,hi]}
    if obs:p.update(available_at_exclusive=128,resolution_declared=True,independence_declared=False)
    return p
 names=['micro','meso','macro']
 req={'schema':'tlog-finite-inverse-v1','cutoff_exclusive':128,'questions':['mechanism'],'coordinates':[dict(id=k,level=k,scale=k,role='target',field=None,backend='external',kind='numeric',quantity_type='signed_signature',unit='synthetic',support='declared') for k in names],'observations':{},'views':[dict(id='joint',coordinates=names,extends=[])],'catalog':dict(id='s126',provenance='development calibrated synthetic',available_at_exclusive=0,frozen_before_observation_declared=True,hypotheses=[])}
 memberships={}
 for h,n in enumerate([32,1,8,1,1,1]):
    for i in range(n):
      hid=f'M{h}-{i:02}'
      req['catalog']['hypotheses'].append(dict(id=hid,labels={'mechanism':f'M{h}'},predictions={k:packet(cs[h][j]-r,cs[h][j]+r) for j,k in enumerate(names)}))
      memberships[hid]=d['classes'][h]
 req['class_mc']=dict(schema='tlog-class-mc-v1',available_at_exclusive=128,draws=64,seed=126, sampling='uniform_catalog_rows_with_replacement',catalog_scope_complete_declared=True,provenance='declared synthetic labels',queries=[dict(id='joint',view='joint',level='micro',scale='micro',role='target',question='mechanism',mode='noncausal_resampling',classes_by_hypothesis=memberships)])
 checks=0;reports=[]
 def ck(v):
    nonlocal checks
    assert v
    checks+=1
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp)/'query.json'
  def call(q):
    p.write_text(json.dumps(q));env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
    res=subprocess.run([sys.executable,str(core),'--inverse-catalog','--input',str(p)],env=env,timeout=60,capture_output=True,text=True)
    assert res.returncode==0,res.stderr
    return json.loads(res.stdout)
  for case,values in [('partial',[-1.,0.,None]),('complete',[-1.,0.,1.]),('out_of_catalog',[3.,3.,0.])]:
    q=copy.deepcopy(req)
    q['observations']={k:packet(v-.05,v+.05,True) for k,v in zip(names,values) if v is not None}
    expected=set()
    for h in q['catalog']['hypotheses']:
      if all(h['predictions'][k]['bounds'][0]<=v+.05 and h['predictions'][k]['bounds'][1]>=v-.05 for k,v in zip(names,values) if v is not None):expected.add(h['id'])
    res=call(q);base=copy.deepcopy(q);base.pop('class_mc');old=call(base);mc=res.pop('class_mc')
    ck(old==res);ck(set(res['views']['joint']['not_excluded_ids'])==expected)
    z=mc['queries']['joint'];ct=Counter(mc['sampled_catalog_ids'])
    ck(z['not_excluded']['exact_count']==len(expected));ck(z['not_excluded']['sample_count']==sum(ct[h] for h in expected))
    ck(not mc['used_to_prune']);ck(mc['posterior_probability'] is None);ck(not z['causal_effect_estimated'])
    for c in z['combinations']:
      s={h for h in expected if h.startswith(c['question_label']+'-')}
      ck(c['not_excluded']['exact_count']==len(s));ck(c['not_excluded']['sample_count']==sum(ct[h] for h in s))
      x=c['not_excluded'];v=x['absolute_sampling_discrepancy']
      ck(Fraction(v['numerator'],v['denominator'])==abs(Fraction(len(s),44)-Fraction(sum(ct[h] for h in s),64)))
    reports.append(dict(case=case,status=z['status'],exact_count=len(expected),sample_count=z['not_excluded']['sample_count'],full_denominators=[44,64],exact_combination_count=z['exact_combination_count'],missed=z['missed_combinations']))
    if case=='partial':(out/'example_partial.json').write_text(json.dumps(q,sort_keys=True,indent=2)+'\n')
 (out/'cli_results.json').write_text(json.dumps(dict(checks=checks,core_sha256=SHA,reports=reports),sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--core',type=Path,required=True);p.add_argument('--results',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();main(a.core,a.results,a.out)
