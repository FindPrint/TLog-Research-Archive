import argparse,hashlib,json,math,collections,sys,importlib.util
from pathlib import Path
import h5py,numpy as np
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor
P=Path(__file__).parent
def sha(b):return hashlib.sha256(b).hexdigest()
def loadcore(path):
 assert sha(Path(path).read_bytes())==(P/'CORE.sha256').read_text().split()[0]
 s=importlib.util.spec_from_file_location('s130d_core',path);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m);return m
def scalar(g,key):return float(np.asarray(g[key][()]).reshape(-1)[0])
def units(g,u):return g['data'].attrs.get('unit')==u and np.isfinite(float(g['data'].attrs.get('conversion',np.nan))) and float(g['data'].attrs['conversion'])>0
def values(g):return g['data'][:].astype(float)*float(g['data'].attrs['conversion'])+float(g['data'].attrs.get('offset',0.))
def pulse_candidates(f):
 out=[];counts=collections.Counter()
 for key,g in f['acquisition'].items():
  if g.attrs.get('neurodata_type')!='CurrentClampSeries' or 'subthreshold' not in g.attrs.get('stimulus_description','').lower():continue
  counts['subthreshold_sweeps']+=1
  k=key.replace('AD0','DA0');b=f['stimulus/presentation'].get(k)
  if b is None or b.attrs.get('neurodata_type')!='CurrentClampStimulusSeries' or not units(g,'volts') or not units(b,'amperes'):counts['units_or_pair']+=1;continue
  if float(g['starting_time'].attrs['rate'])!=50000 or float(b['starting_time'].attrs['rate'])!=50000 or abs(scalar(g,'starting_time')-scalar(b,'starting_time'))>1e-6 or g['data'].shape!=b['data'].shape:counts['clock_or_length']+=1;continue
  # Current only determines pulse ranking; no response voltage consulted until locked.
  i=values(b)*1e12
  if not np.isfinite(i).all():counts['nonfinite_command']+=1;continue
  cuts=np.r_[0,np.flatnonzero(np.diff(i)!=0)+1,len(i)]
  for a,z in zip(cuts[:-1],cuts[1:]):
   amp=i[a]
   if not(-150<=amp<=-20) or z-a<47500 or a<12500 or z+12500>len(i):continue
   if np.max(abs(i[a-12500:a]))>1 or np.max(abs(i[z:z+12500]))>1:continue
   out.append((abs(amp+50),int(g.attrs['sweep_number']),int(a),int(z),float(amp),key))
 counts['candidate_pulses']=len(out)
 return sorted(out),dict(counts)
def desc(x):
 z=x-x.mean();u=x[:-1];v=x[1:];t=np.arange(len(x))/50000;t-=t.mean()
 return {'mean':float(x.mean()),'SD':float(np.std(x,ddof=1)),'lag1':float(np.corrcoef(u,v)[0,1]) if u.std()>0 and v.std()>0 else None,'slope':float(z@t/(t@t))}
def extrapolate(x):
 # fit fixed-grid exponential to same prefix; no postcut data; values in mV.
 t=np.arange(len(x))/50000
 best=None
 for tau in np.geomspace(.001,.2,61):
  q=np.exp(-t/tau);A=float(q@x/(q@q));err=float(np.mean((x-A*q)**2))
  if best is None or err<best[0]:best=(err,float(tau),A)
 _,tau,A=best
 return float(abs(A)*np.mean(np.exp(-np.arange(5000,10000)/50000/tau))),tau,A
def battery(m,x):
 d=m.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=.00002,clock_provenance='NWB starting_time/rate 50kHz; no independent clock calibration')['fields']
 assert len(d)==29
 return {k:{'status':v['status'],'kind':v['kind'],'value':None if v['value'] is None else str(v['value']) if v['kind']=='categorical' else float(v['value'])} for k,v in d.items()}
def record(f,m,s):
 counts={};cand,counts=pulse_candidates(f)
 if not cand:return None,'NO_PULSE',counts
 _,sweep,a,z,amp,key=cand[0];g=f['acquisition'][key];v=values(g)*1000
 if not np.isfinite(v).all():return None,'NONFINITE_VOLTAGE',counts
 base=float(np.mean(v[a-5000:a]));end=float(np.mean(v[z-5000:z]))
 if not -110<=base<=-35:return None,'BASELINE_OUTSIDE',counts
 first=v[z:z+1000]-base;target=float(np.mean(abs(v[z+5000:z+10000]-base)))
 exp,tau,A=extrapolate(first);last=float(abs(first[-1]));features={'amp':amp,'base':base,'end_minus_base':end-base,'last':float(first[-1]),'exp_target':exp,'exp_tau':tau,'exp_A':A}|{'full/'+k:v for k,v in desc(first).items()}
 fields={}
 direct={}
 for n in (128,256,512):
  x=first[-n:];direct[str(n)]=desc(x);fields[str(n)]=battery(m,x)
 for n,x in direct.items():
  for k,v in x.items():features[f'{n}/{k}']=v
 for k in direct['128']:features['signed/'+k]=direct['512'][k]-direct['128'][k] if direct['512'][k] is not None and direct['128'][k] is not None else None
 union={}
 for n,y in fields.items():
  for k,v in y.items():union[f'{n}/{k}']=v['value'];union[f'{n}/{k}/status']=v['status']
 for k in fields['128']:
  a0,b0=fields['128'][k],fields['512'][k]
  union['signed/'+k]=b0['value']-a0['value'] if a0['kind']=='numeric' and b0['kind']=='numeric' and a0['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO') and b0['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO') else None
 return {'index':s['index'],'split':s['split'],'sweep':sweep,'on':int(cand[0][2]),'off':z,'target':target,'direct':features,'union':features|{'F/'+k:v for k,v in union.items()},'fields':fields,'persist':last,'exp':exp,'future_bound':[z+5000,z+10000],'prefix_bound':[z,z+1000]},'QUALIFIED',counts
