"""Verify overlap projection of actual V3.6.3; no robust containment claim for engine."""
import argparse,json,hashlib,subprocess,sys,tempfile,os,copy
from pathlib import Path
SHA='cdad29e3536431c08cfa080cf4b96793baf575ba41c575f4fe096720e7acc5d4'
def main(core,src,out):
 assert hashlib.sha256(core.read_bytes()).hexdigest()==SHA
 d=json.loads((src/'results.json').read_text());inputs=json.loads((src/'inputs.json').read_text());led=json.loads((src/'ledger.json').read_text())
 centers=d['center'];den=d['den'];t=d['thresholds']['X:1/10']['value']
 def packet(a,b,obs=False):
    p=dict(status='declared_bound',provenance='synthetic S127 measurements',bounds=[a,b])
    if obs:p.update(available_at_exclusive=128,resolution_declared=True,independence_declared=False)
    return p
 names=[f'h{i+1}-c{j+1}' for i in range(3) for j in range(4)]
 q=dict(schema='tlog-finite-inverse-v1',cutoff_exclusive=128,questions=['mechanism'],coordinates=[dict(id=k,level='micro' if i<4 else 'meso' if i<8 else 'macro',scale='micro' if i<4 else 'meso' if i<8 else 'macro',role='target',field=None,backend='external',kind='numeric',quantity_type='signed',unit='synthetic',support='declared') for i,k in enumerate(names)],observations={},views=[dict(id='joint',coordinates=names,extends=[])],catalog=dict(id='S127',provenance='DEV centers and CAL bound',available_at_exclusive=0,frozen_before_observation_declared=True,hypotheses=[]))
 masks={}
 for l in range(5):
    pred={k:packet(centers[l][i//4][i%4]-t*den[i//4][i%4],centers[l][i//4][i%4]+t*den[i//4][i%4]) for i,k in enumerate(names)}
    q['catalog']['hypotheses'].append(dict(id=f'M{l}',labels={'mechanism':f'M{l}'},predictions=pred))
    masks[f'M{l}']=[] if l==0 else [f'C{l}']
 q['class_mc']=dict(schema='tlog-class-mc-v1',available_at_exclusive=128,draws=16,seed=127,sampling='uniform_catalog_rows_with_replacement',catalog_scope_complete_declared=True,provenance='synthetic generator labels',queries=[dict(id='joint',view='joint',level='micro',scale='micro',role='target',question='mechanism',mode='noncausal_resampling',classes_by_hypothesis=masks)])
 n=0;records=[]
 def ck(v):
    nonlocal n
    assert v;n+=1
 with tempfile.TemporaryDirectory() as tmp:
  path=Path(tmp)/'req.json'
  def call(q):
    path.write_text(json.dumps(q));e=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
    r=subprocess.run([sys.executable,str(core),'--inverse-catalog','--input',str(path)],capture_output=True,text=True,env=e,timeout=60)
    assert r.returncode==0,r.stderr
    return json.loads(r.stdout)
  for condition in ['nominal','missing','ood']:
    r=next(v for v in inputs['held'] if v['condition']==condition and v['label']>0)
    x=copy.deepcopy(q);x['observations']={k:packet(r['x'][i//4][i%4]-r['u'][i//4][i%4],r['x'][i//4][i%4]+r['u'][i//4][i%4],True) for i,k in enumerate(names) if r['available'][i//4][i%4]}
    actual=call(x);mc=actual.pop('class_mc');base=copy.deepcopy(x);base.pop('class_mc');ck(call(base)==actual)
    expect=next(a for a in led if (a['g'],a['label'],a['key'],a['views'])==(r['g'],r['label'],'X:1/10',3))
    ck(actual['views']['joint']['not_excluded_ids']==[f'M{i}' for i in expect['possible']])
    ck(not mc['used_to_prune']);ck(mc['posterior_probability'] is None);ck(not mc['queries']['joint']['causal_effect_estimated'])
    records.append(dict(condition=condition,possible=expect['possible'],robust_external=expect['robust'],core_status=actual['views']['joint']['status'],class_status=mc['queries']['joint']['status']))
    if condition=='nominal':(out/'example_cli.json').write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
 (out/'cli_results.json').write_text(json.dumps(dict(checks=n,core_sha256=SHA,scope='actual engine overlap only, robust containment external',cases=records),sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--core',type=Path,required=True);p.add_argument('--src',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();main(a.core,a.src,a.out)
