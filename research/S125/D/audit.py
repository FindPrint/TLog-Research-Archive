"""Independent arithmetic/support audit of S125-D raw source (local only) and scores."""
import argparse,csv,hashlib,io,json,math,zipfile
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
P=Path(__file__).resolve().parent
def main(data,result,detailed):
    r=json.loads(Path(result).read_text());d=json.loads(Path(detailed).read_text());s=json.loads((P/'source_metadata.json').read_text())
    counts=Counter()
    def ck(x,key):
        assert x,key
        counts[key]+=1
    b=Path(data).read_bytes();ck(hashlib.md5(b).hexdigest()==s['md5'],'source_md5');ck(hashlib.sha256(b).hexdigest()==r['source_sha256'],'source_sha')
    byevent=defaultdict(list)
    for x in d['rows']:byevent[x['seed'],x['index']].append(x)
    refused={(x['seed'],x['index']):x for x in d['refusals']}
    candidate_count=0
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        ck(z.testzip() is None,'source_crc')
        for meta in r['source_files']:
            name=meta['file'];seed=int(name.split('_')[-1].split('.')[0]);buf=z.read(name)
            ck(hashlib.sha256(buf).hexdigest()==meta['sha256'] and len(buf)==meta['bytes'],'file_hash')
            raw=list(csv.DictReader(io.StringIO(buf.decode('utf-8'))))
            ck(len(raw)==meta['rows'],'row_count')
            l=np.array([float(x['load_in']) for x in raw])
            for i in np.flatnonzero(l[1:]!=l[:-1])+1:
                candidate_count+=1;key=seed,int(i)
                ck((key in byevent)!=(key in refused),'event_accounting')
                if key in refused:continue
                rr=byevent[key];ck(sorted(x['h'] for x in rr)==[48,80],'both_horizons')
                ck(all(x['split']==('DEV' if seed<6 else 'HELD') for x in rr),'split')
                ck(float(raw[i]['intervention'])==1,'marker')
                ck(len(set(l[i-16:i]))==len(set(l[i:i+100]))==1,'support')
                t=np.array([float(x['timestamp']) for x in raw[i-16:i+100]]);dt=np.diff(t)
                ck(np.min(dt)>0 and np.max(dt)<=3*np.median(dt),'clock')
                c=[float(x['counter']) for x in raw[i-16:i+100]]
                ck(all(b-a==1 for a,b in zip(c,c[1:])),'counter')
                def series(k,a,b):return [float(x[k]) for x in raw[a:b]]
                for x in rr:
                    h=x['h'];pre=series('pressure_downwind',i-16,i);target=series('pressure_downwind',i+92,i+100)
                    y=math.fsum(target)/8-math.fsum(pre)/16
                    ck(abs(x['truth']-y)<1e-10,'truth')
                    ck(x['target_start_after_prefix']>0,'future_separation')
                    ck(abs(x['classical']['pressure_downwind']['last8_delta']-(math.fsum(series('pressure_downwind',i+h-8,i+h))/8-math.fsum(pre)/16))<1e-10,'persistence')
                    for ch in ('pressure_downwind','pressure_upwind','rpm_in'):
                        f=x['f3'][ch];ck(len(f)==29,'29_fields')
                        for v in f.values():
                            ck(v['status'] in ('AVAILABLE_CATEGORY','AVAILABLE_POINT','AVAILABLE_ZERO','NON_ESTIMABLE','REFUSED_PREFLIGHT'),'known_status')
                            ck(v['temporal_qualification']=='NOT_QUALIFIED_UNDECLARED_ORDER','index_not_physical_clock')
    ck(candidate_count==len(byevent)+len(refused)==90,'all_candidates')
    ck(len(byevent)==r['qualified_events'],'qualified_count')
    byscore=defaultdict(lambda:defaultdict(list))
    for x in d['predictions']:
        ck(x['seed']>=6,'reserved_predictions')
        rr=byevent[x['seed'],x['index']];v=next(z for z in rr if z['h']==x['h'])
        ck(abs(x['truth']-v['truth'])<1e-12,'paired_truth')
        if x['variant']=='PERSIST':ck(x['pred']==v['classical']['pressure_downwind']['last8_delta'],'direct_prediction')
        byscore[x['h'],x['variant'],x['model']][x['seed']].append(x['pred']-x['truth'])
    for x in r['assessments']:
        g=byscore[x['h'],x['variant'],x['model']]
        per=[]
        for seed,err in g.items():
            m=math.fsum(abs(v) for v in err)/len(err)
            ck(abs(x['groups'][str(seed)]['mae']-m)<1e-10,'group_mae');per.append(m)
        ck(abs(math.fsum(per)/len(per)-x['macro_mae'])<1e-10,'macro_mae')
    for g in r['gates']:
        a=next(x for x in r['assessments'] if (x['h'],x['model'],x['variant'])==(g['h'],g['model'],'BASE_ALL'))
        b=next(x for x in r['assessments'] if (x['h'],x['model'],x['variant'])==(g['h'],g['model'],'F3_ALL'))
        wins=sum(b['groups'][k]['mae']<v['mae'] for k,v in a['groups'].items())
        ck(g['wins']==wins,'wins');ck(abs(g['relative_gain']-(1-b['macro_mae']/a['macro_mae']))<1e-12,'gain')
        ck(g['gate']==(len(a['groups'])==4 and all(x['n']>=3 for x in a['groups'].values()) and b['macro_mae']<=.9*a['macro_mae'] and wins>=3),'gate')
    ck(r['joint_gate']==(len(r['gates'])==4 and all(g['gate'] for g in r['gates'])),'joint_gate')
    return {'checks':dict(counts),'assertions':sum(counts.values()),'events':candidate_count,'source_raw_excluded':True,'scope':'independent source, time support and scores arithmetic; no retraining in this audit, model exact replay separately'}
if __name__=='__main__':
    a=argparse.ArgumentParser()
    for k in ('data','result','detailed','output'):a.add_argument('--'+k,required=True)
    p=a.parse_args();Path(p.output).write_text(json.dumps(main(p.data,p.result,p.detailed),indent=2,sort_keys=True)+'\n')
