#!/usr/bin/env python3
"""S120-B paired mechanisms, causal prefix, family/dependency audit."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import argparse,hashlib,itertools,json,math,sys,warnings,importlib.util
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import binomtest
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
SEED=1200207; CORE_SHA='4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a'
CUTOFFS=(192,240,288,384);SCALES=(48,96,192);MODES=('D','R','H','I','N');MECH=('AMP','ORDER','AR')
EXACT=[('Hurst','DFA_Dim',-1.,2.),('SpectralDimensionBruteInfo','SpectralBeta',-.5,2.5),
       ('SpectralDimension','SpectralDimensionBruteInfo',1.,0.)]
RED=('Hurst','SpectralDimensionBruteInfo','SpectralDimension')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def js(p,v):Path(p).write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def imp(name,p):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def num(x):return isinstance(x,(int,float))
def ar(e,change=False):
    x=np.zeros(len(e))
    for i in range(len(e)):
        rho=.85 if change and i>=192 else .35;x[i]=rho*(x[i-1] if i else 0)+math.sqrt(1-rho*rho)*e[i]
    return x
def slope(x,y):
    if len(x)<3:return None
    a=x-x.mean();b=y-y.mean();den=a@a
    return float(a@b/den) if den>0 else None
def delta(a,b):
    if num(a) and num(b):return float(b-a)
    if isinstance(a,str) and isinstance(b,str):return a+'->'+b
    return None
def ds(a,b):
    if not(num(a) and num(b)):return None
    d=float(b-a);res=32*np.spacing(max(1.,abs(a),abs(b)))
    return 1 if d>res else -1 if d< -res else 0
def gather(core,m):
    rng=np.random.default_rng(SEED);cache={};rows=[];idc=defaultdict(Counter);mx=defaultdict(float);checks=Counter();inter=[]
    def battery(a):
        key=hashlib.sha256(a.tobytes()).hexdigest()
        if key not in cache:
            with warnings.catch_warnings():
                warnings.simplefilter('ignore');r=core.s57_qualified_battery(a,backend='f3',order='ordered_time',dt=1.,clock_provenance='synthetic ordered causal prefix, step=1')
            cache[key]={k:v['value'] if v['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY') else None for k,v in r['fields'].items()}
            assert set(cache[key])==set(m.NAMES) and r['n_raw']==len(a)
            v=cache[key]
            for aa,bb,k,c in EXACT:
                tag=aa+'__'+bb
                if not (num(v[aa]) and num(v[bb])):idc[tag]['not_jointly_available']+=1;continue
                e=abs(v[aa]-(k*v[bb]+c));mx[tag]=max(mx[tag],e);idc[tag]['tested']+=1;idc[tag]['pass' if e<=1e-10 else 'fail']+=1
        return cache[key]
    for g in range(30):
        mech=MECH[g%3];ex,ey,ec=rng.standard_normal((3,384));x0=ar(ex);y0=ar(ey);x=x0.copy();z=rng.choice([-1.,1.],384);perm=z[rng.permutation(384)]
        if mech=='AMP':x[192:]*=2.5
        elif mech=='ORDER':
            for i in range(192,384,48):x[i:i+48]=x0[i:i+48][::-1]
            for i in range(192,384,48):assert np.array_equal(np.sort(x[i:i+48]),np.sort(x0[i:i+48]));checks['order_multiset_exact']+=1
        else:x=ar(ex,True)
        assert np.array_equal(x[:192],x0[:192])
        y=y0.copy();y[240:]+=.9*z[240:]*x[192:336]
        assert np.array_equal(y[:240],y0[:240]);checks['no_response_before_t240']+=1
        do=((y0[240]+.9*z[240])-(y0[240]-.9*z[240]))/2
        assert abs(do-.9*z[240])<1e-12;checks['paired_system_sensor_do']+=1
        M=x0+y0+ec;coef=float(np.linalg.lstsq(np.column_stack((np.ones(384),x0,M)),y0,rcond=None)[0][1])
        inter.append({'group':g,'mechanism':mech,'z':float(z[240]),'D_do_latent':float(do),'H_do_latent':0.,'I_do_latent':0.,'I_do_observed':float(do),'I_sensor_remove':float(do),'D_sensor_remove':0.,'collider_coef':coef,'null_uncond':slope(x0,y0)})
        for mode in MODES:
            a,b=(y,x) if mode=='R' else (x0,y0) if mode=='N' else (x,y)
            views={};blocks={}
            phy={'D':(1,0),'R':(0,1),'H':(0,0),'I':(0,0),'N':(0,0)}[mode]
            target={'PHYS_Y':phy[0],'PHYS_X':phy[1],'OBS_Y':int(mode in ('D','H','I')),'OBS_X':int(mode=='R')}
            for f,v in [('X',a),('Y',b)]:blocks[f]=[battery(v[i:i+48]) for i in range(0,384,48)]
            for cut in CUTOFFS:
                base={};features={};obs={}
                for f,v in [('X',a),('Y',b)]:
                    for k in SCALES:
                        w=v[cut-k:cut];br=battery(v[192-k:192]);bc=battery(w);obs[f+str(k)]=bc
                        tag=f+str(k)
                        base[tag+'_SD']=float(np.std(w));base[tag+'_mean']=float(np.mean(w));base[tag+'_max']=float(np.max(abs(w)));base[tag+'_lag1']=slope(w[:-1],w[1:])
                        base[tag+'_raw_sd_delta']=float(np.std(w)-np.std(v[192-k:192]))
                        for n in m.NAMES:
                            for tp,val in [('value',bc[n]),('delta',delta(br[n],bc[n]))]:
                                key=f+'_'+str(k)+'_'+n+'_'+tp;features[key]=val
                                if n in RED:features[key+'_mask']=float(val is not None)
                # Always truncate lag calculations to the available prefix, with common 48-lag support.
                ti=np.arange(max(48,cut-96),cut);assert ti.max()<cut
                for direction,(v,w) in [('XY',(a,b)),('YX',(b,a))]:
                    for k,zz in [('conditioned',z),('permuted_control_witness',perm)]:
                        q=slope(v[ti-48]*zz[ti],w[ti])
                        if k=='conditioned':base[direction+'_lag48_'+k]=q
                        views.setdefault(cut,{}).setdefault('other',{})[direction+'_'+k]=q
                    base[direction+'_lag48_unconditioned']=slope(v[ti-48],w[ti])
                    for c in (-1,1):
                        sel=z[ti]==c;base[direction+'_Z'+str(c)]=slope(v[ti-48][sel],w[ti][sel])
                views.setdefault(cut,{}).update({'base':base,'features':features,'measurements':obs})
            rows.append({'group':g,'mechanism':mech,'mode':mode,'views':views,'blocks':blocks,'target':target})
        d,h,i=[rows[-5+MODES.index(k)] for k in ('D','H','I')]
        assert d['views']==h['views']==i['views'] and d['blocks']==h['blocks']==i['blocks'];checks['all_prefix_alias_exact']+=2
        # pre-event D and N truly equal both channels; demonstrates absent information.
        assert d['views'][192]==rows[-1]['views'][192];checks['pre_event_D_N_exact']+=1
    return rows,inter,checks,len(cache),{k:dict(v) for k,v in idc.items()},dict(mx)
def why(rows,m,ident):
    out={}; tests=[];opps=defaultdict(Counter);dose=defaultdict(list);check=Counter()
    # Paired controlled counterfactual: driver block4 (192:240) and response block5 (240:288), baseline prior block3.
    for mech in MECH:
        pairs=[]
        for i in range(15,30):
            if MECH[i%3]!=mech:continue
            r0=rows[i*5+MODES.index('N')];r=rows[i*5+MODES.index('D')];pairs.append((r,r0))
        for f,j in [('X',4),('Y',5)]:
            key=mech+'_'+f
            for n in m.NAMES:
                signs=[];dd=[];categories=Counter();miss=0
                for a,b in pairs:
                    p0=a['blocks'][f][3][n];p1=b['blocks'][f][3][n]
                    va=a['blocks'][f][j][n];vb=b['blocks'][f][j][n]
                    assert p0==p1
                    if num(p0) and num(p1) and num(va) and num(vb):
                        q=(va-p0)-(vb-p1)
                        assert abs(q-(va-vb))<=1e-10*max(1,abs(q),abs(va-vb));check['paired_DID_identity']+=1
                    if num(va) and num(vb):
                        dd.append(float(va-vb));signs.append(ds(vb,va))
                    elif isinstance(va,str) and isinstance(vb,str):
                        categories['changed' if va!=vb else 'same']+=1
                    else:miss+=1
                up=signs.count(1);down=signs.count(-1);p=float(binomtest(up,up+down,.5).pvalue) if up+down else 1.
                rec={'n':len(pairs),'up':up,'down':down,'unresolved_delta':signs.count(0),'missing':miss,'categories':dict(categories),'median_DID':float(np.median(dd)) if dd else None,'p_sign':p}
                name=key+'_'+n;out[name]=rec;tests.append((p,name))
            for a,b in pairs:
                v=a['blocks'][f][j];w=b['blocks'][f][j]
                signs={n:ds(w[n],v[n]) for n in m.NAMES};linked={frozenset((aa,bb)) for aa,bb,k,c in EXACT if ident[aa+'__'+bb].get('tested',0)>0 and ident[aa+'__'+bb].get('fail',0)==0}
                if frozenset(('SpectralDimensionBruteInfo','SpectralBeta')) in linked and frozenset(('SpectralDimension','SpectralDimensionBruteInfo')) in linked:linked.add(frozenset(('SpectralDimension','SpectralBeta')))
                for n,k in itertools.combinations(signs,2):
                    s,t=signs[n],signs[k]
                    if not s or not t:continue
                    opps[key]['co_moving_resolved_pairs']+=1
                    if s*t<0:
                        opps[key]['opposite_pairs']+=1
                        opps[key]['opposite_exact_listed']+=int(frozenset((n,k)) in linked)
                    else:opps[key]['same_sign_pairs']+=1
    # Holm with all 174 tests, unavailable p=1.
    assert len(tests)==174
    prev=0.
    for i,(p,k) in enumerate(sorted(tests)):
        adj=max(prev,min(1.,p*(174-i)));out[k]['p_Holm']=adj;prev=adj
    return {'tests':out,'test_count':174,'holm_pass':sum(v['p_Holm']<=.05 for v in out.values()),
            'opposition_by_mechanism_flow':{k:dict(v) for k,v in opps.items()},'checks':dict(check)}
def cascade(rows,m):
    dev=[r for r in rows if r['group']<15 and r['mode']=='N'];th={}
    for f,n in itertools.product(('X','Y'),m.NAMES):
        v=[abs(d) for r in dev for j in range(4,8) if num(d:=delta(r['blocks'][f][3][n],r['blocks'][f][j][n]))]
        th[(f,n)]=float(np.quantile(v,.95)) if len(v)>=8 else None
    out=defaultdict(Counter)
    for r in rows:
        if r['group']<15:continue
        mode=r['mode'];key=mode+'_'+r['mechanism'];first={}
        for f,n in itertools.product(('X','Y'),m.NAMES):
            q=th[(f,n)];a=r['blocks'][f][3][n];first[(f,n)]=None
            if not num(a) or q is None:continue
            for j in range(4,8):
                d=delta(a,r['blocks'][f][j][n])
                if num(d) and abs(d)>q:first[(f,n)]=j;break
        for n in m.NAMES:
            a,b=first['X',n],first['Y',n]
            if a is None or b is None:out[key]['incomplete']+=1;continue
            lag=b-a;out[key]['complete']+=1;out[key]['X_lead']+=int(lag>0);out[key]['Y_lead']+=int(lag<0);out[key]['tie']+=int(lag==0);out[key]['lag+1']+=int(lag==1);out[key]['lag-1']+=int(lag==-1)
    return {k:dict(v) for k,v in out.items()}
def scores(rows,m,ident):
    tr=[i for i,r in enumerate(rows) if r['group']<10];cal=[i for i,r in enumerate(rows) if 10<=r['group']<15];dev=[i for i,r in enumerate(rows) if r['group']<15];held=[i for i,r in enumerate(rows) if r['group']>=15]
    primary=240
    viewrows=lambda cut:[{'base':r['views'][cut]['base'],'features':r['views'][cut]['features']} for r in rows]
    base=list(viewrows(primary)[0]['base']);names=lambda ns:[f+'_'+str(k)+'_'+n+'_'+tp for f in ('X','Y') for k in SCALES for n in ns for tp in ('value','delta')]
    var={'BASE':base}
    for j in range(1,5):
        for ss in itertools.combinations(m.FAMILIES,j):var['+'.join(ss)]=base+names([n for f in ss for n in m.FAMILIES[f]])
    for n in m.NAMES:var['IND_'+n]=base+names([n])
    exact=all(v.get('tested',0) and not v.get('fail',0) for v in ident.values())
    if exact:var['DEP_PRUNED']=base+names([n for n in m.NAMES if n not in RED])+[k+'_mask' for k in names(RED)]
    def model(t):return LogisticRegression(C=.1,max_iter=1000,random_state=120) if t=='LR' else ExtraTreesClassifier(n_estimators=96,min_samples_leaf=4,max_features=1.,random_state=120,n_jobs=1)
    ac={k:m.features(viewrows(primary),tr,cal,cols)[:2] for k,cols in var.items()}
    out={};selecteds=set()
    for q in rows[0]['target']:
        out[q]={};y=np.array([r['target'][q] for r in rows])
        for typ in ('LR','ET'):
            loss={}
            for k,(x,z) in ac.items():
                f=model(typ);f.fit(x,y[tr]);p=f.predict_proba(z)[:,1];loss[k]=float(np.mean((p-y[cal])**2))
            sel=min(loss,key=lambda k:(loss[k],k));selecteds.add(sel);out[q][typ]={'CAL_240_all_variants':loss,'selected_CAL_240':sel,'HELD':{}}
    use={'BASE','C2+C3+C5+C6'}|selecteds
    if exact:use.add('DEP_PRUNED')
    for cut in CUTOFFS:
        hx={k:m.features(viewrows(cut),dev,held,var[k])[:2] for k in use}
        for q in rows[0]['target']:
            y=np.array([r['target'][q] for r in rows])
            for typ in ('LR','ET'):
                rec=out[q][typ];sel=rec['selected_CAL_240'];ks={'BASE','C2+C3+C5+C6',sel}
                if exact:ks.add('DEP_PRUNED')
                vals={}
                for k in sorted(ks):
                    x,z=hx[k];f=model(typ);f.fit(x,y[dev]);p=f.predict_proba(z)[:,1]
                    dif=max(abs(p[i]-p[j]) for off in range(0,len(p),5) for i,j in ((off,off+2),(off,off+3)))
                    assert dif<1e-12
                    vals[k]={'Brier':float(np.mean((p-y[held])**2)),'accuracy':float(np.mean((p>=.5)==y[held])),'alias_probability_difference':float(dif)}
                rec['HELD'][str(cut)]=vals
    return out,exact
def main():
    p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--s116-code',required=True);p.add_argument('--output',required=True);p.add_argument('--private-output');a=p.parse_args()
    assert sha(a.core)==CORE_SHA;core=imp('s120core',a.core);m=imp('s116helper2',a.s116_code)
    rows,inter,checks,unique,ident,mx=gather(core,m);awhy=why(rows,m,ident);casc=cascade(rows,m);res,exact=scores(rows,m,ident)
    h=[x for x in inter if x['group']>=15];ctx={}
    for cut in CUTOFFS:
        keys=rows[0]['views'][cut]['other'].keys()
        ctx[str(cut)]={mode:{k:float(np.median([r['views'][cut]['other'][k] for r in rows if r['group']>=15 and r['mode']==mode])) for k in keys} for mode in MODES}
    agg={'seed':SEED,'core_sha256':CORE_SHA,'s116_code_sha256':sha(a.s116_code),'protocol_sha256':sha(Path(__file__).with_name('PROTOCOL.md')),
         'worlds':len(rows),'dev_groups':15,'held_groups':15,'semantic_battery_requests':len(rows)*2*(8+2*3*4),'batteries_unique':unique,
         'checks':dict(checks),'identities':ident,'identity_max_error':mx,'dependency_pruned':exact,'why':awhy,'cascade':casc,'model_results':res,'conditioned_by_prefix':ctx,
         'null_collider_conditioned_median':float(np.median([x['collider_coef'] for x in h])),
         'null_unconditioned_median':float(np.median([x['null_uncond'] for x in h])),
         'source_scope':'synthetic only, C9/C10 conditional instrument/acquisition witnesses, no physical certification or reference4'}
    js(a.output,agg)
    if a.private_output:js(a.private_output,{'rows':rows,'interventions':inter})
if __name__=='__main__':main()
