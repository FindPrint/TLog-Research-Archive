import argparse,hashlib,json,math,collections,sys,importlib.util
from pathlib import Path
import h5py,numpy as np
from scipy.signal import periodogram
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor
P=Path(__file__).parent;PHASES=('Baseline','Stim','0 Min','30 Min');SCALES=(128,256,512)
FAMS={'C2':('Higuchi','Katz','Petrosian','Sevcik','BoxCounting','DFA_Dim','PermutationEntropy'),'C3':('CorrelationD2','InformationD1','TwoNN','VisibilityGraph','FisherInfo'),'C5':('LevinaBickel','PCAIntrinsic95','LocalPCA','GraphDimension','MFA_Dim','LZ76_Witness'),'C6':('SpectralBeta','SpectralR2','SpectralDimension','SpectralDimensionBruteInfo','SpectralRegime','Hurst','HurstRS_Raw','SampleEn','MaxLyapunov','MultifractalDeltaAlpha','SingularityFmax')}
def sha(b):return hashlib.sha256(b).hexdigest()
def loadcore(path):
 assert sha(Path(path).read_bytes())==(P/'CORE.sha256').read_text().split()[0]
 s=importlib.util.spec_from_file_location('s131d_core',path);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m);return m
def string(x):return x.decode() if isinstance(x,bytes) else str(x)
def condition(f):
 s=string(f['session_description'][()]).lower()
 is40='40hz' in s.replace(' ','');is0='0hz' in s.replace(' ','').replace('40hz','') or 'control' in s or 'constant' in s
 if is40==is0:return None
 return int(is40)
def phase(f,n):
 k=f'processing/Timeseries{n}/BFI'
 if k not in f:return None,'MISSING_PHASE'
 g=f[k];x=g['data'];t=g['timestamps'];dt=np.diff(t[:]);c=float(x.attrs.get('conversion',np.nan));off=float(x.attrs.get('offset',0.))
 if x.attrs.get('unit')!='a.u.' or t.attrs.get('unit')!='seconds' or not np.isfinite(c) or c<=0 or not np.isfinite(off):return None,'UNITS'
 if x.ndim!=1 or t.shape!=x.shape or len(x)<2000 or not np.isfinite(t[:]).all() or not np.all(abs(dt-.1)<=1e-6):return None,'TIME_SUPPORT'
 v=x[-2000:].astype(float)*c+off
 if not np.isfinite(v).all():return None,'NONFINITE'
 return v,'QUALIFIED'
def desc(x):
 f,p=periodogram(x-x.mean(),fs=10,window='hann',scaling='spectrum',detrend=False);power=float(np.sum(p[(f>=.2)&(f<=.4)]));total=float(p.sum());peak=float(f[1+np.argmax(p[1:])]);t=np.arange(len(x))/10;t-=t.mean();z=x-x.mean()
 lag=float(np.corrcoef(x[:-1],x[1:])[0,1]) if x[:-1].std()>0 and x[1:].std()>0 else None
 return {'mean':float(x.mean()),'sd':float(x.std(ddof=1)),'lag1':lag,'slope':float(t@z/(t@t)),'log_power':float(np.log(power)) if power>0 else None,'peak':peak,'relative_bandpower':power/total if total>0 else None}
def battery(m,x):
 d=m.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=.1,clock_provenance='NWB phase-local timestamps 10Hz, no independent acquisition-clock calibration')['fields']
 assert len(d)==29 and set(d)==set(sum(FAMS.values(),()))
 return {k:{'status':v['status'],'kind':v['kind'],'value':None if v['value'] is None else str(v['value']) if v['kind']=='categorical' else float(v['value'])} for k,v in d.items()}
def spmap(f):
 out={}
 for n in ('BFI','VOA'):
  k=f'processing/Maps/{n}'
  if k not in f:out[n]='MISSING';continue
  g=f[k];t=g['timestamps'][:];out[n]={'shape':list(g['data'].shape),'timestamps':t.tolist(),'unit':string(g['timestamps'].attrs.get('unit','')), 'declared_value_unit':string(g['data'].attrs.get('unit',''))}
 return json.dumps(out,sort_keys=True)
