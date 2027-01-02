#!/usr/bin/env python3
"""S121-B synthetic multi-axis atlas, distinct physical/observed axes."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import argparse,hashlib,itertools,math,json,sys,warnings,importlib.util
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
SEED=1210209;CORE_SHA='b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732'
N=192;SCALES=(48,96,192);MODES=('N','C1','C2','C3','C4','C5','C6','MIX','I4','I6','CAL');CLASSES=('C1','C2','C3','C4','C5','C6')
EXACT=[('Hurst','DFA_Dim',-1.,2.),('SpectralDimensionBruteInfo','SpectralBeta',-.5,2.5),('SpectralDimension','SpectralDimensionBruteInfo',1.,0.)]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def js(p,v):Path(p).write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def imp(name,p):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def num(v):return isinstance(v,(float,int))
def slope(x,y):
    if len(x)<3:return None
    a=x-x.mean();b=y-y.mean();den=a@a
    return float(a@b/den) if den>0 else None
def spec(a):return np.abs(np.fft.rfft(a-np.mean(a)))
def ar(e):
    a=np.zeros(len(e))
    for i,v in enumerate(e):a[i]=.4*(a[i-1] if i else 0)+math.sqrt(1-.16)*v
    return a
def stat(v,lag=False):
    s={'mean':float(v.mean()),'std':float(v.std()),'min':float(v.min()),'max':float(v.max()),'span':float(np.ptp(v)),'mean_abs_diff':float(np.mean(abs(np.diff(v))))}
    if lag:s['lag1']=slope(v[:-1],v[1:])
    return s
def base(a,b,v,f,z):
    out={}
    for tag,vec,cad in [('X_time',a,True),('Y_time',b,True),('V_space',v,False),('X_freq',f,False)]:
        for k in SCALES:
            if len(vec)<k:continue
            out.update({tag+'_'+str(k)+'_'+name:w for name,w in stat(vec[:k],cad).items()})
    out['XY_linear']=slope(a,b);out['XY_square_context']=slope(a*a*z,b);out['YX_square_context']=slope(b*b*z,a)
    for c in (-1,1):
        m=z==c;out['XY_squared_context'+str(c)]=slope(a[m]**2,b[m])
    out['late_return_Y']=float(np.median(b[96:]))
    return out
def graph(chord=False):
    E={tuple(sorted((i,(i+k)%N))) for i in range(N) for k in ((1,7) if chord else (1,))}
    deg=np.bincount(np.array(list(E)).ravel(),minlength=N)
    # Fine graph metric distinct from coordinate line metric: spectral gap of circulant Laplacian.
    lam=np.array([sum(2-2*np.cos(2*np.pi*k*j/N) for k in ((1,7) if chord else (1,))) for j in range(N)])
    return {'edges':len(E),'degree_min':int(deg.min()),'degree_max':int(deg.max()),
            'spectral_gap':float(np.sort(lam)[1]),'line_metric_edge_total':int(sum(abs(i-j) for i,j in E))}
def generate(core,m):
    rng=np.random.default_rng(SEED);rows=[];raw=[];checks=Counter();err=defaultdict(float);idc=defaultdict(Counter);iderr=defaultdict(float);cache={};permw=[];inter=[]
    def battery(a,kind):
        key=(kind,hashlib.sha256(a.tobytes()).hexdigest())
        if key not in cache:
            with warnings.catch_warnings():
                warnings.simplefilter('ignore');r=core.s57_qualified_battery(a,backend='f3',order='ordered_time' if kind=='time' else 'unordered',
                            dt=1. if kind=='time' else None,clock_provenance='synthetic declared time step 1' if kind=='time' else None)
            assert set(r['fields'])==set(m.NAMES) and r['physical_qualification']=='NOT_ESTABLISHED'
            vals={}
            for k,v in r['fields'].items():
                if kind!='time':assert v['temporal_qualification']=='NOT_QUALIFIED_UNORDERED_ROWS'
                vals[k]=v['value'] if v['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY') else None
            cache[key]=vals
            for aa,bb,k,c in EXACT:
                nam=kind+':'+aa+'__'+bb
                if not(num(vals[aa]) and num(vals[bb])):idc[nam]['not_jointly_available']+=1;continue
                er=abs(vals[aa]-(k*vals[bb]+c));iderr[nam]=max(iderr[nam],er);idc[nam]['pass' if er<=1e-10 else 'fail']+=1
        return cache[key]
    for g in range(20):
        theta=rng.uniform();alpha=(math.sqrt(5)-1)/2;t=np.arange(N);rot=np.sin(np.pi*(theta+t*alpha))**2
        chaos=np.zeros(N);chaos[0]=rot[0]
        for j in range(1,N):chaos[j]=4*chaos[j-1]*(1-chaos[j-1])
        ex,ey,ev,ee=rng.standard_normal((4,N));z=rng.choice([-1.,1.],N)
        V=np.sin(2*np.pi*t/N)+.25*ev
        event=np.maximum(t-32,0);mask=(t>=32)
        fast=.15*ey+mask*np.exp(-.12*event);slow=.15*ey+mask*np.exp(-.025*event)
        x1=np.cumsum(ex*.22+.04);rough=.5+.5*np.tanh(ar(ex))
        y5=fast+.8*z*rot**2;ym=slow+.8*z*rough**2
        designs={'N':(rot,fast,V,rot,fast,V,False,()),'C1':(x1,fast,V,x1,fast,V,False,('C1',)),
                 'C2':(rough,fast,V,rough,fast,V,False,('C2',)),
                 'C3':(rot,fast,V,rot,fast,V,True,('C3',)),
                 'C4':(rot,slow,V,rot,slow,V,False,('C4',)),
                 'C5':(rot,y5,V,rot,y5,V,False,('C5',)),
                 'C6':(chaos,fast,V,chaos,fast,V,False,('C6',)),
                 'MIX':(rough,ym,V,rough,ym,V,False,('C2','C4','C5')),
                 'I4':(rot,slow,V,rot,fast,V,False,()),
                 'I6':(chaos,fast,V,rot,fast,V,False,()),
                 'CAL':(2*rot+3,2*fast+3,2*V+3,rot,fast,V,False,())}
        # Declared coordinate permutations: restored from coordinates, never manufactured chronology.
        ps=rng.permutation(N);pf=rng.permutation(N//2+1);pt=rng.permutation(N)
        for mode in ('N','C6'):
            x=designs[mode][0];f=spec(x);fr=spec(x[::-1]);d=float(np.max(abs(f-fr)));assert d<1e-10
            assert np.array_equal(np.sort(x),np.sort(x[::-1])) and np.array_equal(np.sort(x),np.sort(x[pt]))
            err['DFT_reverse_magnitude']=max(err['DFT_reverse_magnitude'],d);checks['temporal_order_witness']+=1
            b0=battery(x,'time');b1=battery(x[::-1],'time');b2=battery(x[pt],'time')
            permw.append({'group':g,'mode':mode,'time_reverse':b1,'time_permute':b2,'original':b0,'spectral_reverse_error':d})
        assert np.array_equal(V[ps][np.argsort(t[ps])],V);checks['spatial_coordinate_restore']+=1
        specN=spec(rot);freq=np.fft.rfftfreq(N,1.);assert np.array_equal(specN[pf][np.argsort(freq[pf])],specN);checks['frequency_coordinate_restore']+=1
        Z=z[36];q0=fast[36];q1=fast[36]+.8*Z
        assert abs((q1-q0)-.8*Z)<1e-12;checks['C5_paired_intervention']+=1
        inter.append({'group':g,'z':float(Z),'C5_do_1_minus_0':float(q1-q0),'C4_decay_known':.025,'N_decay_known':.12,'logistic_known_lyapunov':float(np.log(2)),'rotation_known_lyapunov':0.})
        for mode in MODES:
            x,y,v,xt,yt,vt,chord,tar=designs[mode];f=spec(x);raw.append(np.column_stack((x,y,v,z,xt,yt,vt)))
            b=base(x,y,v,f,z);truth=base(xt,yt,vt,spec(xt),z)
            indep={**{'REF_'+k:v for k,v in truth.items()},**{'GRAPH_'+k:v for k,v in graph(chord).items()}}
            features={};profiles={}
            for axis,a,kind in [('X',x,'time'),('Y',y,'time'),('V',v,'space'),('F',f,'frequency')]:
                for k in SCALES:
                    if len(a)<k:continue
                    bb=battery(a[:k],kind);profiles[axis+str(k)]=bb
                    if kind=='time':features.update({axis+'_'+str(k)+'_'+n:vv for n,vv in bb.items()})
            rows.append({'group':g,'mode':mode,'base':b,'features':features,'independent':indep,'profiles':profiles,'target':{c:int(c in tar) for c in CLASSES}})
            if mode=='CAL':
                e=max(np.max(abs((x-3)/2-xt)),np.max(abs((y-3)/2-yt)),np.max(abs((v-3)/2-vt)))
                assert e<1e-12;err['calibration_inverse']=max(err['calibration_inverse'],e);checks['C9_calibration_pair']+=1
        rr={r['mode']:r for r in rows[-len(MODES):]}
        for a,b in [('N','C3'),('C4','I4'),('C6','I6')]:
            assert rr[a]['base']==rr[b]['base'] and rr[a]['profiles']==rr[b]['profiles'];checks['all_axis_observed_aliases']+=1
    # Keep raw paths and graph assignment explicitly; no patient data.
    return rows,raw,permw,inter,checks,err,idc,iderr,len(cache)
def compare_fields(a,b):
    if num(a) and num(b):
        d=float(b-a);eps=32*np.spacing(max(1.,abs(a),abs(b)))
        return ('up' if d>eps else 'down' if d< -eps else 'resolved_same',d)
    if isinstance(a,str) and isinstance(b,str):return ('category_same' if a==b else 'category_change',None)
    return ('not_jointly_available',None)
def effects(rows,permw,m):
    ff=defaultdict(Counter);med=defaultdict(list);picks=defaultdict(Counter)
    for g in range(10,20):
        rr={r['mode']:r for r in rows[g*len(MODES):(g+1)*len(MODES)]};n=rr['N']
        for mode,r in rr.items():
            if mode=='N':continue
            for ax,v in r['profiles'].items():
                for key,b in v.items():
                    kind,d=compare_fields(n['profiles'][ax][key],b);tag=mode+'|'+ax+'|'+key
                    ff[tag][kind]+=1
                    if d is not None:med[tag].append(d)
    for r in permw:
        if r['group']<10:continue
        for view in ('time_reverse','time_permute'):
            for n in m.NAMES:
                k,d=compare_fields(r['original'][n],r[view][n]);picks[r['mode']+'|'+view+'|'+n][k]+=1
    return {'per_field_mode_axis':{k:dict(v)|{'median_delta':float(np.median(med[k])) if med[k] else None} for k,v in ff.items()},
            'temporal_order_nuisance_per_field':{k:dict(v) for k,v in picks.items()}}
def scores(rows,m):
    tr=[i for i,r in enumerate(rows) if r['group']<7];cal=[i for i,r in enumerate(rows) if 7<=r['group']<10]
    dev=[i for i,r in enumerate(rows) if r['group']<10];held=[i for i,r in enumerate(rows) if r['group']>=10]
    basec=list(rows[0]['base']);nc=lambda ns:[f+'_'+str(k)+'_'+n for f in ('X','Y') for k in SCALES for n in ns]
    variants={'BASE':basec}
    for j in range(1,5):
        for ff in itertools.combinations(m.FAMILIES,j):variants['+'.join(ff)]=basec+nc([n for f in ff for n in m.FAMILIES[f]])
    for n in m.NAMES:variants['IND_'+n]=basec+nc([n])
    ext=[{**r,'base':{**r['base'],**r['independent']}} for r in rows];acq=basec+list(rows[0]['independent'])
    xc={k:m.features(rows,tr,cal,v)[:2] for k,v in variants.items()};xh={k:m.features(rows,dev,held,v)[:2] for k,v in variants.items()}
    # Independent acquisition is separate and cannot be chosen as equal-cost variant.
    xc['C10_EXTRA']=m.features(ext,tr,cal,acq)[:2];xh['C10_EXTRA']=m.features(ext,dev,held,acq)[:2]
    def mod(t):return LogisticRegression(C=.1,max_iter=1000,random_state=121) if t=='LR' else ExtraTreesClassifier(n_estimators=96,min_samples_leaf=4,max_features=1.,random_state=121,n_jobs=1)
    out={}
    for c in CLASSES:
        y=np.array([r['target'][c] for r in rows]);out[c]={}
        for typ in ('LR','ET'):
            losses={}
            for k,(x,z) in xc.items():
                f=mod(typ);f.fit(x,y[tr]);p=f.predict_proba(z)[:,1];losses[k]=float(np.mean((p-y[cal])**2))
            sel=min((k for k in losses if k!='C10_EXTRA'),key=lambda k:(losses[k],k));res={}
            for k in sorted(set((sel,'BASE','C2+C3+C5+C6','C10_EXTRA'))):
                x,z=xh[k];f=mod(typ);f.fit(x,y[dev]);p=f.predict_proba(z)[:,1]
                alias=[]
                for off in range(0,len(held),len(MODES)):
                    alias.extend(abs(p[off+MODES.index(a)]-p[off+MODES.index(b)]) for a,b in [('N','C3'),('C4','I4'),('C6','I6')])
                if k!='C10_EXTRA':assert max(alias)<1e-12
                res[k]={'Brier':float(np.mean((p-y[held])**2)),'accuracy':float(np.mean((p>=.5)==y[held])),
                        'alias_max_prob_diff':float(max(alias))}
            out[c][typ]={'CAL_all_variants':losses,'selected_CAL':sel,'HELD':res}
    return out
def main():
    p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--s116-code',required=True);p.add_argument('--output',required=True);p.add_argument('--private-output');p.add_argument('--raw-output');a=p.parse_args()
    assert sha(a.core)==CORE_SHA;core=imp('s121core',a.core);m=imp('s116helper',a.s116_code)
    rows,raw,permw,inter,checks,err,idc,iderr,unique=generate(core,m)
    eff=effects(rows,permw,m);res=scores(rows,m)
    agg={'seed':SEED,'core_sha256':CORE_SHA,'protocol_sha256':sha(Path(__file__).with_name('PROTOCOL.md')),'s116_code_sha256':sha(a.s116_code),
         'worlds':len(rows),'groups_DEV':10,'groups_HELD':10,'semantic_atlas_slots':len(rows)*11*29,
         'semantic_nuisance_slots':len(permw)*3*29,'unique_batteries':unique,'checks':dict(checks),'maximum_errors':dict(err),
         'identity_checks':{k:dict(v) for k,v in idc.items()},'identity_max_error':dict(iderr),'responses':eff,'model_results':res,
         'graph_witness':{'N':graph(False),'C3':graph(True)},'scope':'synthetic, no chaos certification, spatial/frequency shape only, no physical reference4 validation',
         'cost':{'BASE_temporal_samples':384,'BASE_spatial_samples':192,'frequency_is_derived':True,'extra_reference_samples':576,'extra_graph_edges':{'baseline':192,'C3':384}}}
    js(a.output,agg)
    if a.private_output:js(a.private_output,{'rows':rows,'permutation_witness':permw,'interventions':inter})
    if a.raw_output:np.savez_compressed(a.raw_output,raw=np.asarray(raw),column_names=np.array(['X','Y','V','Z','Xref','Yref','Vref']))
if __name__=='__main__':main()
