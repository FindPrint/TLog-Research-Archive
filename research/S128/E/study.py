"""Retrospective same-visit equal-scalar case study, no external confirmation."""
import argparse,hashlib,json,sys,importlib.util,collections
from pathlib import Path
import numpy as np
import pandas as pd
import rdata
P=Path(__file__).parent
def sha(b):return hashlib.sha256(b).hexdigest()
def load(data,core):
 for l in (P/'GEL.sha256').read_text().splitlines():
  h,p=l.split();assert sha((P/Path(p).name).read_bytes())==h
 assert sha(Path(core).read_bytes())==(P/'CORE.sha256').read_text().split()[0]
 spec=importlib.util.spec_from_file_location('s128e_core',core);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
 meta=json.loads((P/'source_metadata.json').read_text());out={}
 for f in meta['files']:
  p=Path(data)/Path(f['path']).name;b=p.read_bytes();assert len(b)==f['size'] and hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==f['sha']
  out[p.name]={'bytes':len(b),'sha256':sha(b)}
 t,s,e=[rdata.read_rda(Path(data)/(name+'.RData'))[name] for name in ('ts_data','flame_data','bloom_fert_dates')]
 return t,s,e,m,out
def longest(a):
 best=now=0
 for z in a:
  now=now+1 if z else 0;best=max(best,now)
 return best
def temporal(g,day,n):
 z=g[(g.DOY>=day-n)&(g.DOY<day)].sort_values('DOY')
 if len(z)!=n or not np.array_equal(z.DOY.to_numpy(dtype=float),np.arange(day-n,day)) or not np.all(np.isfinite(z.BGA_HYLB)):return None
 return z.BGA_HYLB.to_numpy(dtype=float)
def spatial(g,n):
 cols=['date_time','latitude','longitude','BGApc_ugL_tau']; z=g.loc[np.isfinite(g[cols]).all(axis=1),cols].sort_values('date_time',kind='stable')
 if len(z)<n or z.date_time.duplicated().any():return None
 a=z.iloc[np.linspace(0,len(z)-1,n).astype(int)].to_numpy(dtype=float)
 # local equirectangular coordinates; distances for neighbor rank, not geographic reconstruction.
 c=a[:,1:3].copy();c[:,1]*=np.cos(np.deg2rad(c[:,0].mean()))
 if len(np.unique(c,axis=0))!=n:return None
 return a[:,3],c,a[:,0]
def td(x):
 z=x-x.mean();i=np.arange(len(x))-(len(x)-1)/2
 return {'T_SD':float(x.std(ddof=1)),'T_MEAN':float(x.mean()),'T_ABS_SLOPE':float(abs(z@i/(i@i))), 'T_LAG1':float(np.corrcoef(x[1:],x[:-1])[0,1]) if x[1:].std()>0 and x[:-1].std()>0 else None}
def sd(x,c):
 z=x-x.mean();d=((c[:,None,:]-c[None,:,:])**2).sum(2);np.fill_diagonal(d,np.inf)
 j=np.argsort(d,axis=1,kind='stable')[:,:4]
 return {'S_SD':float(x.std(ddof=1)),'S_MEAN':float(x.mean()),'S_MORAN4':float(np.sum(z[:,None]*z[j])/(4*np.sum(z*z))) if np.sum(z*z)>0 else None}
def rank(x,ref):
 return float((sum(y<x for y in ref)+.5*sum(y==x for y in ref))/len(ref))
def fit(rows):
 cal=[r for r in rows if r['year']==2018];test=[r for r in rows if r['year']==2019]
 if not cal or not test:return {'status':'NO_COMMON_SUPPORT'}
 refT=[r['td16']['T_SD'] for r in cal];refS=[r['sd16']['S_SD'] for r in cal]
 vals=lambda r:r['td32']|r['sd32']|{'MIX_SD_MAX_RANK':max(rank(r['td16']['T_SD'],refT),rank(r['sd16']['S_SD'],refS))}
 for r in rows:r['values']=vals(r)
 names=sorted(cal[0]['values']);out={}
 for name in names:
  c=[r['values'][name] for r in cal]
  if any(x is None for x in c):out[name]={'status':'cal_missing'};continue
  cut=max(c);out[name]={'threshold':cut,'cal_n':len(c),'cal_alerts':sum(x>cut for x in c),'cases':{}}
  for l,event,fert in [('R',201,161),('L',180,None)]:
   z=[r for r in test if r['lake']==l and r['day']<event and (fert is None or r['day']>=fert) and r['values'][name] is not None]
   hits=[r['day'] for r in z if r['values'][name]>cut];f=min(hits) if hits else None
   out[name]['cases'][l]={'scope':'fertilized_case' if l=='R' else 'secondary_nonfertilized_bloom_declared_not_negative','n':len(z),'alerts':len(hits),'first_alert_day':f,'lead_days':event-f if f else None}
 return {'status':'DESCRIPTIVE_CASE_ONLY','methods':out,'external_negative_held_groups':0,'external_false_alert_rate':None}