def record(f,m,s):
 y=condition(f)
 if y is None:return None,'UNKNOWN_CONDITION'
 subj=string(f['general/subject/subject_id'][()]);expected=s['path'].split('/')[0][4:]
 if subj!=expected:return None,'SUBJECT_ID_MISMATCH'
 # qualification of future response retrospective; target not used in feature extraction.
 phases={}
 for n in PHASES:
  v,k=phase(f,n)
  if v is None:return None,n+':'+k
  phases[n]=v
 dd={n:desc(phases[n]) for n in PHASES}
 if any(x['log_power'] is None for x in dd.values()):return None,'POWER_NOT_POSITIVE'
 ref=dd['Baseline']['log_power'];target=dd['30 Min']['log_power']-ref;direct={'condition':y}
 for n in PHASES[:-1]:
  for k,v in dd[n].items():direct[f'{n}/{k}']=v
 for n in ('Stim','0 Min'):
  for k,v in dd[n].items():
   b=dd['Baseline'][k];direct[f'delta/{n}/{k}']=v-b if v is not None and b is not None else None
 fs={};family=collections.defaultdict(dict)
 for n in PHASES[:-1]:
  fs[n]={}
  for w in SCALES:
   d=battery(m,phases[n][-w:]);fs[n][str(w)]=d
   for k,v in d.items():
    family[k][f'{n}/{w}/value']=v['value'];family[k][f'{n}/{w}/status']=v['status']
 for n in ('Stim','0 Min'):
  for w in SCALES:
   for k,v in fs[n][str(w)].items():
    b=fs['Baseline'][str(w)][k];family[k][f'delta/{n}/{w}']=v['value']-b['value'] if v['kind']=='numeric' and b['kind']=='numeric' and v['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO') and b['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO') else None
 return {'index':s['index'],'subject':subj,'split':s['split'],'condition':y,'target':target,'persist':dd['0 Min']['log_power']-ref,'stim':dd['Stim']['log_power']-ref,'zero':0.,'direct':direct,'per_estimator':dict(family),'fields':fs},'QUALIFIED'
def features(row,ks):
 return row['direct']|{f'F/{k}/{n}':v for k in ks for n,v in row['per_estimator'][k].items()}
def matrix(a,b,ks):
 a=[features(r,ks) for r in a];b=[features(r,ks) for r in b];X=[];Y=[]
 for k in sorted(a[0]):
  x=[r[k] for r in a];y=[r[k] for r in b]
  if any(isinstance(v,str) for v in x):
   cats=sorted({v for v in x if isinstance(v,str)})
   for c in cats:X.append([v==c for v in x]);Y.append([v==c for v in y])
   X.append([v not in cats for v in x]);Y.append([v not in cats for v in y]);continue
  x=np.array([v if isinstance(v,(int,float)) else np.nan for v in x]);y=np.array([v if isinstance(v,(int,float)) else np.nan for v in y])
  xx=np.isfinite(x);yy=np.isfinite(y);X.append(~xx);Y.append(~yy)
  if not xx.any():continue
  med=np.median(x[xx]);u=np.where(xx,x,med);v=np.where(yy,y,med);sd=u.std()
  if sd<=32*np.spacing(max(abs(u))):continue
  X.append((u-med)/sd);Y.append((v-med)/sd)
 return np.array(X).T,np.array(Y).T
def group_mae(rows,pred):
 by=collections.defaultdict(list)
 for r,v in zip(rows,pred):by[r['subject']].append(abs(v-r['target']))
 return float(np.mean([np.mean(v) for v in by.values()]))
