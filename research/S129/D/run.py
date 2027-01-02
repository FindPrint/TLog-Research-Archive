"""S129-D controlled physical-clock linear reaction diffusion, exact spectral semigroup."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,importlib.util,itertools,json,math,sys,warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
SEED=1294605
CORE_SHA='d78ab009da529acaa4314c6780284ee75a9424d6ebd9e9b67fb5fefc3f39a83d'
PROTO_SHA='3df60a7246441054d946ca0f594814f73219ed90db56f7f1a65776b2c3c734d4'
SHAPES={1:(128,),2:(16,8),3:(8,4,4)}
WORLDS=('PRE','SYNC','POST','CANCEL','GEOM_ONLY','NULL')
FAMILIES={'C2':['Higuchi','Katz','Petrosian','Sevcik','BoxCounting','DFA_Dim','PermutationEntropy'],
'C3':['CorrelationD2','InformationD1','TwoNN','VisibilityGraph','FisherInfo'],
'C5':['LevinaBickel','PCAIntrinsic95','LocalPCA','GraphDimension','MFA_Dim','LZ76_Witness'],
'C6':['SpectralBeta','SpectralR2','SpectralDimension','SpectralDimensionBruteInfo','SpectralRegime','Hurst','HurstRS_Raw','SampleEn','MaxLyapunov','MultifractalDeltaAlpha','SingularityFmax']}
FIELDS=sum(FAMILIES.values(),[]);assert len(set(FIELDS))==29
M=None
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,o):Path(p).write_text(json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def clean(x):
    if isinstance(x,np.generic):x=x.item()
    if isinstance(x,float) and not math.isfinite(x):return None
    return x
def load(core):
    global M
    assert sha(core)==CORE_SHA
    spec=importlib.util.spec_from_file_location('s129_core',str(core));M=importlib.util.module_from_spec(spec);sys.modules[spec.name]=M;spec.loader.exec_module(M)
def specs():
    return [(d,s,i) for d in (1,2,3) for s,n in ([('DEV',16),('HELD',12)] if d<3 else [('TRANSFER',12)]) for i in range(n)]
def eig(shape):
    mu=np.zeros(shape,float)
    for j,L in enumerate(shape):
        v=4*np.sin(np.pi*np.arange(L)/L)**2
        mu+=v.reshape(tuple(L if k==j else 1 for k in range(len(shape))))
    return mu
def rates(world,stage,la0,ell0):
    slow=world in ('PRE','SYNC','POST','CANCEL','CLOCK_CANCEL') and stage>=2
    la=la0/4 if slow else la0
    onset={'PRE':1,'SYNC':2,'POST':3,'GEOM_ONLY':1}.get(world,4)
    ell=ell0*2 if stage>=onset else ell0
    dt=4. if world=='CLOCK_CANCEL' and stage>=2 else 1.
    return la,ell,dt
def simulate(mu,la,ell,dt,noise,space_noise):
    spectrum=1+ell*ell*mu
    sd=1/np.sqrt(spectrum) # q=λ; normalized form avoids rounding-only alias violations
    coeff=np.exp(-(la*dt)*spectrum)
    innovation=sd*np.sqrt(-np.expm1(-2*(la*dt)*spectrum))
    uhat=np.fft.fftn(noise[0],norm='ortho')*sd
    time=np.empty(128,float);time[0]=float(uhat.sum().real/np.sqrt(mu.size))
    for t in range(1,128):
        uhat=coeff*uhat+innovation*np.fft.fftn(noise[t],norm='ortho')
        time[t]=float(uhat.sum().real/np.sqrt(mu.size))
    space=np.fft.ifftn(np.fft.fftn(space_noise,norm='ortho')*sd,norm='ortho').real.ravel()
    return time,space
def pulse(mu,la,ell):
    shape=mu.shape;x=np.zeros(shape);x.flat[0]=1.
    kappa=la*ell**2;mode=(1,)+(0,)*(len(shape)-1);m1=mu[mode]
    out=[]
    for t in (1.,4.):
        y=np.fft.ifftn(np.fft.fftn(x)*np.exp(-(la+kappa*mu)*t)).real
        mass=float(y.sum());first=float(np.fft.fftn(y)[mode].real)
        out.append({'t':t,'mass':mass,'first':first})
    a,b=out;estla=-math.log(b['mass']/a['mass'])/3
    estk=-math.log((b['first']/b['mass'])/(a['first']/a['mass']))/(3*m1)
    el=math.sqrt(estk/estla)
    assert max(abs(estla-la),abs(estk-kappa),abs(el-ell))<1e-10
    return {'lambda':la,'kappa':kappa,'ell':ell,'mu_first':float(m1),'measured_lambda':estla,'measured_kappa':estk,'measured_ell':el,'response':out}
def acf(x,k):
    a=x[:-k]-x[:-k].mean();b=x[k:]-x[k:].mean();den=np.linalg.norm(a)*np.linalg.norm(b)
    return float(a@b/den) if den else None
def ar(x,p):
    z=x-x.mean();X=np.column_stack([z[p-j-1:len(x)-j-1] for j in range(p)])
    if np.linalg.matrix_rank(X)<p:return None
    b=np.linalg.lstsq(X,z[p:],rcond=None)[0];rho=max(abs(np.roots(np.r_[1.,-b])))
    return -math.log(rho) if 0<rho<1 else None
def temporal(x):
    s=np.abs(np.fft.rfft(x-x.mean()))**2;f=np.fft.rfftfreq(len(x));tot=s[1:].sum()
    d={'mean':float(np.mean(x)),'variance':float(np.var(x)),'range':float(np.ptp(x)),'sd_increment':float(np.std(np.diff(x))),
       'ar1_rate':ar(x,1),'ar2_rate':ar(x,2)}
    d.update({f'acf{k}':acf(x,k) for k in (1,2,4,8,16)})
    d['spectral_peak']=float(f[1+np.argmax(s[1:])]) if tot else None
    for k,(a,b) in enumerate(((0,.0625),(.0625,.125),(.125,.25),(.25,.51))):
        d[f'eng{k}']=float(s[(f>a)&(f<=b)].sum()/tot) if tot else None
    return d
def spatial(x,ids,shape):
    # x is full latent snapshot, access only acquired sites; no imputation.
    v=x[ids];coord=np.array(np.unravel_index(ids,shape)).T;d={'mean':float(np.mean(v)),'variance':float(np.var(v)),'range':float(np.ptp(v)),
    'zero_mode_power':float(np.mean(v)**2)}
    loc={tuple(c):j for j,c in enumerate(coord)}
    for j in range(3):
        for k in (1,2):
            d[f'axis{j}_mode{k}_power']=None if j>=len(shape) else float(abs(np.mean(v*np.exp(-2j*np.pi*k*coord[:,j]/shape[j])))**2)
        for lag in (1,2):
            pairs=[]
            if j<len(shape):
                for k,c in enumerate(coord):
                    cc=c.copy();cc[j]=(cc[j]+lag)%shape[j]
                    if tuple(cc) in loc:pairs.append((k,loc[tuple(cc)]))
            d[f'axis{j}_lag{lag}_count']=len(pairs)
            d[f'axis{j}_lag{lag}_variogram']=float(np.mean([(v[k]-v[l])**2/2 for k,l in pairs])) if pairs else None
            d[f'axis{j}_lag{lag}_cov']=float(np.mean([(v[k]-v.mean())*(v[l]-v.mean()) for k,l in pairs])) if pairs else None
    return d
def process(spec):
    d,split,rep=spec;shape=SHAPES[d];mu=eig(shape)
    rng=np.random.default_rng(np.random.SeedSequence([SEED,d,('DEV','HELD','TRANSFER').index(split),rep]))
    la0=float(rng.uniform(.08,.20));ell0=float(rng.uniform(.7,1.5));mask=np.sort(rng.choice(128,64,replace=False))
    noises=rng.normal(size=(4,128,*shape));space_noise=rng.normal(size=(4,*shape))
    cache={};calls=0;req=0;rows=[]
    def measure(x,dt):
        nonlocal calls,req
        z=np.ascontiguousarray(x);k=(float(dt),z.tobytes());req+=1
        if k not in cache:
            with warnings.catch_warnings():
                warnings.simplefilter('ignore');b=M.s57_qualified_battery(z,backend='f3',order='ordered_time',dt=float(dt),clock_provenance='S129 synthetic physical tick')
            assert set(b['fields'])==set(FIELDS) and b['physical_qualification']=='NOT_ESTABLISHED'
            cache[k]={'status':b['status'],'fields':{f:{'value':clean(t['value']),'status':t['status'],'unit':t['unit']} for f,t in b['fields'].items()}};calls+=1
        return cache[k]
    def make(world,clock=False):
        r=[]
        for stage in range(4):
            la,ell,dt=rates(world,stage,la0,ell0)
            temp,space=simulate(mu,la,ell,dt,noises[stage],space_noise[stage])
            o={'stage':stage,'pulse':pulse(mu,la,ell),'true_dt':dt,'declared_dt':1. if clock else dt,
               'temporal':temp.tolist(),'spatial':space.tolist(),'TIME':temporal(temp),'SPACE':spatial(space,np.arange(128),shape),
               'MIX_TIME':temporal(temp[-64:]),'MIX_SPACE':spatial(space,mask,shape),
               'TIME29':measure(temp,1. if clock else dt),'MIX29':measure(temp[-64:],1. if clock else dt)}
            if clock and dt!=1:
                o['declared_clock_time29']=measure(temp,dt);o['declared_clock_mix29']=measure(temp[-64:],dt)
            r.append(o)
        return {'world':world,'stages':r}
    for world in WORLDS:rows.append(make(world))
    by={r['world']:r for r in rows}
    for j in (0,1):
        assert by['PRE']['stages'][j]['temporal']==by['GEOM_ONLY']['stages'][j]['temporal']
        assert by['PRE']['stages'][j]['spatial']==by['GEOM_ONLY']['stages'][j]['spatial']
        assert by['PRE']['stages'][j]['TIME29']==by['GEOM_ONLY']['stages'][j]['TIME29']
    for j in range(4):assert by['CANCEL']['stages'][j]['spatial']==by['NULL']['stages'][j]['spatial']
    alias=None
    if split=='HELD':
        alias=make('CLOCK_CANCEL',True)
        for j in range(4):
            a=alias['stages'][j];b=by['NULL']['stages'][j]
            assert all(a[k]==b[k] for k in ('temporal','spatial','TIME29','MIX29','TIME','SPACE','MIX_TIME','MIX_SPACE'))
    return {'group':f'{d}|{split}|{rep}','D':d,'shape':list(shape),'split':split,'rep':rep,'mask':mask.tolist(),'lambda0':la0,'ell0':ell0,'worlds':rows,'clock_alias':alias,'requests':req,'unique_calls':calls}
def main():
    p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--output',required=True);p.add_argument('--workers',type=int,default=2);a=p.parse_args()
    assert sha(a.core)==CORE_SHA and sha(Path(__file__).parent/'PROTOCOL_S129_D_FR.md')==PROTO_SHA
    assert 1<=a.workers<=2
    r=[]
    with ProcessPoolExecutor(a.workers,initializer=load,initargs=(a.core,)) as ex:
        for i,g in enumerate(ex.map(process,specs()),1):
            r.append(g)
            if i%8==0:print('groups',i,flush=True)
    out={'core_sha256':CORE_SHA,'protocol_sha256':PROTO_SHA,'groups':r,'semantic_batteries':sum(g['requests'] for g in r),'actual_batteries':sum(g['unique_calls'] for g in r)}
    dump(a.output,out);print('groups',len(r),'requests',out['semantic_batteries'],'actual',out['actual_batteries'],flush=True)
if __name__=='__main__':main()
