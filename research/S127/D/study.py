"""S127-D retrospective forced/fixed lab pressure discrimination, no engineering control advice."""
import argparse,csv,hashlib,json,math,sys,importlib.util
from pathlib import Path
from collections import defaultdict,Counter
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
P=Path(__file__).resolve().parent
LABELS=('forced','fixed');SCALES=(128,256,512)
def sha(b):return hashlib.sha256(b).hexdigest()
def check():
 b=(P/'protocol.json').read_bytes();assert sha(b)==(P/'protocol.sha256').read_text().split()[0]
 p=json.loads(b);s=(P/'source_metadata.json').read_bytes();assert sha(s)==p['source_metadata_sha256'];return p,json.loads(s)
def loadcore(path,p):
 assert sha(Path(path).read_bytes())==p['core_sha256']
 spec=importlib.util.spec_from_file_location('s127d_core',path);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);return m
def source(data,s):
 out={};proof={}
 for f in s['files']:
  path=Path(data)/Path(f['path']).name;b=path.read_bytes();assert len(b)==f['size'] and hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==f['sha']
  proof[path.name]={'sha256':sha(b),'bytes':len(b)}
  if path.name=='df_properties.csv':continue
  label='forced' if path.name=='df_transitions.csv' else 'fixed';rr=defaultdict(list)
  for row in csv.DictReader(b.decode().splitlines()):
   rr[int(row['tsid'])].append((float(row['Time (s)']),float(row['Pressure (kPa)']),float(row['transition time (s)' if label=='forced' else 'Voltage (V)'])))
  out[label]={i:np.array(x) for i,x in rr.items()}
 return out,proof
def support(x,label):
 if not np.all(np.isfinite(x)):return None,'nonfinite'
 if not np.all(abs(np.diff(x[:,0])-.0005)<=1e-8):return None,'nonuniform_clock'
 if len(set(x[:,2]))!=1:return None,'nonconstant_declared_label_control'
 if label=='forced':
  z=x[x[:,0]<=x[0,2]-.25]
  if len(z)<2400:return None,'insufficient_pre_guard'
  z=z[-2400:]
 else:
  if len(x)<2400:return None,'insufficient_fixed'
  start=(len(x)-2400)//2;z=x[start:start+2400]
 return z,'qualified'
def ac(a):
 x,y=a[:-1],a[1:]
 return float(np.corrcoef(x,y)[0,1]) if x.std()>0 and y.std()>0 else None
def rate(x):
 return -math.log(x) if x is not None and 0<x<1 else None
def direct(x):
 z=x-x.mean();lag1=ac(z);lag2=float(np.corrcoef(z[:-2],z[2:])[0,1]) if z[:-2].std()>0 and z[2:].std()>0 else None
 A=np.stack([z[1:-1],z[:-2]],axis=1);rho=None
 if np.linalg.matrix_rank(A)==2:
  c=np.linalg.lstsq(A,z[2:],rcond=None)[0];rho=float(max(abs(np.roots([1.,-c[0],-c[1]]))))
 spec=np.abs(np.fft.rfft(z))**2;tot=spec[1:].sum();k=int(np.argmax(spec[1:])+1)
 i=np.arange(len(x))-(len(x)-1)/2
 return {'mean':float(x.mean()),'sd':float(x.std(ddof=1)),'lag1':lag1,'lag2':lag2,'ar1_rate':rate(abs(lag1) if lag1 is not None else None),'ar2_rate':rate(rho),'spectral_peak_index_frequency':k/len(x) if tot else None,'peak_ratio':float(spec[k]/tot) if tot else None,'amplitude_lag1':ac(abs(z)),'median_abs_diff':float(np.median(abs(np.diff(x)))),'slope':float(np.dot(i,z)/np.dot(i,i))}
def fields(x,m):
 f=m.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=.0005,clock_provenance='published source processed 2kHz, no independent metrology')['fields'];assert len(f)==29
 return {k:{'value':None if v['value'] is None else str(v['value']) if v['kind']=='categorical' else float(v['value']),'status':v['status'],'kind':v['kind']} for k,v in f.items()}