def fit(rows):
 tr=[r for r in rows if r['split']=='TRAIN'];he=[r for r in rows if r['split']=='HELD']
 counts={}
 for key,rr in [('TRAIN',tr),('HELD',he)]:
  gp=collections.defaultdict(set)
  for r in rr:gp[r['subject']].add(r['condition'])
  counts[key]={'donors':len(gp),'sessions':len(rr),'dual_condition_donors':sum(len(v)==2 for v in gp.values()),'conditions':dict(collections.Counter(r['condition'] for r in rr))}
 if counts['TRAIN']['donors']<6 or counts['HELD']['donors']<4 or min(v['dual_condition_donors'] for v in counts.values())<2:return {'status':'NO_GO_SUPPORT','support':counts},None
 weight=np.array([1/sum(x['subject']==r['subject'] for x in tr) for r in tr]);target=np.array([x['target'] for x in tr]);pred={k:[x[k] for x in he] for k in ('zero','persist','stim')};mae={k:group_mae(he,v) for k,v in pred.items()};cols={}
 configs={'BASE':(),'UNION':sum(FAMS.values(),())}|FAMS|{k:(k,) for k in sum(FAMS.values(),())}
 for name,ks in configs.items():
  X,Y=matrix(tr,he,ks);cols[name]=X.shape[1]
  for mn,m in [('Ridge',Ridge(alpha=10)),('ET',ExtraTreesRegressor(n_estimators=128,min_samples_leaf=2,random_state=131,n_jobs=1))]:
   m.fit(X,target,sample_weight=weight);v=m.predict(Y);pred[name+'/'+mn]=v.tolist();mae[name+'/'+mn]=group_mae(he,v)
 best=min(mae[k] for k in ('zero','persist','stim'))
 gate=all(mae['UNION/'+k]<=.9*min(mae['BASE/'+k],best) for k in ('Ridge','ET'))
 return {'status':'DESCRIPTIVE_GROUP_DISJOINT','support':counts,'group_mae':mae,'columns':cols,'gate_primary':bool(gate)},pred
def main():
 p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--core',required=True);p.add_argument('--output',required=True);p.add_argument('--detail',required=True);a=p.parse_args()
 for l in (P/'GEL.sha256').read_text().splitlines():
  h,n=l.split();assert sha((P/Path(n).name).read_bytes())==h
 S=json.loads((P/'selection.json').read_text());D={r['index']:r for r in json.loads((P/'source_digests.json').read_text())};m=loadcore(a.core)
 rows=[];qual=collections.Counter();mapinventory=collections.Counter();fields=collections.Counter();proof=[]
 for s in S['files']:
  i=s['index'];d=D[i];path=Path(a.data)/f'{i:02}.nwb'
  if d['status']!='OK':qual[s['split']+'/DOWNLOAD_FAILED']+=1;continue
  assert path.stat().st_size==d['size'] and sha(path.read_bytes())==d['sha256'];proof.append(i)
  if s['split']=='PILOT':continue
  with h5py.File(path,'r') as f:
   mapinventory[spmap(f)]+=1
   r,k=record(f,m,s);qual[s['split']+'/'+k]+=1
   if r is None:continue
   rows.append(r)
   for ph,ff in r['fields'].items():
    for n,gg in ff.items():
     for k,v in gg.items():fields[f'{s["split"]}|{ph}|{n}|{k}|{v["status"]}']+=1
   print(i,'qualified',flush=True)
 compare,pred=fit(rows)
 # group mean shifts by condition, descriptive and nonrandomized.
 shifts={}
 for split in ('TRAIN','HELD'):
  for cond in (0,1):
   rr=[r for r in rows if r['split']==split and r['condition']==cond];gp=collections.defaultdict(list)
   for r in rr:gp[r['subject']].append(r['target'])
   shifts[f'{split}|{cond}']={'donors':len(gp),'sessions':len(rr),'mean_log_power_ratio':float(np.mean([np.mean(x) for x in gp.values()])) if gp else None}
 out={'scope':'real retrospective murine LSCI, session condition metadata, same modality future phase, no continuous recovery/no causal medical evidence','verified_source_assets':len(proof),'qualification':dict(qual),'maps_qualification_inventory':dict(mapinventory),'batteries':len(rows)*9,'slots':len(rows)*9*29,'field_status':dict(fields),'comparison':compare,'descriptive_target_shifts':shifts}
 Path(a.output).write_text(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+'\n')
 Path(a.detail).write_text(json.dumps({'rows':rows,'predictions':pred},indent=2,sort_keys=True,allow_nan=False)+'\n')
if __name__=='__main__':main()