def matrices(train,test,mode):
 X=[];Y=[]
 for k in sorted(train[0][mode]):
  x=[r[mode][k] for r in train];y=[r[mode][k] for r in test]
  if any(isinstance(v,str) for v in x):
   cats=sorted({v for v in x if isinstance(v,str)})
   for v in cats:X.append([z==v for z in x]);Y.append([z==v for z in y])
   X.append([z not in cats for z in x]);Y.append([z not in cats for z in y]);continue
  x=np.array([v if v is not None else np.nan for v in x],float);y=np.array([v if isinstance(v,(int,float)) else np.nan for v in y],float)
  xx=np.isfinite(x);yy=np.isfinite(y);X.append(~xx);Y.append(~yy)
  if not np.any(xx):continue
  med=np.median(x[xx]);u=np.where(xx,x,med);v=np.where(yy,y,med);sd=u.std()
  if sd<=32*np.spacing(max(abs(u))):continue
  X.append((u-med)/sd);Y.append((v-med)/sd)
 return np.array(X).T,np.array(Y).T
def fit(rows):
 tr=[r for r in rows if r['split']=='TRAIN'];he=[r for r in rows if r['split']=='HELD']
 if len(tr)<5 or len(he)<3:return {'status':'NO_GO_SUPPORT','TRAIN':len(tr),'HELD':len(he)}
 y=np.array([r['target'] for r in he]);t=np.array([r['target'] for r in tr]);pred={k:[r[k] for r in he] for k in ('persist','exp')};mae={k:float(np.mean(abs(np.array(v)-y))) for k,v in pred.items()};columns={}
 for mode in ('direct','union'):
  X,Y=matrices(tr,he,mode);columns[mode]=X.shape[1]
  for name,model in [('Ridge',Ridge(alpha=10)),('ET',ExtraTreesRegressor(n_estimators=128,min_samples_leaf=2,random_state=130,n_jobs=1))]:
   model.fit(X,t);v=model.predict(Y);pred[mode+'/'+name]=v.tolist();mae[mode+'/'+name]=float(np.mean(abs(v-y)))
 best=min(mae['persist'],mae['exp'])
 passes=all(mae['union/'+k]<=.9*min(mae['direct/'+k],best) for k in ('Ridge','ET'))
 return {'status':'DESCRIPTIVE_GROUP_DISJOINT','TRAIN':len(tr),'HELD':len(he),'MAE_mV':mae,'columns':columns,'gate_descriptive':bool(passes),'local_predictions':pred}
def main():
 p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--core',required=True);p.add_argument('--output',required=True);p.add_argument('--detail',required=True);a=p.parse_args()
 for l in (P/'GEL.sha256').read_text().splitlines():
  h,n=l.split();assert sha((P/Path(n).name).read_bytes())==h
 sel=json.loads((P/'selection.json').read_text());m=loadcore(a.core);rows=[];ref=collections.Counter();counts=collections.Counter();proof=[];status=collections.Counter();fields=collections.Counter()
 for s in sel['files']:
  path=Path(a.data)/f'{s["index"]:02}.nwb'
  if not path.exists():ref[s['split']+'/DOWNLOAD_MISSING']+=1;continue
  assert path.stat().st_size==s['size']
  proof.append({'index':s['index'],'bytes':s['size'],'sha256':sha(path.read_bytes())})
  if s['split']=='PILOT':continue
  with h5py.File(path,'r') as f:
   if f['general/subject/subject_id'][()].decode()!=s['path'].split('/')[0].removeprefix('sub-'):ref[s['split']+'/SUBJECT_ID_MISMATCH']+=1;continue
   r,k,c=record(f,m,s);ref[s['split']+'/'+k]+=1;counts.update(c)
   if r is None:continue
   rows.append(r)
   for n,ff in r['fields'].items():
    for k,v in ff.items():fields[f'{s["split"]}|{n}|{k}|{v["status"]}']+=1
 fitout=fit(rows);pred=fitout.pop('local_predictions',None)
 result={'scope':'same-lab retrospective donor-disjoint mouse patch clamp, independent command but recovery same voltage sensor; no external mechanism proof','source_proof':proof,'qualification':dict(ref),'sweeps':dict(counts),'batteries':len(rows)*3,'slots':len(rows)*3*29,'field_status':dict(fields),'comparison':fitout}
 Path(a.output).write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n')
 Path(a.detail).write_text(json.dumps({'rows':rows,'predictions':pred},indent=2,sort_keys=True,allow_nan=False)+'\n')
if __name__=='__main__':main()