def events(data,p,m):
 rows=[];refusals=[]
 for label in LABELS:
  for split,ids in p['splits'][label].items():
   for i in ids:
    x=data[label][i];z,status=support(x,label)
    if z is None:refusals.append({'label':label,'split':split,'i':i,'reason':status});continue
    views={};direct_delta={};fdelta={}
    for n in SCALES:
     a=z[:512,1][-n:];b=z[-512:,1][-n:]
     aa,bb=direct(a),direct(b);af,bf=fields(a,m),fields(b,m)
     views[str(n)]={'EARLY':{'direct':aa,'fields':af},'LATE':{'direct':bb,'fields':bf}}
     for k in aa:direct_delta[f'{n}/{k}']=bb[k]-aa[k] if aa[k] is not None and bb[k] is not None else None
     for k in af:
      f0,f1=af[k],bf[k];fdelta[f'{n}/{k}']=f1['value']-f0['value'] if all(v['kind']=='numeric' and v['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO') for v in (f0,f1)) else None
    rows.append({'label':label,'split':split,'i':i,'start':float(z[0,0]),'end':float(z[-1,0]),'control':float(z[0,2]),'views':views,'direct_delta':direct_delta,'fdelta':fdelta})
 return rows,refusals
def feat(r,plus):
 d={'D/'+k:v for k,v in r['direct_delta'].items()}
 if plus:d.update({'F/'+k:v for k,v in r['fdelta'].items()})
 for n,v in r['views'].items():
  for side,b in v.items():
   for k,w in b['direct'].items():d[f'D/{n}/{side}/{k}']=w
   if plus:
    for k,w in b['fields'].items():
     d[f'F/{n}/{side}/{k}']=w['value'];d[f'category/{n}/{side}/{k}/status']=w['status']
 return d
def matrix(a,b):
 X=[];Y=[]
 for k in sorted(a[0]):
  v=[x[k] for x in a];w=[x[k] for x in b]
  if k.startswith('category/') or (k.endswith('SpectralRegime') and '/EARLY/' in k) or (k.endswith('SpectralRegime') and '/LATE/' in k):
   cats=sorted({x for x in v if x is not None})
   for q in cats:
    X.append([x==q for x in v]);Y.append([x==q for x in w])
   X.append([x is None or x not in cats for x in v]);Y.append([x is None or x not in cats for x in w]);continue
  a0=np.array([float(x) if isinstance(x,(int,float)) else np.nan for x in v]);b0=np.array([float(x) if isinstance(x,(int,float)) else np.nan for x in w]);ok=np.isfinite(a0);ok1=np.isfinite(b0)
  X.append(~ok);Y.append(~ok1)
  if not ok.any():continue
  med=float(np.median(a0[ok]));u=np.where(ok,a0,med);t=np.where(ok1,b0,med);std=u.std();floor=32*np.spacing(max(abs(u)))
  if std<=floor:continue
  X.append((u-med)/std);Y.append((t-med)/std)
 return np.array(X).T,np.array(Y).T
def fit(rows):
 train=[x for x in rows if x['split']=='TRAIN'];held=[x for x in rows if x['split']=='HELD']
 yy=np.array([x['label']=='forced' for x in train],int);y=np.array([x['label']=='forced' for x in held],int);out={};pred={}
 if set(yy)!={0,1} or len(y)==0:return out,pred
 for plus,mode in [(False,'BASE'),(True,'UNION')]:
  X,Y=matrix([feat(x,plus) for x in train],[feat(x,plus) for x in held])
  out[mode]={};pred[mode]={}
  for k,model in [('LR',LogisticRegression(C=.2,max_iter=2000,random_state=127)),('ET',ExtraTreesClassifier(n_estimators=128,min_samples_leaf=2,random_state=127,n_jobs=1))]:
   model.fit(X,yy);v=model.predict_proba(Y)[:,1];loss=(v-y)**2
   out[mode][k]={'brier':float(loss.mean()),'accuracy':float(np.mean((v>=.5)==y)),'per_class_brier':{lab:float(loss[y==(lab=='forced')].mean()) for lab in LABELS},'columns':X.shape[1]}
   pred[mode][k]=v.tolist()
 return out,pred
