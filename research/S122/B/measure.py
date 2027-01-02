"""S122-B typed F3 and direct observables on clean and paired intervention paths."""
from __future__ import annotations
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import argparse,collections,hashlib,importlib.util,json,math,sys,warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from generate import phase,LS,MECH
CORE_SHA='b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732'
CORE=None
REG=None
FLUX=('cos_x','sin_x','cos_y','sin_y','plaquette_cos','plaquette_sin')
PAIRS=(('cos_x','sin_x'),('cos_y','sin_y'),('plaquette_cos','plaquette_sin'))
WINDOWS=(64,128,256)
def init(path):
    global CORE,REG
    spec=importlib.util.spec_from_file_location('tlog_s122_B',path)
    CORE=importlib.util.module_from_spec(spec);sys.modules['tlog_s122_B']=CORE;spec.loader.exec_module(CORE)
    REG=CORE.h8_registry()['fields'];assert len(REG)==29
def clean(v):
    if isinstance(v,np.generic):v=v.item()
    if isinstance(v,float):return v if math.isfinite(v) else None
    if isinstance(v,(str,bool,int)) or v is None:return v
    if isinstance(v,dict):return {str(k):clean(x) for k,x in v.items()}
    if isinstance(v,(list,tuple,np.ndarray)):return [clean(x) for x in v]
    return str(type(v).__name__)
def fluxes(p,L):
    angle=2*np.pi*p/L;ph=phase(p)*np.pi/2
    return dict(zip(FLUX,(np.cos(angle[:,0]),np.sin(angle[:,0]),np.cos(angle[:,1]),np.sin(angle[:,1]),np.cos(ph),np.sin(ph))))
def direct(p,L,variant):
    delta=(np.diff(p.astype(int),axis=0)+L//2)%L-L//2
    antipodal=np.abs(delta)==L//2
    valid_x=~antipodal[:,0];valid_y=~antipodal[:,1]
    dx=float(np.mean(delta[valid_x,0])) if valid_x.any() else None;dy=float(np.mean(delta[valid_y,1])) if valid_y.any() else None
    valid_local=(np.sum(abs(delta),axis=1)<=1)&(~antipodal.any(axis=1))
    same=np.all(p[:-1]//2==p[1:]//2,axis=1);pd=np.diff(phase(p))%4
    orient=np.where(same&(pd==1),1,np.where(same&(pd==3),-1,0))
    local=float(np.mean(orient[valid_local])) if valid_local.any() and variant!='coarse' else None
    return {'mean_dx':dx,'mean_dy':dy,'local_plaquette_current':local,'n_dx_valid':int(valid_x.sum()),'n_dy_valid':int(valid_y.sum()),
            'n_local_valid':int(valid_local.sum()) if variant!='coarse' else 0,'local_status':'REFUSED_COARSE_PHASE' if variant=='coarse' else 'DESCRIPTIVE_OBSERVED_NEIGHBOR_STEPS'}
def shape_power(fl):
    n=len(next(iter(fl.values())));f=np.fft.rfftfreq(n);bands=((f>0)&(f<1/16),(f>=1/16)&(f<1/4),(f>=1/4)&(f<=.5))
    sh={};pow_={};fft={}
    for k,x in fl.items():
        q=np.quantile(x,[.1,.5,.9]);sh[k]={'mean':float(np.mean(x)),'std':float(np.std(x)),'q10':float(q[0]),'q50':float(q[1]),'q90':float(q[2])}
        z=np.fft.rfft(x-x.mean());fft[k]=z;energy=np.abs(z)**2;den=energy[1:].sum()
        pow_[k]=[float(energy[m].sum()/den) if den>0 else None for m in bands]
    cross={}
    for a,b in PAIRS:
        x,y=fft[a],fft[b];den=np.sqrt(np.sum(abs(x[1:])**2)*np.sum(abs(y[1:])**2))
        q=np.imag(np.conj(x)*y);cross[f'{a}:{b}']=[float(np.sum(q[m])/den) if den>0 else None for m in bands]
    return sh,pow_,cross
def process(job):
    inds,variant,p=job;i,j,sp,k,o=inds;L=LS[j];out={}
    for n in ((256,) if variant=='reversed' else WINDOWS):
        x=p[:n];fl=fluxes(x,L);shape,power,cross=shape_power(fl);F={}
        for flux,v in fl.items():
            with warnings.catch_warnings():
                warnings.simplefilter('ignore')
                rr=CORE.s57_qualified_battery(v,backend='f3',order='ordered_time',dt=1.,
                      clock_provenance='declared unit Markov simulation tick; not an experimental sensor clock')
            assert set(rr['fields'])==set(REG)
            F[flux]={'status':rr['status'],'fields':{f:{'value':clean(q['value']),'status':q['status'],'unit':q['unit'],'class':REG[f]['h8_class'],
                        'support':clean(q.get('support_qualification')),'temporal':clean(q.get('temporal_qualification'))} for f,q in rr['fields'].items()}}
        out[str(n)]={'shape':shape,'power':power,'cross_phase':cross,'current':direct(x,L,variant),'fields':F}
    return {'key':list(inds),'variant':variant,'views':out}
def write(p,o):p.write_text(json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def main():
    p=argparse.ArgumentParser();p.add_argument('paths',type=Path);p.add_argument('core',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--summary',type=Path,required=True);p.add_argument('--workers',type=int,default=3);a=p.parse_args()
    assert hashlib.sha256(a.core.read_bytes()).hexdigest()==CORE_SHA
    z=np.load(a.paths,allow_pickle=False);X=z['X'];jobs=[]
    for key in np.ndindex(X.shape[:5]):jobs.append((key,'clean',X[key]))
    for variant in ('noise','coarse','reflected'):
        V=z[variant]
        for i,j,k,o in np.ndindex(V.shape[:4]):jobs.append(((i,j,1,k,o),variant,V[i,j,k,o]))
    for i,j,k,o in np.ndindex((2,2,2,3)):jobs.append(((i,j,1,k,o),'reversed',X[i,j,1,k,o][::-1].copy()))
    out=[];b=collections.Counter();c=collections.defaultdict(collections.Counter)
    with ProcessPoolExecutor(max_workers=a.workers,initializer=init,initargs=(str(a.core),)) as ex:
        for r in ex.map(process,jobs):
            out.append(r);i,j,sp,k,o=r['key'];variant=r['variant']
            for n,v in r['views'].items():
                for f,d in v['fields'].items():
                    b[(variant,n,f,d['status'])]+=1
                    for name,q in d['fields'].items():c[(variant,n,f,name)][q['status']]+=1
            if len(out)%48==0:print('paths',len(out),flush=True)
    write(a.out,out)
    summary={'core_sha256':CORE_SHA,'data_sha256':hashlib.sha256(a.paths.read_bytes()).hexdigest(),'measurements_sha256':hashlib.sha256(a.out.read_bytes()).hexdigest(),
      'path_views':len(out),'batteries':sum(b.values()),'typed_slots':29*sum(b.values()),
      'battery_status':{'|'.join(k):v for k,v in b.items()},'field_status':{'|'.join(k):dict(v) for k,v in c.items()},
      'physical_clock_certified':False}
    write(a.summary,summary);print('batteries',summary['batteries'],'slots',summary['typed_slots'])
if __name__=='__main__':main()
