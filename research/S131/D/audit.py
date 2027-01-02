"""Independent audit of source, phase support, Fourier bandpower, group scoring."""
import argparse,json,hashlib,collections
from pathlib import Path
import numpy as np,h5py
p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--result',required=True);p.add_argument('--detail',required=True);p.add_argument('--output',required=True);a=p.parse_args()
P=Path(__file__).parent;sel=json.loads((P/'selection.json').read_text());dig=json.loads((P/'source_digests.json').read_text());r=json.loads(Path(a.result).read_text());Q=json.loads(Path(a.detail).read_text());C=collections.Counter()
def ck(x,k):assert x,k;C[k]+=1
for q in dig:
 if q['status']!='OK':continue
 f=Path(a.data)/f"{q['index']:02}.nwb";ck(f.stat().st_size==q['size'] and hashlib.sha256(f.read_bytes()).hexdigest()==q['sha256'],'source_sha256')
sets={k:set(z['path'].split('/')[0] for z in sel['files'] if z['split']==k) for k in ('PILOT','TRAIN','HELD')}
ck(len(sets['PILOT'])==1 and len(sets['TRAIN'])==10 and len(sets['HELD'])==7 and not any(sets[a]&sets[b] for a,b in [('PILOT','TRAIN'),('PILOT','HELD'),('TRAIN','HELD')]),'donor_split')
def logpower(x):
 n=len(x);w=.5-.5*np.cos(2*np.pi*np.arange(n)/n);v=np.fft.rfft((x-x.mean())*w);p=abs(v)**2/w.sum()**2;p[1:-1]*=2
 f=np.fft.rfftfreq(n,.1);return float(np.log(p[(f>=.2)&(f<=.4)].sum()))
fields=collections.Counter()
for q in Q['rows']:
 i=q['index'];s=sel['files'][i];ck(s['split']==q['split'] and s['split']!='PILOT','session_split')
 with h5py.File(Path(a.data)/f'{i:02}.nwb','r') as f:
  ck(f['general/subject/subject_id'][()].decode()==q['subject']==s['path'].split('/')[0][4:],'id')
  label=f['session_description'][()].decode().lower().replace(' ','');ck(q['condition']==int('40hz' in label),'label')
  v={}
  for n in ('Baseline','Stim','0 Min','30 Min'):
   d=f[f'processing/Timeseries{n}/BFI'];t=d['timestamps'][:];x=d['data'][-2000:].astype(float)*d['data'].attrs['conversion']+d['data'].attrs.get('offset',0.)
   ck(len(x)==2000 and np.all(np.isfinite(x)) and np.allclose(np.diff(t),.1,rtol=0,atol=1e-6) and d['data'].attrs['unit']=='a.u.','support')
   v[n]=logpower(x)
   if n!='30 Min':ck(abs(v[n]-q['direct'][n+'/log_power'])<1e-10,'input_bandpower')
  ck(abs(v['30 Min']-v['Baseline']-q['target'])<1e-10 and abs(v['0 Min']-v['Baseline']-q['persist'])<1e-10 and abs(v['Stim']-v['Baseline']-q['stim'])<1e-10,'target')
 for ph in q['fields']:
  ck(ph!='30 Min','future_battery_excluded')
  for n,g in q['fields'][ph].items():
   ck(len(g)==29,'battery_fields')
   for k,v in g.items():fields[f'{q["split"]}|{ph}|{n}|{k}|{v["status"]}']+=1
ck(dict(fields)==r['field_status'] and len(Q['rows'])*9*29==r['slots'],'batteries')
z=r['comparison'];pred=Q['predictions'];he=[x for x in Q['rows'] if x['split']=='HELD']
if pred is not None:
 for k,v in pred.items():
  g=collections.defaultdict(list)
  for x,y in zip(he,v):g[x['subject']].append(abs(y-x['target']))
  mae=np.mean([np.mean(x) for x in g.values()]);ck(abs(mae-z['group_mae'][k])<1e-12,'group_mae')
 w=z['group_mae'];best=min(w[k] for k in ('zero','persist','stim'));ck(z['gate_primary']==all(w['UNION/'+k]<=.9*min(w['BASE/'+k],best) for k in ('Ridge','ET')),'gate')
Path(a.output).write_text(json.dumps({'assertions':sum(C.values()),'checks':dict(C),'scope':'independent spectral target/score/support, not proof of mechanism'},indent=2,sort_keys=True)+'\n')
