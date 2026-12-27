"""Independent audit of frozen output structure/weights and group-level scores; no source edits."""
import pathlib,json,math,statistics,hashlib,sys
import numpy as np
P=pathlib.Path(__file__).resolve().parent
checks=0
def ck(v):
 global checks
 assert v;checks+=1
fit=json.loads((P/'DEV/FIT.json').read_text());models=fit['models'];ck(models['H4']==models['H5']==models['H7core'])
ck(len(models)==94);dims={};sum_sq={}
for k,v in models.items():
 add='red' if k in ('S_red','UniformRed','H7red') else 'extra' if k in ('S_extra','UniformExtra','H7extra','Chain') or k.startswith('Pseudo') else 'none'
 pre=fit['prep'][add];sw=v['weights'];base=others=0.
 expected=set(sum(v['groups'],[]));ck(len(expected)==sum(map(len,v['groups'])))
 for n,w in sw.items():
  d=len(pre[n]['cat'])+2 if 'cat' in pre[n] else 2
  if n.startswith('S') and n[1:].isdigit():base+=d*w*w
  else:others+=d*w*w;ck(n in expected)
 ck(abs(base-1)<1e-12);ck(abs(others-(1 if expected else 0))<1e-12)
 ck(abs(v['ridge']['df']-8)<1e-12);ck(v['ridge']['rank']>8)
 sum_sq[k]={'base':base,'extra_fields':others};dims[k]=len(expected)
ck(all(dims[f'Pseudo{i:02}']==33 for i in range(16)));ck(dims['H7extra']==dims['UniformExtra']==dims['H7red']==33)
ck(dims['H4']==dims['H5']==dims['H7core']==29)
out={'fits':len(models),'weights':sum_sq,'field_counts':dims,'stages':{}}
for stage in ('DEV','HELD'):
 d=json.loads((P/stage/'RAW.json').read_text());bits={};q={}
 ck([r['i'] for r in d]==list(range(64)))
 for g in d:
  i=g['i'];b=[(i//(2**k))%2 for k in range(6)];ck(g['bits']==b);o=g['oracle'];phase=int(stage=='HELD')
  ck(g['phase']==phase);ck(o['pole']==([.25,.92] if phase==0 else [.50,.97])[b[3]])
  ck(o['q']==1+2*b[4]);ck(o['transition_index']==(128 if b[2] else None))
  ck(o['confining']==bool(b[0]));ck(o['saturation_transfer']==bool(b[1]));ck(abs(o['lyapunov_continuous']-(math.log(2+phase) if b[5] else 0))<1e-15)
  ck(len(g['raw_A'])==256);ck(all(len(row)==128 for row in g['raw_extra']+g['raw_red']))
  ck(len(g['raw_extra'])==len(g['raw_red'])==2)
  ck(len(g['qualified']['fields'])==29);bits[tuple(g['bits'])]=1
  for v in g['quality']:
   q[v['type']]=q.get(v['type'],[])+[v['qualified']['status']]
   ck(len(v['qualified']['fields'])==29)
   if v['type']=='gap':ck(sum(x is None for x in v['values'])==4)
   if v['type'] in ('gap','constant'):ck(v['qualified']['status']=='REFUSED_PREFLIGHT')
 ck(len(bits)==64);ck(sum(map(len,q.values()))==8)
 out['stages'][stage]={'groups':len(d),'qualifications':q}
 if stage=='HELD':Y=np.array([g['bits'] for g in d])
held=json.loads((P/'HELD/RESULTS.json').read_text());ck(held['predictions']['H4']==held['predictions']['H5']==held['predictions']['H7core'])
for name,p in held['predictions'].items():
 ck(np.shape(p)==(64,6));ck(np.all(np.isfinite(p)));ck(np.min(p)>=0 and np.max(p)<=1)
 e=(np.array(p)-Y)**2;score=held['results'][name];ck(abs(float(e.mean())-score['brier'])<1e-13)
 ck(np.max(np.abs(e.mean(0)-score['axis_brier']))<1e-13)
 ck(np.array_equal(((np.array(p)>=.5)!=Y).sum(0),score['errors']))
for ref,v in held['tests'].items():
 d=((np.array(held['predictions'][ref])-Y)**2-(np.array(held['predictions']['H7extra'])-Y)**2).mean(1)
 ck(abs(float(d.mean())-v['gain'])<1e-13);ck(int((d>1e-12).sum())==v['wins']);ck(int((d<-1e-12).sum())==v['losses'])
codes=np.max(Y*np.arange(1,7),axis=1);counts=[int((codes==j).sum()) for j in range(7)];ck(counts==[1,1,2,4,8,16,32])
centroids=np.array([Y[codes==j].mean(0) for j in range(7)])
ck(np.array_equal(centroids,fit['chain_centroids']))
ck(abs(float(((Y-centroids[codes])**2).mean())-.16796875)<1e-15)
out['analytic_chain']={'counts':counts,'oracle_Brier':float(((Y-centroids[codes])**2).mean())}
out['assertions']=checks;out['n_predictions']=len(held['predictions'])*64*6;out['primary_gates']=sum(bool(v.get('passed')) for v in held['tests'].values())
(P/'AUDIT.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(checks,out['n_predictions'],out['primary_gates'])
