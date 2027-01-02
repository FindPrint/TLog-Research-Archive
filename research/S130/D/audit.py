"""Independent check of NWB identity, official digest, event timing, targets and summary."""
import argparse,json,hashlib,collections,math
from pathlib import Path
import h5py,numpy as np
p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--result',required=True);p.add_argument('--detail',required=True);p.add_argument('--output',required=True);a=p.parse_args()
P=Path(__file__).parent;S=json.loads((P/'selection.json').read_text());R=json.loads(Path(a.result).read_text());Q=json.loads(Path(a.detail).read_text());dig={x['index']:x for x in json.loads((P/'source_digests.json').read_text())};C=collections.Counter()
def ck(b,k):assert b,k;C[k]+=1
for q in R['source_proof']:
 i=q['index'];p=Path(a.data)/f'{i:02}.nwb';b=p.read_bytes()
 ck(len(b)==q['bytes'] and hashlib.sha256(b).hexdigest()==q['sha256']==dig[i]['digest']['dandi:sha2-256'],'official_sha256')
held=[];train=[];ctr=collections.Counter()
for r in Q['rows']:
 i=r['index'];s=S['files'][i];ck(s['split']==r['split'] and i!=0,'split')
 with h5py.File(Path(a.data)/f'{i:02}.nwb','r') as f:
  ck(f['general/subject/subject_id'][()].decode()==s['path'].split('/')[0][4:],'subject')
  a0=[x for x in f['acquisition'].values() if int(x.attrs.get('sweep_number',-1))==r['sweep'] and x.attrs.get('neurodata_type')=='CurrentClampSeries'];ck(len(a0)==1,'unique_sweep');g=a0[0]
  b=f['stimulus/presentation'][g.name.rsplit('/',1)[-1].replace('AD0','DA0')]
  cv=lambda h,scale:h['data'][:].astype(float)*float(h['data'].attrs['conversion'])*scale+float(h['data'].attrs.get('offset',0.))*scale
  v=cv(g,1000);I=cv(b,1e12);on,off=r['on'],r['off']
  ck(off-on>=47500 and np.allclose(I[on:off],I[on],atol=1e-9) and np.max(abs(I[on-12500:on]))<=1 and np.max(abs(I[off:off+12500]))<=1,'pulse')
  ck(g['data'].attrs['unit']=='volts' and b['data'].attrs['unit']=='amperes' and g['starting_time'].attrs['rate']==b['starting_time'].attrs['rate']==50000,'unit_clock')
  base=math.fsum(v[on-5000:on])/5000;end=math.fsum(v[off-5000:off])/5000
  ck(abs(base-r['direct']['base'])<1e-10 and abs(end-base-r['direct']['end_minus_base'])<1e-10,'baseline_end')
  y=math.fsum(abs(x-base) for x in v[off+5000:off+10000])/5000
  ck(abs(y-r['target'])<1e-10 and r['future_bound']==[off+5000,off+10000] and r['prefix_bound']==[off,off+1000],'target_no_overlap')
  ck(abs(abs(v[off+999]-base)-r['persist'])<1e-10,'persistence')
  for n,q in r['fields'].items():
   ck(len(q)==29 and int(n)<=1000,'battery')
   for k,x in q.items():ctr[f'{r["split"]}|{n}|{k}|{x["status"]}']+=1
 (train if r['split']=='TRAIN' else held).append(r)
ck(dict(ctr)==R['field_status'] and len(Q['rows'])*87==R['slots'],'battery_count')
z=R['comparison'];ck(z['TRAIN']==len(train) and z['HELD']==len(held),'group_counts')
if Q['predictions'] is not None:
 for name,pred in Q['predictions'].items():
  mae=math.fsum(abs(x-r['target']) for x,r in zip(pred,held))/len(held)
  ck(abs(mae-z['MAE_mV'][name])<1e-12,'mae')
 w=z['MAE_mV'];ck(z['gate_descriptive']==all(w['union/'+k]<=.9*min(w['direct/'+k],w['persist'],w['exp']) for k in ('Ridge','ET')),'gate')
Path(a.output).write_text(json.dumps({'assertions':sum(C.values()),'checks':dict(C),'scope':'official SHA, donor IDs, pulse/time/target and MAE; no causal or external validation'},indent=2,sort_keys=True)+'\n')
