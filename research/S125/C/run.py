"""S125-C conditional CSD and competing controls. Frozen monolith read-only."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,collections,hashlib,importlib.util,itertools,json,math,sys,warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy.linalg import block_diag
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
SEED=12563019
CORE_SHA='c30565f7d5cb82f1a817515dc27622dd445f26491299b9ece0d95ccf084ac259'
PROTO_SHA='baf0ab85e796d5079d92243ce1c44e4c016e067b9feb7bf317bb90ad0889f97a'
MODELS=['OU','OSC','MIX']
WORLDS=['CSD_FIXED_INNOV','CSD_FIXED_VAR','NOISE_ONLY','MEAN_OR_FREQ']
KEYS=[(0,128),(1,128),(2,128),(2,48),(2,80)]
FAMILIES={'C2':['Higuchi','Katz','Petrosian','Sevcik','BoxCounting','DFA_Dim','PermutationEntropy'],
          'C3':['CorrelationD2','InformationD1','TwoNN','VisibilityGraph','FisherInfo'],
          'C5':['LevinaBickel','PCAIntrinsic95','LocalPCA','GraphDimension','MFA_Dim','LZ76_Witness'],
          'C6':['SpectralBeta','SpectralR2','SpectralDimension','SpectralDimensionBruteInfo','SpectralRegime','Hurst','HurstRS_Raw','SampleEn','MaxLyapunov','MultifractalDeltaAlpha','SingularityFmax']}
FIELDS=sum(FAMILIES.values(),[]);assert len(set(FIELDS))==29
TRANS=[((0,128),(1,128)),((1,128),(2,128)),((2,48),(2,80)),((2,80),(2,128))]
AVAILABLE={'AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY'}
M=None
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,obj):Path(p).write_text(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def clean(x):
    if isinstance(x,np.generic):x=x.item()
    if isinstance(x,float) and not np.isfinite(x):return None
    return x
def load(core):
    global M
    assert sha(core)==CORE_SHA
    spec=importlib.util.spec_from_file_location('s125_core',str(core));M=importlib.util.module_from_spec(spec);sys.modules[spec.name]=M;spec.loader.exec_module(M)
def group_spec():
    return [(model,split,rep) for model in MODELS for split,count in ([('DEV',16),('HELD',12)] if model!='MIX' else [('TRANSFER',16)]) for rep in range(count)]
def transition(model,lam,omega):
    r=np.exp(-lam)
    if model=='OU':return np.array([[r]])
    if model=='OSC':return r*np.array([[np.cos(omega),-np.sin(omega)],[np.sin(omega),np.cos(omega)]])
    return np.diag([r,np.exp(-.55)])
def make(spec):
    model,split,rep=spec;g_seed=[SEED,MODELS.index(model),['DEV','HELD','TRANSFER'].index(split),rep]
    rng=np.random.default_rng(np.random.SeedSequence(g_seed));lam0=rng.uniform(.18,.35);omega0=rng.uniform(.18,.55)
    dim=1 if model=='OU' else 2;obs=np.array([1.] if dim==1 else ([1.,0.] if model=='OSC' else [1.,1.]))
    obs=obs/np.linalg.norm(obs)
    # Common random numbers within each group; stages independent; post-event independent innovations.
    eps=rng.normal(size=(3,256,dim));future=rng.normal(size=(3,127,dim))
    out=[]
    for world in WORLDS:
        records=[]
        for stage in range(3):
            slow=lam0/(2**stage)
            lam=slow if world.startswith('CSD') else lam0
            omega=omega0*(1+stage*.7) if model=='OSC' and world=='MEAN_OR_FREQ' else omega0
            A=transition(model,lam,omega);r=np.exp(-lam)
            # Per-coordinate variances. CSD_FIXED_INNOV and NOISE_ONLY share theoretical marginal stationary variance.
            rate=np.array([lam] if dim==1 else ([lam,lam] if model=='OSC' else [lam,.55]))
            slowrate=np.array([slow] if dim==1 else ([slow,slow] if model=='OSC' else [slow,.55]))
            baserate=np.array([lam0] if dim==1 else ([lam0,lam0] if model=='OSC' else [lam0,.55]))
            targetrate=slowrate if world in ('CSD_FIXED_INNOV','NOISE_ONLY') else baserate
            sd=.2/np.sqrt(-np.expm1(-2*targetrate));innovation=sd*np.sqrt(-np.expm1(-2*rate))
            x=np.empty((256,dim));x[0]=eps[stage,0]*sd
            for t in range(1,256):x[t]=A@x[t-1]+eps[stage,t]*innovation
            mean_shift=model!='OSC' and world=='MEAN_OR_FREQ' and stage>0
            passive=x.copy()
            if mean_shift:passive[128:]+=stage*.7*obs
            before=passive@obs
            # Matched response vs control, identical innovations, separate acquisition.
            ctrl=np.empty((128,dim));pulse=np.empty_like(ctrl);ctrl[0]=x[-1];pulse[0]=x[-1]+obs
            for t in range(1,128):
                e=future[stage,t-1]*innovation;ctrl[t]=A@ctrl[t-1]+e;pulse[t]=A@pulse[t-1]+e
            response=pulse-ctrl;norm=np.linalg.norm(response,axis=1);n0=norm[0]
            exact=np.array([np.linalg.matrix_power(A,t)@obs for t in range(128)])
            assert np.max(abs(response-exact))<1e-12
            valid=norm>n0/math.e
            last=int(np.flatnonzero(valid)[-1]);ret=None if last==127 else last+1
            rate_read=-math.log(norm[64]/norm[32])/32
            records.append({'stage':stage,'lam':lam,'omega':omega,'state_dim':dim,'A':A,'passive':passive,'before':before,
                           'response':response,'recovery':ret,'rate_read':rate_read,'sd':sd,'event':stage*512+256,
                           'response_error':float(np.max(abs(response-exact)))})
        out.append((world,records))
    return out
def acf(x,k):
    a=x[:-k]-x[:-k].mean();b=x[k:]-x[k:].mean();den=np.linalg.norm(a)*np.linalg.norm(b)
    return float(a@b/den) if den else None
def rate(radius,dt):return float(-math.log(radius)/dt) if 0<radius<1 else None
def ar_radius(x,p):
    x=x-x.mean();X=np.column_stack([x[p-j-1:len(x)-j-1] for j in range(p)])
    if np.linalg.matrix_rank(X)<p:return None
    c=np.linalg.lstsq(X,x[p:],rcond=None)[0]
    return max(abs(np.roots(np.r_[1.,-c])))
def direct(x,dt):
    lag={f'lag{k}':acf(x,k) for k in (1,2,4,8,16)}
    s=np.abs(np.fft.rfft(x-x.mean()))**2;f=np.fft.rfftfreq(len(x),dt);tot=s[1:].sum()
    d={'variance':float(np.var(x)),'sd':float(np.std(x)),'mean':float(np.mean(x)),'range':float(np.ptp(x)),**lag}
    d['lag1_relax_rate']=rate(lag['lag1'],dt) if lag['lag1'] is not None else None
    for p in (1,2):
        q=ar_radius(x,p);d[f'ar{p}_rate']=rate(q,dt) if q is not None else None
    below=[k for k in range(1,len(x)//2) if (v:=acf(x,k)) is not None and abs(v)<1/math.e]
    d['acf_first_decay_ticks']=min(below)*dt if below else None
    d['spectral_peak_freq']=float(f[np.argmax(s[1:])+1]) if tot else None
    for lo,hi in ((0,.0625),(.0625,.125),(.125,.25),(.25,.51)):
        d[f'band_{lo}_{hi}']=float(s[(f>lo)&(f<=hi)].sum()/tot) if tot else None
    return d
def var_rate(x,dt):
    z=x-x.mean(0);a=z[:-1];b=z[1:]
    if np.linalg.matrix_rank(a)<a.shape[1]:return None
    c=np.linalg.lstsq(a,b,rcond=None)[0].T
    return rate(max(abs(np.linalg.eigvals(c))),dt)
def process(spec):
    model,split,rep=spec;dt=1+rep%2;out=[]
    for world,records in make(spec):
        row={'model':model,'split':split,'rep':rep,'group':f'{model}|{split}|{rep}','world':world,'y':int(world.startswith('CSD')),'dt':dt,'views':{},'response':[]}
        for r in records:
            row['response'].append({k:clean(r[k]) for k in ('stage','lam','state_dim','omega','event','rate_read','recovery','response_error')})
        for stage,n in KEYS:
            r=records[stage];ids=np.arange(256-128*dt,256,dt)[-n:];assert len(ids)==n
            x=np.ascontiguousarray(r['before'][ids])
            with warnings.catch_warnings():
                warnings.simplefilter('ignore')
                b=M.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=float(dt),clock_provenance='S125 synthetic declared physical tick')
            assert set(b['fields'])==set(FIELDS) and b['physical_qualification']=='NOT_ESTABLISHED'
            row['views'][f'{stage}|{n}']={'ids':[int(ids[0]),int(ids[-1])],'last_absolute_tick':int(stage*512+ids[-1]),'status':b['status'],
                'direct':direct(x,dt),'full_state_var_rate':var_rate(r['passive'][ids],dt),
                'fields':{f:{'value':clean(t['value']),'status':t['status'],'unit':t['unit']} for f,t in b['fields'].items()}}
            assert row['views'][f'{stage}|{n}']['last_absolute_tick']<r['event']
        out.append(row)
    return out
def main():
    p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--output',required=True);p.add_argument('--workers',type=int,default=4);a=p.parse_args()
    assert sha(a.core)==CORE_SHA and sha(Path(__file__).parent/'PROTOCOL_S125_C_FR.md')==PROTO_SHA
    rows=[];s=group_spec();assert len(s)==72
    with ProcessPoolExecutor(a.workers,initializer=load,initargs=(a.core,)) as ex:
        for i,r in enumerate(ex.map(process,s),1):
            rows+=r
            if i%12==0:print('groups',i,flush=True)
    dump(a.output,{'protocol_sha256':PROTO_SHA,'core_sha256':CORE_SHA,'rows':rows})
    print(len(rows),'worlds',len(rows)*len(KEYS),'batteries',len(rows)*len(KEYS)*29,'slots',flush=True)
if __name__=='__main__':main()
