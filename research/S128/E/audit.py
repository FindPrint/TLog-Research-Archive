"""Independent verification of pinned source, support, temporal/spatial descriptive scores."""
import argparse,json,hashlib,collections,math
from pathlib import Path
import numpy as np,pandas as pd,rdata
p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--result',required=True);p.add_argument('--detail',required=True);p.add_argument('--output',required=True);a=p.parse_args()
D=Path(a.data);R=json.loads(Path(a.result).read_text());Q=json.loads(Path(a.detail).read_text());C=collections.Counter()
def ck(b,k):assert b,k;C[k]+=1
def near(x,y):return abs(x-y)<=1e-10*max(1,abs(x),abs(y))
def load(n):return rdata.read_rda(D/(n+'.RData'))[n]
t,s,e=map(load,['ts_data','flame_data','bloom_fert_dates'])
for k,v in R['source_files'].items():
 b=(D/k).read_bytes();ck(len(b)==v['bytes'] and hashlib.sha256(b).hexdigest()==v['sha256'],'source_sha')
ck(len(t)==R['n_time_rows'] and len(s)==R['n_spatial_rows'],'source_rows')
for u,v in zip(pd.to_datetime(s.date_time,unit='s',utc=True).dt.dayofyear,s.DOY):ck(u==v,'UTC_DOY')
reasons=collections.defaultdict(collections.Counter)
detail={(r['lake'],r['year'],r['day']):r for r in Q['rows']}
common=set()
td={(str(l),int(y)):{int(z.DOY):float(z.BGA_HYLB) for z in g.itertuples()} for (l,y),g in t.groupby(['Lake','Year'])}
for (l,y,d),g in s.groupby(['Lake','Year','DOY']):
 l=str(l);y=int(y);d=int(d);k=f'{l}|{y}'
 q=sorted((float(z.date_time),float(z.latitude),float(z.longitude),float(z.BGApc_ugL_tau)) for z in g.itertuples() if all(math.isfinite(float(v)) for v in (z.date_time,z.latitude,z.longitude,z.BGApc_ugL_tau)))
 if len(q)<32:reasons[k]['insufficient_finite']+=1;continue
 if len({z[0] for z in q})!=len(q):reasons[k]['duplicate_timestamp']+=1;continue
 pick=lambda n:[q[i*(len(q)-1)//(n-1)] for i in range(n)]
 P=pick(32)
 if len({z[1:3] for z in P})!=32:reasons[k]['duplicate_positions']+=1;continue
 reasons[k]['spatial_ok']+=1
 hist=[td[(l,y)].get(i,math.nan) for i in range(d-32,d)]
 if not all(math.isfinite(v) for v in hist):continue
 P16=pick(16)
 if len({z[1:3] for z in P16})!=16:reasons[k]['duplicate_positions16']+=1;continue
 common.add((l,y,d));r=detail[(l,y,d)];ck(r['scalar_costs']==[32]*3 and r['temporal_bounds']==[d-32,d-1],'budget_and_causality')
 for n,arr in [(32,hist),(16,hist[-16:])]:
  b=r[f'td{n}'];mean=math.fsum(arr)/n;sd=math.sqrt(math.fsum((v-mean)**2 for v in arr)/(n-1));ck(near(mean,b['T_MEAN']) and near(sd,b['T_SD']),'T_stats')
 for n,Pn in [(32,P),(16,P16)]:
  b=r[f'sd{n}'];arr=[z[3] for z in Pn];mean=math.fsum(arr)/n;sd=math.sqrt(math.fsum((v-mean)**2 for v in arr)/(n-1));ck(near(mean,b['S_MEAN']) and near(sd,b['S_SD']),'S_stats')
ck(common==set(detail),'support_common')
cal=[r for r in Q['rows'] if r['year']==2018];ck(len(cal)==4,'cal_4')
def rank(x,ref):return (sum(z<x for z in ref)+sum(z==x for z in ref)/2)/len(ref)
T=[r['td16']['T_SD'] for r in cal];S=[r['sd16']['S_SD'] for r in cal]
for r in Q['rows']:
 ck(near(max(rank(r['td16']['T_SD'],T),rank(r['sd16']['S_SD'],S)),r['values']['MIX_SD_MAX_RANK']),'rank')
for k,v in R['case_study']['methods'].items():
 cut=max(r['values'][k] for r in cal);ck(cut==v['threshold'] and v['cal_alerts']==0,'threshold')
 for l,ev,ft in [('R',201,161),('L',180,0)]:
  q=[r for r in Q['rows'] if r['year']==2019 and r['lake']==l and ft<=r['day']<ev and r['values'][k] is not None]
  h=[r['day'] for r in q if r['values'][k]>cut];u=v['cases'][l]
  ck(len(q)==u['n'] and len(h)==u['alerts'] and (min(h) if h else None)==u['first_alert_day'],'case_counts')
for l,yr,event in [('R',2019,201),('L',2019,180)]:
 g=e[(e.Lake==l)&(e.Year==yr)];ck(int(g.iloc[0].bloomStartDOY)==event,'event_metadata')
 h=t[(t.Lake==l)&(t.Year==yr)&(t.Manual_Chl>({'R':14,'L':11.2}[l]))]
 ck((int(h.DOY.min()) if len(h) else None)==(201 if l=='R' else None),'independent_chl_check')
counts=collections.Counter()
for r in Q['f3_rows']:
 ck(len(r['fields'])==29,'battery_fields')
 ck(r['year']==2018 or r['day']<{'L':180,'R':201}[r['lake']],'battery_no_post_bloom')
 for k,v in r['fields'].items():counts[f"{r['lake']}|{r['year']}|{r['n']}|{k}|{v['status']}"]+=1
ck(dict(counts)==R['f3_status_counts'] and len(Q['f3_rows'])*29==R['f3_slots'],'battery_counts')
ck(R['case_study']['external_false_alert_rate'] is None and R['case_study']['external_negative_held_groups']==0,'no_false_external')
Path(a.output).write_text(json.dumps({'assertions':sum(C.values()),'checks':dict(C),'spatial_qualification':{k:dict(v) for k,v in reasons.items()},'scope':'source/date consistency, support and score reconstruction, no independent causal evidence'},indent=2,sort_keys=True)+'\n')