def battery(x,m):
 f=m.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=1.,clock_provenance='published DOY daily; no intraday or independent instrument-clock calibration')['fields']
 assert len(f)==29
 return {k:{'status':v['status'],'value':None if v['value'] is None else str(v['value']) if v['kind']=='categorical' else float(v['value'])} for k,v in f.items()}
def main():
 p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--core',required=True);p.add_argument('--output',required=True);p.add_argument('--detail',required=True);a=p.parse_args()
 t,s,e,m,proof=load(a.data,a.core);inv={};visits={};rows=[];fd=[];counts=collections.Counter()
 events={}
 for _,r in e.iterrows():events[f"{r.Lake}|{int(r.Year)}"]={k:None if pd.isna(r[k]) else int(r[k]) for k in ('fertStartDOY','fertEndDOY','bloomStartDOY')}
 for (l,y),g in t.groupby(['Lake','Year']):
  g=g.sort_values('DOY');k=f'{l}|{int(y)}'
  finite=np.isfinite(g.BGA_HYLB.to_numpy(float));diff=g.DOY.diff().dropna().to_numpy(float)
  inv[k]={'n':len(g),'unique_days':g.DOY.nunique(),'daily_clock':bool(np.all(diff==1)),'BGA_finite':int(finite.sum()),'longest_finite_BGA_run_days':longest(finite),'Manual_Chl_finite':int(g.Manual_Chl.notna().sum())}
  q=events.get(k,{})
  if l in ('L','R') and y in (2018,2019):
   th={'R':14.,'L':11.2}[l];cut=g[g.Manual_Chl>th]
   inv[k]['independent_chl_threshold_context_Wilkinson2018']=th
   inv[k]['first_manual_chl_above_threshold_DOY']=int(cut.DOY.min()) if len(cut) else None
   inv[k]['author_event_matches_chl_threshold']=bool(len(cut) and int(cut.DOY.min())==q.get('bloomStartDOY'))
 for (l,y,day),g in s.groupby(['Lake','Year','DOY']):
  y=int(y);day=int(day);k=f'{l}|{y}';h=visits.setdefault(k,collections.Counter());h['visits']+=1;h['source_points']+=len(g)
  tt=t[(t.Lake==l)&(t.Year==y)];x=temporal(tt,day,32);xx=temporal(tt,day,16);x64=temporal(tt,day,64)
  a32=spatial(g,32);a16=spatial(g,16)
  h['temporal32']+=x is not None;h['spatial32']+=a32 is not None;h['temporal64']+=x64 is not None
  if x is None or xx is None or a32 is None or a16 is None:continue
  h['common']+=1
  # No future; every row references strictly earlier daily measurements and same-day spatial visit.
  row={'lake':str(l),'year':y,'day':day,'td32':td(x),'td16':td(xx),'sd32':sd(*a32[:2]),'sd16':sd(*a16[:2]),'scalar_costs':[32,32,32],'temporal_bounds':[day-32,day-1],'space_visit_day':day,'spatial32_unique_timestamps':len(np.unique(a32[2]))}
  rows.append(row)
  # Calibration and pre-event test only; no post-bloom F3.
  if y==2018 or (y==2019 and day<({'L':180,'R':201}[l])):
   for n,z in [(32,x),(64,x64)]:
    if z is None:continue
    F=battery(z,m);fd.append({'lake':str(l),'year':y,'day':day,'n':n,'fields':F})
    for name,v in F.items():counts[f'{l}|{y}|{n}|{name}|{v["status"]}']+=1
 cases=fit(rows)
 out={'source_files':proof,'n_time_rows':len(t),'n_spatial_rows':len(s),'inventory_time':inv,'inventory_spatial':{k:dict(v) for k,v in visits.items()},'events_author_metadata':events,'case_study':cases,'f3_calls':len(fd),'f3_slots':len(fd)*29,'f3_status_counts':dict(counts),'core_sha256':sha(Path(a.core).read_bytes()),'scope':'NO_GO independent external cohort; one fertilizer event plus nonfertilized declared bloom not valid negative; no raw data or per-visit profiles archived; case-level aggregations only'}
 Path(a.output).write_text(json.dumps(out,indent=2,sort_keys=True,allow_nan=False)+'\n')
 Path(a.detail).write_text(json.dumps({'rows':rows,'f3_rows':fd},indent=2,sort_keys=True,allow_nan=False)+'\n')
if __name__=='__main__':main()
