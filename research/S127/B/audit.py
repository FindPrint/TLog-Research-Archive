"""Independent prefix/counterfactual invariants, F3 sample and archived model scores."""
import argparse,collections,json
from pathlib import Path
import numpy as np,measure
def main():
 p=argparse.ArgumentParser()
 for k in ('core','raw','measures','results','diagnostic','out'):p.add_argument(k,type=Path)
 a=p.parse_args();z=np.load(a.raw,allow_pickle=False);rows=json.loads(a.measures.read_text());r= json.loads(a.results.read_text());diag=json.loads(a.diagnostic.read_text());cnt=collections.Counter()
 def ck(k,ok):assert bool(ok),k;cnt[k]+=1
 ck('core',measure.sha(a.core)==measure.CORE_SHA);ck('shape',len(rows)==180 and len(set(z['group']))==90);measure.init(str(a.core),str(a.raw))
 for i,row in enumerate(rows):
  ck('record_alignment',row['record']==i and all(row[k]==z[k][i] for k in ('group','split','label','family','level','rep','context','kind','resolution')))
  ck('response_difference',np.array_equal(z['treated'][i]-z['passive'][i],z['response'][i],equal_nan=True))
  ck('pre_pulse_zero',np.array_equal(z['response'][i,:32],np.zeros(32)))
  ck('prefix_length',len(z['passive'][i])==128 and len(z['true_signal'][i])==160 if 'true_signal' in z else len(z['passive'][i])==128 and len(z['true'][i])==160)
  if row['context']=='missing':ck('missing',np.isnan(z['passive'][i,70]) and np.isnan(z['response'][i,70]))
  if row['context']=='quantized':ck('quantized',np.array_equal(z['passive'][i],np.round(z['passive'][i]/.25)*.25))
  for role,k in [('PASSIVE','passive'),('RESPONSE','response')]:
   for n in (48,80,128):
    xx=z[k][i,:n];b=row['views'][role][str(n)]
    ck('all_fields',len(b['fields'])==29)
    for f,t in b['fields'].items():
     ck('typed_slots',set(t)=={'value','status','unit','class'})
     if row['context']=='missing' and n>70:ck('gap_refusal',t['status']=='REFUSED_PREFLIGHT' and t['value'] is None)
    if np.isfinite(xx).all():ck('direct_variance',np.isclose(b['direct']['sd']**2,np.var(xx)))
    else:ck('missing_direct',all(v is None for v in b['direct'].values()))
    if i%12==0:
     bb=measure.CORE.s57_qualified_battery(xx,backend='f3',order='ordered_time',dt=1.,resolution=row['resolution'] or None,clock_provenance='synthetic declared dt=1; not physical sensor clock')
     for f,t in bb['fields'].items():ck('actual_F3_fields',measure.clean(t['value'])==b['fields'][f]['value'] and t['status']==b['fields'][f]['status'])
  for n in (48,80,128):
   x=z['response'][i,:n];o=row['recovery'][str(n)]
   if np.isfinite(x).all() and abs(x[32])>max(row['resolution'],32*np.spacing(max(abs(x)))):
    inds=np.flatnonzero(abs(x[33:])<=abs(x[32])/np.e);v=int(inds[0]+1) if len(inds) else None
    ck('recovery_threshold',v==o['recovery_ticks'] and (not len(inds))==o['censored'])
   elif not np.isfinite(x).all():ck('recovery_gap_refused',all(v is None for v in o.values()))
 for g in range(90):
  ix=np.where(z['group']==g)[0];ck('pair',len(ix)==2 and np.array_equal(z['innovation'][ix[0]],z['innovation'][ix[1]]) and np.array_equal(z['driver'][ix[0]],z['driver'][ix[1]]) and np.array_equal(z['true'][ix[0],:24],z['true'][ix[1],:24]) and z['label'][ix[0]]==0 and z['label'][ix[1]]==1)
  if z['kind'][ix[0]]=='alias' or z['context'][ix[0]]=='hidden_frame':
   ck('exact_alias',np.array_equal(z['passive'][ix[0]],z['passive'][ix[1]]) and np.array_equal(z['response'][ix[0]],z['response'][ix[1]]) and rows[ix[0]]['views']==rows[ix[1]]['views'])
  if z['family'][ix[0]]==3:
   for i in ix:
    u=z['probe'][i]-z['true'][i];sg=z['pulse_sign'][i];ck('impulse_C4',np.isclose(u[32],sg*.5))
    for t in range(33,128):ck('recurrence_C4',np.isclose(u[t],z['parameter'][i,t]*u[t-1],rtol=1e-12,atol=1e-12))
 sp_rows={sp:[q for q in rows if q['split']==sp and q['kind']=='principal'] for sp in ('CAL','HELD','TRANSFER')}
 he=sp_rows['HELD'];yg=np.array([q['label'] for q in he]);g=np.array([q['group'] for q in he]);fam=np.array([q['family'] for q in he]);losses={}
 for mode,o in r['results'].items():
  for typ,v in o['models'].items():
   for sp,rs in sp_rows.items():
    y=np.array([q['label'] for q in rs]);pr=np.array(v[sp.lower()+'_probabilities']);ck('simplex',np.allclose(pr.sum(axis=1),1));d=np.sum((np.eye(2)[y]-pr)**2,axis=1)
    ck('brier',np.isclose(d.mean(),v[sp]['brier']));ck('accuracy',np.isclose(np.mean(pr.argmax(axis=1)==y),v[sp]['accuracy']))
    th=v['threshold_CAL'];ac=np.max(pr,axis=1)>=th if th is not None else np.zeros(len(y),bool)
    ck('coverage_counts',ac.sum()==v['selective_'+sp]['accepted'] and np.sum(ac&(pr.argmax(axis=1)!=y))==v['selective_'+sp]['errors_accepted'])
    if sp=='HELD':losses[mode,typ]=d
    if sp=='TRANSFER':
     for j in range(0,len(rs),2):
      if rs[j]['context']=='hidden_frame':ck('hidden_frame_prediction_alias',np.array_equal(pr[j],pr[j+1]))
   pa=np.array(v['alias_probabilities']);ck('alias_prediction',np.array_equal(pa[::2],pa[1::2]))
 for k,o in r['gates_HELD'].items():
  u,v=k.split('->')
  for typ in ('LR','ET'):
   d=losses[u,typ]-losses[v,typ];rng=np.random.default_rng(1270207+11)
   per=[np.array([d[g==j].mean() for j in sorted(set(g[fam==f]))]) for f in range(6)]
   draw=np.mean([p0[rng.integers(len(p0),size=(2000,len(p0)))].mean(axis=1) for p0 in per],axis=0);ci=np.quantile(draw,[.05/20,1-.05/20])
   ck('gate',np.isclose(d.mean(),o[typ]['gain']) and np.allclose(ci,o[typ]['ci_simultaneous_per_contrast']) and bool(ci[0]>0)==o[typ]['passes'])
  ck('joint_gate',o['joint']==(o['LR']['passes'] and o['ET']['passes']))
 for k,v in diag['summary'].items():
  sp,f,l=k.split('|');rs=[r for r in diag['records'] if r['split']==sp and r['family']==int(f) and r['label']==int(l)]
  ck('cascade_summary',len(rs)==v['n'] and sum(bool(q['motifs']) for q in rs)==v['any_motif'] and sum(len(q['motifs']) for q in rs)==v['total_motifs'])
 measure.dump(a.out,{'all_passed':True,'total':sum(cnt.values()),'checks':dict(cnt),'scope':'synthetic prefix/counterfactual invariants, F3 recheck, probability scores, gate and alias checks'})
if __name__=='__main__':main()
