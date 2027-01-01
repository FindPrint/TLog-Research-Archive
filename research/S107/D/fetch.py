import concurrent.futures as cf, hashlib,json,re,sys,urllib.request, pathlib, time
ROOT=pathlib.Path(__file__).parent; LOC=ROOT/'local'; META=LOC/'meta'; WAV=LOC/'ranges'
BASE='https://physionet-open.s3.amazonaws.com/pulse-transit-time-ppg/1.1.0/'
NAMES=['ecg','pleth_1','pleth_2','pleth_3','pleth_4','pleth_5','pleth_6','lc_1','lc_2','temp_1','temp_2','temp_3','a_x','a_y','a_z','g_x','g_y','g_z']; SEL=[1,4,12,13]
def sha(b):return hashlib.sha256(b).hexdigest()
def get(path,start=None,end=None):
    h={'Range':f'bytes={start}-{end}'} if start is not None else {}
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(BASE+path,headers=h),timeout=25) as r:
                b=r.read(100000 if start is None else end-start+2)
                if start is not None:
                    assert r.status==206 and re.fullmatch(f'bytes {start}-{end}/[0-9]+',r.headers.get('Content-Range','')) and len(b)==end-start+1
                return b
        except Exception as exc:
            if i==2:raise RuntimeError(type(exc).__name__) from None
            time.sleep(i+1)
def head(rec,b):
    lines=b.decode('ascii').splitlines(); a=lines[0].split(); assert a[:3]==[rec,'18','500']
    n=int(a[3]); assert n>=50768
    gains=[]; baselines=[]
    for i,l in enumerate(lines[1:19]):
        f=l.split(); assert f[0]==rec+'.dat' and f[1]=='212' and f[-1]==NAMES[i] and f[3]=='12'
        m=re.fullmatch(r'([^()]+)\((-?\d+)\)/(.+)',f[2]); assert m
        g=float(m[1]); assert 0<g<1e9
        if i in SEL: assert m[3] == ('NU' if i<10 else 'g')
        gains.append(g);baselines.append(int(m[2]))
    assert any(re.search(r'<activity>:\s*'+rec.split('_')[1]+r'\b',l) for l in lines[19:])
    return n,gains,baselines
def split(i):
    ids=sorted(range(1,23),key=lambda i:sha(f's107-d-split:{i}'.encode()))
    return 'DEV' if i in ids[:10] else 'CAL' if i in ids[10:14] else 'HELD'
def meta(rec):
    p=META/(rec+'.hea')
    if not p.exists() or not p.stat().st_size:p.write_bytes(get(rec+'.hea'))
    try:head(rec,p.read_bytes());return (rec,True,sha(p.read_bytes()))
    except Exception:return (rec,False,sha(p.read_bytes()))
def range_one(q):
    rec,t=q; p=WAV/f'{rec}_{t}.bin'
    if not p.exists():
        start=27*500*t;p.write_bytes(get(rec+'.dat',start,start+27*768-1))
    b=p.read_bytes();assert len(b)==20736
    return rec,t,sha(b)
def main():
    MODE=sys.argv[1];META.mkdir(parents=True,exist_ok=True);WAV.mkdir(parents=True,exist_ok=True)
    p=META/'RECORDS'
    if not p.exists():p.write_bytes(get('RECORDS'))
    records=p.read_text().split();assert len(records)==66 and set(records)=={f's{i}_{a}' for i in range(1,23) for a in ('sit','walk','run')}
    if MODE=='meta':
        with cf.ThreadPoolExecutor(max_workers=10) as ex: rr=list(ex.map(meta,records))
        q={'records':len(records),'headers_qualified':sum(r[1] for r in rr),'splits':{},'header_merkle_sha256':sha(''.join(sorted(r[2] for r in rr)).encode()),'records_sha256':sha(p.read_bytes())}
        for s in ['DEV','CAL','HELD']:
            r=[x for x in rr if split(int(x[0][1:x[0].index('_')]))==s]
            q['splits'][s]={'records':len(r),'headers_qualified':sum(x[1] for x in r),'complete_subjects':sum(all(x[1] for x in r if x[0].startswith(f's{i}_')) for i in range(1,23) if split(i)==s)}
        (ROOT/'qualification.json').write_text(json.dumps(q,sort_keys=True,indent=2)+'\n')
        (LOC/'qualified.json').write_text(json.dumps([r[0] for r in rr if r[1]]))
        print(q,flush=True)
    elif MODE=='preheld' or MODE=='held':
        q=json.loads((LOC/'qualified.json').read_text());ls=[(r,t) for r in q if (split(int(r[1:r.index('_')]))=='HELD')==(MODE=='held') for t in [20,60,100]]
        out=[]
        with cf.ThreadPoolExecutor(max_workers=12) as ex:
            for x in ex.map(range_one,ls):out.append(x); print(len(out),'/',len(ls),flush=True) if len(out)%30==0 else None
        (LOC/f'ranges_{MODE}.json').write_text(json.dumps(out))
        print('range bytes',len(out)*20736,'sealed',sha(json.dumps(out).encode()),flush=True)
    else:raise ValueError(MODE)
if __name__=='__main__':main()