def catalogue(rows,use):
 def features(x):return {'D/'+k:v for k,v in x['direct_delta'].items()}|({'F/'+k:v for k,v in x['fdelta'].items()} if use else {})
 train=[x for x in rows if x['split']=='TRAIN'];cal=[x for x in rows if x['split']=='CAL'];held=[x for x in rows if x['split']=='HELD']
 tr=[features(x) for x in train];fields=[];span=[]
 for k in sorted(tr[0]):
  a=[x[k] for x in tr]
  if any(x is None for x in a):continue
  s=max(a)-min(a)
  if s<=32*np.spacing(max(abs(x) for x in a)):continue
  fields.append(k);span.append(s)
 width=np.array(span);M=np.array([[x[k] for k in fields] for x in tr]);lab=np.array([x['label'] for x in train]);bands={};radius={}
 for k in LABELS:
  z=M[lab==k];lo=z.min(0);hi=z.max(0)
  vals=[]
  for q in cal:
   if q['label']!=k:continue
   x=[features(q)[i] for i in fields];vals.append(None if any(v is None for v in x) else float(np.max(np.maximum.reduce([lo-np.array(x),np.array(x)-hi,np.zeros(len(lo))])/width)))
  rank=math.ceil((len(vals)+1)*.8);ordered=sorted(vals,key=lambda v:(v is None,v or 0))
  q=ordered[rank-1] if rank<=len(vals) else None
  radius[k]={'CAL_groups':len(vals),'rank':rank,'finite':q is not None,'q':q,'finite_scores':sum(x is not None for x in vals)}
  bands[k]=None if q is None else (lo-q*width,hi+q*width)
 preds=[]
 for x in held:
  rr=[];y=np.array([features(x)[k] if features(x)[k] is not None else np.nan for k in fields])
  complete=np.isfinite(y)
  for f in (0.,.01,.1):
   poss=[];rob=[];unknown=[]
   for k,b in bands.items():
    if b is None:poss.append(k);unknown.append(k);continue
    lo,hi=b;r=f*width
    if np.any((y[complete]+r[complete]<lo[complete])|(y[complete]-r[complete]>hi[complete])):continue
    poss.append(k)
    if not complete.all():unknown.append(k)
    elif np.all(y-r>=lo) and np.all(y+r<=hi):rob.append(k)
   rr.append({'radius':f,'possible':poss,'robust':rob,'unknown':unknown})
  preds.append({'label':x['label'],'i':x['i'],'radii':rr})
 stats=[]
 for i,f in enumerate((0.,.01,.1)):
  a=[x['radii'][i] for x in preds];n=len(a)
  stats.append({'radius':f,'n':n,'true_possible':sum(x['label'] in z['possible'] for x,z in zip(preds,a)),'true_robust':sum(x['label'] in z['robust'] for x,z in zip(preds,a)),'singleton_correct':sum(z['possible']==[x['label']] for x,z in zip(preds,a)),'singleton_wrong':sum(len(z['possible'])==1 and z['possible']!=[x['label']] for x,z in zip(preds,a)),'unknown_support':sum(bool(z['unknown']) for z in a),'empty':sum(not z['possible'] for z in a),'ambiguous':sum(len(z['possible'])>1 for z in a)})
 return {'coordinates':fields,'calibration':radius,'statistics':stats},preds
def dump(p,x):Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def main():
 a=argparse.ArgumentParser()
 for k in ('data','core','output','detail'):a.add_argument('--'+k,required=True)
 o=a.parse_args();p,s=check();src,proof=source(o.data,s);r,ref=events(src,p,loadcore(o.core,p))
 models,pred=fit(r);cat={};cp={}
 for use,tag in [(False,'BASE'),(True,'UNION')]:cat[tag],cp[tag]=catalogue(r,use)
 gate=all(models['UNION'][m]['brier']<=.9*models['BASE'][m]['brier'] for m in ('LR','ET')) and cat['UNION']['statistics'][0]['true_possible']>=.8*cat['UNION']['statistics'][0]['n'] and cat['UNION']['statistics'][0]['singleton_correct']>=cat['BASE']['statistics'][0]['singleton_correct']
 counts=Counter(v['status'] for x in r for block in x['views'].values() for side in block.values() for v in side['fields'].values())
 c=Counter(x['split']+'/'+x['label'] for x in r)
 desc={}
 for label in LABELS:
  for split in ('TRAIN','CAL','HELD'):
   rr=[x for x in r if x['label']==label and x['split']==split]
   desc[split+'/'+label]={k:float(np.mean([x['direct_delta'][k] for x in rr if x['direct_delta'][k] is not None])) for k in ('512/sd','512/lag1','512/amplitude_lag1') if any(x['direct_delta'][k] is not None for x in rr)}
 dump(o.output,{'source':proof,'groups_qualified':len(r),'groups_by_split':dict(c),'refusal_reasons':dict(Counter(x['reason'] for x in ref)),'batteries':len(r)*6,'field_slots':len(r)*6*29,'field_status_counts':dict(counts),'model_scores':models,'catalogue':cat,'descriptive_CSD':desc,'joint_gate':bool(gate)})
 dump(o.detail,{'rows':r,'refusals':ref,'model_predictions':pred,'catalogue_predictions':cp})
if __name__=='__main__':main()
