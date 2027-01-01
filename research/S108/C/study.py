"""S108-C controlled synthetic paired mechanisms, immutable V3.4.6."""
import os
os.environ.update(OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1")
import argparse, gzip, hashlib, json, math, sys, warnings
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.stats import binomtest
HERE=Path(__file__).resolve().parent
P=json.loads((HERE/'protocol.json').read_text())
CORE=Path(os.environ.get('TLOG_V346', HERE/'../../s104/root/deliver/TLog_V3_4_6_Universel_Candidate.py')).resolve()
assert hashlib.sha256(CORE.read_bytes()).hexdigest()==P['core_sha256']
sys.path.insert(0,str(CORE.parent))
import TLog_V3_4_6_Universel_Candidate as core
FIELDS=tuple(core.V25_BATTERY_NAMES)
REG=core.h8_registry()['fields']
assert len(FIELDS)==29 and set(FIELDS)==set(REG)
N=P['n']
def rng(split,m,i,arm):
    return np.random.default_rng(np.random.SeedSequence([P['seed_base'],P['mechanisms'].index(m),int(split=='HELD'),i,arm]))
def make(split,m,i,arm,variant):
    g=rng(split,m,i,arm); t=np.arange(N); phase=g.uniform(0,2*np.pi)
    if m=='C1':
        # Exactly indistinguishable on the observed prefix: an arbitrary future continuation.
        x=np.sin(phase+t*.11)+.05*g.normal(size=N)
    elif m=='C2':
        x=np.sin(phase+t*.11)+.25*np.cos(2*phase+t*.037)
        if variant:x=g.permutation(x)
    elif m=='C3':
        x=np.cos(phase+t*np.sqrt(2))
        if variant:x=(x+np.cos(g.uniform(0,2*np.pi)+t*np.sqrt(3)))/np.sqrt(2)
    elif m=='C4':
        rho=.92 if variant else .2
        e=g.normal(size=N+256); x=np.empty_like(e);x[0]=e[0]
        for j in range(1,len(x)):x[j]=rho*x[j-1]+np.sqrt(1-rho*rho)*e[j]
        x=x[-N:]
    elif m=='C5':
        x=np.cos(phase+t*.13)
        if variant:x=(x+np.cos(g.uniform(0,2*np.pi)+t*.13*np.sqrt(2))+np.cos(g.uniform(0,2*np.pi)+t*.13*np.sqrt(3)))/np.sqrt(3)
    elif m=='C6':
        # integer exact phase arithmetic avoids floating-point collapse of dyadic map
        q=1<<1024;z=int.from_bytes(g.bytes(128),"big"); step=int(q>>53)*int(((np.sqrt(5)-1)/2)*2**53); x=[]
        for _ in t:
            x.append(np.cos(2*np.pi*(z/q)));z=(2*z if variant else z+step)%q
        x=np.asarray(x)
    else: raise ValueError(m)
    return np.asarray(x,dtype=float)
def battery(x):
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        o=core.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=1,clock_provenance='S108-C synthetic unit clock')
    return {k:{'value':v['value'],'status':v['status'],'unit':v['unit'],'family':REG[k]['h8_class']} for k,v in o['fields'].items()}
def one(t):
    split,m,i=t
    a=make(split,m,i,0,0)
    b=make(split,m,i,0 if m in ('C1','C2','C3','C4','C5','C6') else 1,1)
    # Nulls independent but exchangeable under mechanism-specific baseline.
    n0=make(split,m,i,2,0);n1=make(split,m,i,3,0)
    x={'a':a,'b':b,'n0':n0,'n1':n1};cache={};out={}
    for k,v in x.items():
        p=v.tobytes()
        if p not in cache:cache[p]=battery(v)
        f=dict(cache[p])
        f['direct_lag1']={'value':float(np.corrcoef(v[:-1],v[1:])[0,1]),'status':'DIRECT','unit':'1','family':'C4'}
        f['direct_range']={'value':float(np.ptp(v)),'status':'DIRECT','unit':'amplitude','family':'C1'}
        out[k]=f
    return {'split':split,'mechanism':m,'i':i,'signals':{k:v.tolist() for k,v in x.items()},'fields':out}
def dump(path,x):
    raw=(json.dumps(x,sort_keys=True,allow_nan=False,separators=(',',':'))+'\n').encode()
    if str(path).endswith('.gz'):raw=gzip.compress(raw,mtime=0)
    path.write_bytes(raw)
def stat(rows,arm):
    keys=list(FIELDS)+['direct_lag1','direct_range']; out=[]
    for m in P['mechanisms']:
        rr=[r for r in rows if r['mechanism']==m]
        for k in keys:
            plus=minus=ties=unavailable=cat_changed=cat_same=0
            statuses={}
            for r in rr:
                a,b=[r['fields'][j][k] for j in arm]
                sa,sb=str(a['status']),str(b['status'])
                statuses[sa+'|'+sb]=statuses.get(sa+'|'+sb,0)+1
                x,y=a['value'],b['value']
                if isinstance(x,str) and isinstance(y,str):cat_changed+=x!=y;cat_same+=x==y;continue
                if not isinstance(x,(int,float)) or not isinstance(y,(int,float)) or not math.isfinite(x) or not math.isfinite(y):unavailable+=1;continue
                if y>x:plus+=1
                elif y<x:minus+=1
                else:ties+=1
            p=float(binomtest(plus,plus+minus,.5).pvalue) if plus+minus else 1.
            out.append(dict(mechanism=m,field=k,family=rr[0]['fields'][arm[0]][k]['family'],plus=plus,minus=minus,ties=ties,unavailable=unavailable,categorical_changed=cat_changed,categorical_same=cat_same,p=p,statuses=statuses))
    ix=sorted(range(len(out)),key=lambda i:out[i]['p']);prev=0.
    for j,i in enumerate(ix):
        prev=max(prev,min(1.,out[i]['p']*(len(out)-j)));out[i]['holm']=prev
    return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--split',choices=P['groups'],required=True);ap.add_argument('--jobs',type=int,default=2);ap.add_argument('--suffix',default='');a=ap.parse_args()
    tasks=[(a.split,m,i) for m in P['mechanisms'] for i in range(P['groups'][a.split])]
    with ProcessPoolExecutor(max_workers=a.jobs) as pool:
        rows=list(pool.map(one,tasks))
    dump(HERE/(a.split+a.suffix+'.json.gz'),rows)
    dump(HERE/(a.split+a.suffix+'_summary.json'),{'effect':stat(rows,('a','b')),'null':stat(rows,('n0','n1'))})
if __name__=='__main__':main()
