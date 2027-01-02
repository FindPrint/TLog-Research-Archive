#!/usr/bin/env python3
"""S119-B synthetic estimator networks; observation versus intervention."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import argparse,itertools,math,hashlib,json,sys,warnings,importlib.util
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
SEED=1190201; CORE_SHA='4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a'
MODES=('D','R','H','I','N');SCALES=(48,96,192)
EXACT=[('Hurst','DFA_Dim',-1.,2.),('SpectralDimensionBruteInfo','SpectralBeta',-.5,2.5),
       ('SpectralDimension','SpectralDimensionBruteInfo',1.,0.)]
REDUNDANT=('Hurst','SpectralDimensionBruteInfo','SpectralDimension')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def js(p,v):Path(p).write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def imp(name,p):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def ar(e,changed):
    x=np.zeros(len(e))
    for t in range(len(e)):
        rho=.8 if changed and t>=192 else .2
        x[t]=rho*(x[t-1] if t else 0)+math.sqrt(1-rho*rho)*e[t]
    if changed:x[192:]*=1.5
    return x
def slope(x,y):
    a=x-x.mean();b=y-y.mean();den=a@a
    return float(a@b/den) if den>0 and len(x)>=3 else None
def delta(a,b):
    if a is None or b is None:return None
    if isinstance(a,str) and isinstance(b,str):return a+'->'+b
    if isinstance(a,(float,int)) and isinstance(b,(float,int)):return float(b-a)
    return None
def num(v):return isinstance(v,(float,int))
def gather(core,m):
    rng=np.random.default_rng(SEED);cache={};rows=[];checks=Counter();inter=[];ident=defaultdict(Counter);maxres=defaultdict(float)
    def battery(a):
        key=hashlib.sha256(a.tobytes()).hexdigest()
        if key not in cache:
            with warnings.catch_warnings():
                warnings.simplefilter('ignore');r=core.s57_qualified_battery(a,backend='f3',order='ordered_time',dt=1.,clock_provenance='synthetic ordered time, sample cadence 1')
            assert set(r['fields'])==set(m.NAMES)
            cache[key]={k:v['value'] if v['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY') else None for k,v in r['fields'].items()}
            vv=cache[key]
            for a0,b0,k,c in EXACT:
                nam=a0+'__'+b0;aa,bb=vv[a0],vv[b0]
                if not (num(aa) and num(bb)):ident[nam]['not_jointly_available']+=1;continue
                er=abs(aa-(k*bb+c));maxres[nam]=max(maxres[nam],float(er))
                ident[nam]['tested']+=1;ident[nam]['pass' if er<=1e-10 else 'fail']+=1
        return cache[key]
    for g in range(32):
        e,n,e0,e1,collnoise=rng.standard_normal((5,384));u=ar(e,True);z=rng.choice([-1.,1.],384);perm=z[rng.permutation(len(z))]
        resp=.6*n;resp[48:]+=.9*z[48:]*u[:-48]
        nullx=ar(e0,False);nully=ar(e1,False)
        # Paired do impulse for physically distinct mechanisms (static exogenous copy under H, measurement gain under I).
        zz=z[248];a_plus=.6*n[248]+.9*zz;a_minus=.6*n[248]-.9*zz
        eff=float((a_plus-a_minus)/2);assert abs(eff-.9*zz)<1e-12
        checks['paired_system_and_sensor_intervention']+=1
        inter.append({'group':g,'z_response':float(zz),'D_X_to_Y_latent':eff,'R_Y_to_X_latent':eff,
                      'H_X_to_Y_latent':0.,'I_X_to_Y_latent':0.,'I_X_to_Y_observed':eff,
                      'sensor_gain_removal_D':0.,'sensor_gain_removal_I_effect':eff})
        for mode in MODES:
            x,y=(resp,u) if mode=='R' else (nullx,nully) if mode=='N' else (u,resp)
            base={};lagtable={};fields={};scaleviews={};blocks={}
            # common valid support t>=64 makes each lag comparable
            post=np.arange(240,384);qz=z[post]
            for direct,(a,b) in [('XY',(x,y)),('YX',(y,x))]:
                fits={}
                for k in (0,16,32,48,64):
                    v=slope(a[post-k]*qz,b[post]);base[direct+'_lag'+str(k)]=v;fits[k]=v
                lagtable[direct]=fits
                base[direct+'_unconditioned48']=slope(a[post-48],b[post])
                base[direct+'_perm48']=slope(a[post-48]*perm[post],b[post])
                for c in (-1,1):
                    mask=qz==c;base[direct+'_context'+str(c)]=slope(a[post-48][mask],b[post][mask])
            if mode=='N':
                collider=x+y+collnoise;A=np.column_stack((np.ones(384),x,collider));base['collider_control_only']=0. # witness not predictor
                collider_coef=float(np.linalg.lstsq(A,y,rcond=None)[0][1])
                collider_uncond=slope(x,y)
            else:collider_coef=None;collider_uncond=None;base['collider_control_only']=0.
            for f,a in [('X',x),('Y',y)]:
                blocks[f]=[battery(a[i:i+48]) for i in range(0,384,48)]
                for sc in SCALES:
                    pre=a[192-sc:192];pos=a[192:192+sc]
                    bp=battery(pre);bq=battery(pos);deltas={}
                    for h,v in [('pre',pre),('post',pos)]:
                        tag=f+str(sc)+h
                        base[tag+'_sd']=float(np.std(v));base[tag+'_lag1']=slope(v[:-1],v[1:]);base[tag+'_max']=float(np.max(abs(v)))
                    for n in m.NAMES:
                        v,w=bp[n],bq[n];dd=delta(v,w);deltas[n]=dd
                        for k,val in [('pre',v),('post',w),('delta',dd)]:
                            fields[f+'_'+str(sc)+'_'+n+'_'+k]=val
                            if n in REDUNDANT:fields[f+'_'+str(sc)+'_'+n+'_'+k+'_mask']=float(val is not None)
                    scaleviews[f+str(sc)]=deltas
            ylab={'OBS_XY':int(mode in ('D','H','I')),'OBS_YX':int(mode=='R'),
                  'PHYS_XY':int(mode=='D'),'PHYS_YX':int(mode=='R')}
            rows.append({'group':g,'mode':mode,'base':base,'features':fields,'scale_deltas':scaleviews,'blocks':blocks,'lagtable':lagtable,
                         'collider_coef':collider_coef,'collider_unconditional':collider_uncond,'target':ylab})
        for a,b in [('D','H'),('D','I')]:
            r1=rows[-5+MODES.index(a)];r2=rows[-5+MODES.index(b)]
            assert r1['base']==r2['base'] and r1['features']==r2['features'] and r1['blocks']==r2['blocks']
            checks['all_scales_all_29_exact_alias']+=1
    return rows,inter,checks,len(cache),{k:dict(v) for k,v in ident.items()},dict(maxres)
def networks(rows,m,ident):
    # Qualify exact opposition only if identity demonstrated on all jointly available inputs.
    reliable=[(a,b) for a,b,k,c in EXACT if ident[a+'__'+b].get('tested',0)>0 and ident[a+'__'+b].get('fail',0)==0]
    link={frozenset((a,b)) for a,b in reliable}
    # SpectralDimension and SpectralBeta are a transitive exact identity on simultaneous support.
    if frozenset(('SpectralDimension','SpectralDimensionBruteInfo')) in link and frozenset(('SpectralDimensionBruteInfo','SpectralBeta')) in link:
        link.add(frozenset(('SpectralDimension','SpectralBeta')))
    th={};bt={};out=defaultdict(Counter);casc=defaultdict(Counter);field_edges=defaultdict(Counter)
    nul=[r for r in rows if r['group']<16 and r['mode']=='N'];held=[r for r in rows if r['group']>=16]
    for fs in rows[0]['scale_deltas']:
        for n in m.NAMES:
            v=[abs(r['scale_deltas'][fs][n]) for r in nul if num(r['scale_deltas'][fs][n])]
            th[(fs,n)]=float(np.quantile(v,.95)) if len(v)>=8 else None
    for f in ('X','Y'):
        for n in m.NAMES:
            vv=[abs(d) for r in nul for j in range(4,8) if num(d:=delta(r['blocks'][f][3][n],r['blocks'][f][j][n]))]
            bt[(f,n)]=float(np.quantile(vv,.95)) if len(vv)>=8 else None
    for r in held:
        mode=r['mode']
        for fs,ds in r['scale_deltas'].items():
            tag=mode+'_'+fs
            signs={}
            for n,v in ds.items():
                th0=th[(fs,n)]
                if not num(v) or th0 is None:out[tag]['not_numeric_or_threshold']+=1;continue
                signs[n]=1 if v>th0 else -1 if v< -th0 else 0
            for a,b in itertools.combinations(signs,2):
                sa,sb=signs[a],signs[b]
                if not sa or not sb:continue
                out[tag]['co_crossing_pairs']+=1
                if sa*sb<0:
                    out[tag]['opposite_pairs']+=1
                    if frozenset((a,b)) in link:out[tag]['opposite_exact_identity_pairs']+=1
                    else:out[tag]['opposite_not_explained_by_listed_identity']+=1
        first={}
        for f in ('X','Y'):
            for n in m.NAMES:
                q=bt[(f,n)];a=r['blocks'][f][3][n]
                first[(f,n)]=None
                if not num(a) or q is None:continue
                for j in range(4,8):
                    v=delta(a,r['blocks'][f][j][n])
                    if num(v) and abs(v)>q:first[(f,n)]=j;break
        # Same-field cross-flow sequence and full directed network of fields; no claim of causal order.
        for n in m.NAMES:
            a,b=first['X',n],first['Y',n]
            if a is None or b is None:casc[mode]['same_field_incomplete']+=1;continue
            lag=b-a;casc[mode]['same_field_pairs']+=1;casc[mode]['same_field_X_lead']+=int(lag>0);casc[mode]['same_field_Y_lead']+=int(lag<0);casc[mode]['same_field_tie']+=int(lag==0)
            casc[mode]['same_field_exact_lag_one_X_to_Y']+=int(lag==1);casc[mode]['same_field_exact_lag_one_Y_to_X']+=int(lag==-1)
        for n,k in itertools.product(m.NAMES,m.NAMES):
            a,b=first['X',n],first['Y',k]
            if a is None or b is None:continue
            lag=b-a;d=field_edges[n+'->'+k];d['co_crossing_pairs']+=1
            casc[mode]['all_pairs_available']+=1
            casc[mode]['all_pairs_X_lead']+=int(lag>0);casc[mode]['all_pairs_Y_lead']+=int(lag<0);casc[mode]['all_pairs_tie']+=int(lag==0)
            d['X_lead']+=int(lag>0);d['Y_lead']+=int(lag<0);d['tie']+=int(lag==0)
    return {'verified_identity_pairs':[sorted(x) for x in sorted(link,key=lambda s:sorted(s))],
            'oppositions_by_mode_flux_scale':{k:dict(v) for k,v in out.items()},'cascades_by_mode':{k:dict(v) for k,v in casc.items()},
            'cross_field_edges_pooled_descriptive_only':{k:dict(v) for k,v in field_edges.items()}}
def scores(rows,m,ident):
    tr=[i for i,r in enumerate(rows) if r['group']<12];cal=[i for i,r in enumerate(rows) if 12<=r['group']<16];dev=[i for i,r in enumerate(rows) if r['group']<16];held=[i for i,r in enumerate(rows) if r['group']>=16]
    base=list(rows[0]['base']);names=lambda ns:[f+'_'+str(s)+'_'+n+'_'+k for f in ('X','Y') for s in SCALES for n in ns for k in ('pre','post','delta')]
    variants={'BASE':base}
    for i in range(1,5):
        for v in itertools.combinations(m.FAMILIES,i):variants['+'.join(v)]=base+names([n for k in v for n in m.FAMILIES[k]])
    for n in m.NAMES:variants['IND_'+n]=base+names([n])
    valid=all(v.get('tested',0)>0 and v.get('fail',0)==0 for v in ident.values())
    if valid:variants['DEPENDENCY_PRUNED']=base+names([n for n in m.NAMES if n not in REDUNDANT])+[k+'_mask' for k in names(REDUNDANT)]
    xcal={k:m.features(rows,tr,cal,v)[:2] for k,v in variants.items()}
    xheld={k:m.features(rows,dev,held,v)[:2] for k,v in variants.items()}
    def model(typ):return LogisticRegression(C=.1,max_iter=1000,random_state=119) if typ=='LR' else ExtraTreesClassifier(n_estimators=96,min_samples_leaf=4,max_features=1.,random_state=119,n_jobs=1)
    out={}
    for q in rows[0]['target']:
        y=np.asarray([r['target'][q] for r in rows]);out[q]={}
        for typ in ('LR','ET'):
            loss={}
            for k,(x,z) in xcal.items():
                mod=model(typ);mod.fit(x,y[tr]);pred=mod.predict_proba(z)[:,1];loss[k]=float(np.mean((y[cal]-pred)**2))
            selected=min(loss,key=lambda k:(loss[k],k));res={}
            ks={'BASE','C2+C3+C5+C6',selected}
            if valid:ks.add('DEPENDENCY_PRUNED')
            for k in sorted(ks):
                x,z=xheld[k];mod=model(typ);mod.fit(x,y[dev]);pred=mod.predict_proba(z)[:,1]
                alias=max(abs(pred[i]-pred[j]) for off in range(0,len(held),5) for i,j in ((off,off+2),(off,off+3)))
                assert alias<1e-12
                res[k]={'Brier':float(np.mean((y[held]-pred)**2)),'accuracy':float(np.mean((pred>=.5)==y[held])),'alias_probability_maxdiff':float(alias)}
            out[q][typ]={'CAL_Brier':loss,'selected_DEV':selected,'HELD':res}
    return out,valid
def main():
    p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--s116-code',required=True);p.add_argument('--output',required=True);p.add_argument('--private-output');a=p.parse_args()
    assert sha(a.core)==CORE_SHA;core=imp('s119core',a.core);m=imp('s119helper',a.s116_code)
    rows,inter,checks,unique,ident,maxres=gather(core,m);net=networks(rows,m,ident);res,valid=scores(rows,m,ident)
    held=[r for r in rows if r['group']>=16];lag={}
    for mode in MODES:
        rr=[r for r in held if r['mode']==mode];sl='YX' if mode=='R' else 'XY'
        lag[mode]={'max_lag48_count':sum(max(r['lagtable'][sl],key=lambda k:abs(r['lagtable'][sl][k]))==48 for r in rr),
          'correct_observable_direction_count':sum(abs(r['base'][sl+'_lag48'])>abs(r['base'][('YX' if sl=='XY' else 'XY')+'_lag48']) for r in rr),
          'conditional_lag48_median':float(np.median([r['base'][sl+'_lag48'] for r in rr])),
          'unconditioned_lag48_median':float(np.median([r['base'][sl+'_unconditioned48'] for r in rr])),
          'permuted_context_lag48_median':float(np.median([r['base'][sl+'_perm48'] for r in rr])),
          'context_negative_median':float(np.median([r['base'][sl+'_context-1'] for r in rr])),
          'context_positive_median':float(np.median([r['base'][sl+'_context1'] for r in rr]))}
        if mode=='N':
            lag[mode]['collider_conditioned_median']=float(np.median([r['collider_coef'] for r in rr]));lag[mode]['collider_unconditional_median']=float(np.median([r['collider_unconditional'] for r in rr]))
    agg={'seed':SEED,'core_sha256':CORE_SHA,'protocol_sha256':sha(Path(__file__).with_name('PROTOCOL.md')),'s116_code_sha256':sha(a.s116_code),
         'worlds':len(rows),'dev_groups':16,'held_groups':16,'battery_requests_semantic':len(rows)*2*(8+2*3),'batteries_unique':unique,
         'identity_results':ident,'identity_max_residual':maxres,'dependency_pruned_executed':valid,
         'network':net,'lag_observation':lag,'checks':dict(checks),'model_results':res,
         'physical_reference4_not_tested':True,'real_causality_not_established':True}
    js(a.output,agg)
    if a.private_output:js(a.private_output,{'rows':rows,'interventions':inter})
if __name__=='__main__':main()
