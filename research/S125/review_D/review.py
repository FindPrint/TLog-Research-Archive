"""Independent second audit of derived result and metadata; no source waveform read."""
import json,math,hashlib
from pathlib import Path
from collections import Counter,defaultdict
BASE=Path(__file__).resolve().parents[3]/'s125/D'
def main():
 checks=0
 def ck(v):
    nonlocal checks
    assert v
    checks+=1
 d=json.loads((BASE/'private/results.json').read_text());detail=json.loads((BASE/'private/detailed.json').read_text())
 p=json.loads((BASE/'public/protocol.json').read_text());sm=json.loads((BASE/'public/source_metadata.json').read_text())
 ck(hashlib.sha256((BASE/'public/protocol.json').read_bytes()).hexdigest()==(BASE/'public/protocol.sha256').read_text().split()[0])
 ck(hashlib.sha256((BASE/'public/source_metadata.json').read_bytes()).hexdigest()==p['source_metadata_sha256'])
 for n,h in sm['metadata_hashes'].items():ck(hashlib.sha256((BASE/'private'/n).read_bytes()).hexdigest()==h)
 rows=detail['rows'];pairs=defaultdict(dict);status=defaultdict(Counter);records=defaultdict(set);fields=None
 for r in rows:
    key=(r['seed'],r['index']);ck(r['h'] not in pairs[key]);pairs[key][r['h']]=r
    ck(r['split']==('DEV' if r['seed']<6 else 'HELD'));ck(r['target_start_after_prefix']>0);ck(r['median_dt']>0)
    records[r['split']].add(r['seed'])
    for ch,f in r['f3'].items():
      ck(len(f)==29)
      if fields is None:fields=set(f)
      ck(set(f)==fields)
      for k,v in f.items():
        status[(r['split'],r['h'],ch,k)][v['status']]+=1
        ck(v['value'] is None or type(v['value']) in (str,float,int));ck('temporal_qualification' in v)
    ck(set(r['f3'])==set(p['channels']))
 for key,pair in pairs.items():
    ck(set(pair)=={48,80});a,b=pair[48],pair[80]
    ck(a['truth']==b['truth']);ck(a['load_new']!=a['load_old']);ck(a['prefix_span']<b['prefix_span'])
 ck(records['DEV']==set(range(6)));ck(records['HELD']==set(range(6,10)));ck(len(pairs)==d['qualified_events']==89)
 for (split,h,ch,k),v in status.items():ck(dict(v)==d['field_availability'][f'{split}/{h}/{ch}'][k])
 rr=defaultdict(list);seen=set()
 for r in detail['predictions']:
    key=(r['seed'],r['index'],r['h'],r['variant'],r['model']);ck(key not in seen);seen.add(key)
    ck(r['seed'] in records['HELD'])
    z=pairs[(r['seed'],r['index'])][r['h']];ck(z['truth']==r['truth'])
    if r['variant']=='PERSIST':
        ck(r['pred']==z['classical']['pressure_downwind']['last8_delta'])
    rr[(r['h'],r['variant'],r['model'],r['seed'])].append(r['truth']-r['pred'])
 results={}
 for g in d['assessments']:
    vals=[]
    for s,b in g['groups'].items():
      err=rr[(g['h'],g['variant'],g['model'],int(s))]
      mae=math.fsum(map(abs,err))/len(err);rmse=math.sqrt(math.fsum(e*e for e in err)/len(err))
      ck(len(err)==b['n']);ck(math.isclose(mae,b['mae'],rel_tol=1e-14));ck(math.isclose(rmse,b['rmse'],rel_tol=1e-14));vals.append(mae)
    ck(math.isclose(math.fsum(vals)/len(vals),g['macro_mae'],rel_tol=1e-14))
    results[(g['h'],g['variant'],g['model'])]=g
 for h in (48,80):
    persist=results[(h,'PERSIST','direct')]['macro_mae']
    ck(all(persist<r['macro_mae'] for k,r in results.items() if k[0]==h and k[1]!='PERSIST'))
 for g in d['gates']:
    a,b=[results[(g['h'],v,g['model'])] for v in ('BASE_ALL','F3_ALL')]
    gain=1-b['macro_mae']/a['macro_mae']
    wins=sum(b['groups'][k]['mae']<a['groups'][k]['mae'] for k in a['groups'])
    ck(math.isclose(gain,g['relative_gain'],abs_tol=1e-14));ck(wins==g['wins']);ck((gain>=.1 and wins>=3)==g['gate'])
 ck(sum(x['gate'] for x in d['gates'])==1 and not d['joint_gate'])
 return {'assertions':checks,'events':len(pairs),'measurements':len(rows)*3,'fields':len(rows)*3*len(fields),'predictions':len(seen),'dev_recordings':len(records['DEV']),'held_recordings':len(records['HELD']),'joint_gate':False,'source_waveform_read':False,'scope':'derived ledger independent arithmetic and metadata; not model refit or source raw replay'}
if __name__=='__main__':print(json.dumps(main(),sort_keys=True,indent=2))
