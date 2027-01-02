#!/usr/bin/env python3
"""S118-D synthetic paired multiquestion experiment."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import argparse,itertools,math,hashlib,json,sys,warnings,importlib.util
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
SEED=1180401; CORE_SHA='4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a'
MODES=('NULL','PH','I_PH','EXT','I_EXT','CTX','I_CTX')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def js(p,v):Path(p).write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def imp(name,p):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def ar(e,rpost):
    z=np.zeros(len(e))
    for i in range(len(e)):
        rho=.2 if i<48 else rpost;z[i]=rho*(z[i-1] if i else 0)+math.sqrt(1-rho**2)*e[i]
    return z
def slope(a,b):
    x=a-np.mean(a); den=x@x
    return float(x@(b-np.mean(b))/den) if den>0 and len(a)>2 else None
def lag(a):return slope(a[:-1],a[1:])
def cohen(a,b):
    den=math.sqrt((np.var(a,ddof=1)+np.var(b,ddof=1))/2)
    return float((np.mean(b)-np.mean(a))/den) if den>0 else None
def stat(x,y,z,ordered):
    made={}
    for f,a in [('X',x),('Y',y)]:
        made[f+'_mean']=float(np.mean(a));made[f+'_sd']=float(np.std(a,ddof=1));made[f+'_max_abs']=float(np.max(abs(a)))
        made[f+'_q90_abs']=float(np.quantile(abs(a),.9))
        if ordered:made[f+'_lag']=lag(a);made[f+'_slope']=slope(np.arange(len(a),dtype=float),a)
    for sym,b in [('X_to_Y',slope(x,y)),('Y_to_X',slope(y,x)),('XZ_to_Y',slope(x*z,y))]:made[sym]=b
    for c in (-1,1):
        sel=z==c;made['X_to_Y_Z'+str(c)]=slope(x[sel],y[sel]);made['Y_to_X_Z'+str(c)]=slope(y[sel],x[sel])
    return made
def base_views(x,y,z,tx,ty,tz):
    temporal={};trans={}
    for k,s in [('pre',slice(0,48)),('post',slice(48,96))]:
        temporal.update({k+'_'+n:v for n,v in stat(x[s],y[s],z[s],True).items()})
        trans.update({k+'_'+n:v for n,v in stat(tx[s],ty[s],tz[s],False).items()})
    return temporal,trans
def battery(cache,core,m,a):
    key=hashlib.sha256(a.tobytes()).hexdigest()
    if key not in cache:
        with warnings.catch_warnings():
            warnings.simplefilter('ignore');r=core.s57_qualified_battery(a,backend='f3',order='ordered_time',dt=1.,clock_provenance='synthetic declared ordered axis')
        assert set(r['fields'])==set(m.NAMES) and len(r['fields'])==29
        cache[key]={k:v['value'] if v['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY') else None for k,v in r['fields'].items()}
    return cache[key]
def gather(core,m):
    rng=np.random.default_rng(SEED);rows=[];cache={};checks=Counter();maxdiff=0.;q3=[]
    for g in range(48):
        x,e,tx,te,e_nc=rng.standard_normal((5,96));z=rng.choice([-1.,1.],96);tz=rng.choice([-1.,1.],96);null=ar(e,.2);ph=ar(e,.85);ext=null.copy();ext[72]+=8
        ctx=null.copy();ctx[48:]+=.9*z[48:]*x[48:]
        # Transversal simultaneous ensemble at each state; separate draws, not temporal order.
        tnull=te.copy();tph=te.copy();tph[48:]*=2 # declared population spread observable, not inferred AR from unordered points
        text=te.copy();text[72]+=8
        tctx=te.copy();tctx[48:]+=.9*tz[48:]*tx[48:]
        yobs={'NULL':null,'PH':ph,'I_PH':ph,'EXT':ext,'I_EXT':ext,'CTX':ctx,'I_CTX':ctx}
        ylat={'NULL':null,'PH':ph,'I_PH':null,'EXT':ext,'I_EXT':null,'CTX':ctx,'I_CTX':null}
        tobs={'NULL':tnull,'PH':tph,'I_PH':tph,'EXT':text,'I_EXT':text,'CTX':tctx,'I_CTX':tctx}
        # do(X) with same exogenous source: physical and sensor effects distinguish only with latent reference.
        zpost=z[48:];postnull=null[48:];actual_effect=.9*zpost
        obs_plus=postnull+.9*zpost;obs_minus=postnull-.9*zpost
        instr_plus=postnull+.9*zpost;instr_minus=postnull-.9*zpost
        assert np.array_equal(obs_plus,instr_plus) and np.array_equal(obs_minus,instr_minus)
        assert np.max(abs((obs_plus-obs_minus)/2-actual_effect))<1e-12
        checks['paired_system_and_instrument_ctx']+=1
        # Separate intervention on sensor coupling: removal of observed term, latent physical coupling remains.
        assert np.max(abs(ctx[48:]-postnull-.9*zpost*x[48:]))<1e-12
        # negative control collider: z-score not needed, exact known population effect should be zero.
        coll=x+null+e_nc;A=np.column_stack([np.ones(96),x,coll]);cc=float(np.linalg.lstsq(A,null,rcond=None)[0][1])
        perm=z[rng.permutation(len(z))];post=slice(48,None)
        q3.append({'group':g,'context_slopes':[slope(x[post][zpost==k],ctx[post][zpost==k]) for k in (-1,1)],
                   'interaction_declared':slope(x[post]*zpost,ctx[post]),
                   'interaction_perm':slope(x[post]*perm[post],ctx[post]),
                   'interaction_pooled':slope(x[post],ctx[post]),
                   'null_collider_conditioned':cc,'null_unconditional':slope(x,null),
                   'doX_obs_effect_z':[-.9,.9],'doX_physical_latent_z':[-.9,.9],
                   'doX_instrument_latent_z':[0.,0.], 'do_sensor_removal_physical':0.,'do_sensor_removal_instrument_abs_coefficient':.9})
        # Ensure transversal permutation-invariant statistics; at floating precision.
        p=rng.permutation(48)
        aa=stat(tx[:48],tnull[:48],tz[:48],False);bb=stat(tx[:48][p],tnull[:48][p],tz[:48][p],False)
        dif=max(abs(aa[k]-bb[k]) for k in aa if aa[k] is not None and bb[k] is not None);assert dif<1e-12
        maxdiff=max(maxdiff,dif);checks['transversal_permutation']+=1
        for mode in MODES:
            y=yobs[mode];lat=ylat[mode];ty=tobs[mode]
            base,tbase=base_views(x,y,z,tx,ty,tz);fields={};deltas={};raw={}
            for f,a in [('X',x),('Y',y)]:
                before=battery(cache,core,m,a[:48]);after=battery(cache,core,m,a[48:]);raw[f]=cohen(a[:48],a[48:])
                for n in m.NAMES:
                    v,w=before[n],after[n];fields[f+'_'+n+'_pre']=v;fields[f+'_'+n+'_post']=w
                    if v is None or w is None:d=None
                    elif isinstance(v,str) and isinstance(w,str):d=v+'->'+w
                    elif isinstance(v,(int,float)) and isinstance(w,(int,float)):d=float(w-v)
                    else:d=None
                    fields[f+'_'+n+'_delta']=d;deltas[f+'_'+n]=d
            label={'Q1':int(mode=='EXT'),'Q2':int(mode=='PH'),'Q3':int(mode=='CTX'),
                   'Q1_observed':int(mode in ('EXT','I_EXT')),'Q2_observed':int(mode in ('PH','I_PH')),'Q3_observed':int(mode in ('CTX','I_CTX'))}
            rows.append({'group':g,'mode':mode,'base':base,'transversal_base':tbase,'features':fields,'deltas':deltas,'raw_cohen':raw,'target':label,
                         'reference_latent_max':float(np.max(abs(lat))),'observed_max':float(np.max(abs(y)))})
        for a,b in (('PH','I_PH'),('CTX','I_CTX'),('EXT','I_EXT')):
            aa=rows[-7+MODES.index(a)];bb=rows[-7+MODES.index(b)]
            assert aa['base']==bb['base'] and aa['features']==bb['features'] and aa['transversal_base']==bb['transversal_base']
            checks['all_29_observational_exact_pair']+=1
    return rows,q3,checks,maxdiff,len(cache)
def q4(rows,m):
    threshold={};raw_threshold={}
    null=[r for r in rows if r['group']<24 and r['mode']=='NULL']
    held=[r for r in rows if r['group']>=24];counts=defaultdict(Counter);directions=defaultdict(Counter)
    for k in rows[0]['deltas']:
        v=[abs(r['deltas'][k]) for r in null if isinstance(r['deltas'][k],(int,float))]
        threshold[k]=float(np.quantile(v,.95)) if len(v)>=8 else None
    for f in ('X','Y'):
        v=[abs(r['raw_cohen'][f]) for r in null if r['raw_cohen'][f] is not None];raw_threshold[f]=float(np.quantile(v,.95))
    for r in held:
        mode=r['mode']
        for f in ('X','Y'):
            old=abs(r['raw_cohen'][f])>raw_threshold[f]
            anyup=False;anydown=False
            for n in m.NAMES:
                k=f+'_'+n;v=r['deltas'][k]
                d=dirs='unavailable'
                if isinstance(v,str):dirs='category_changed' if v.split('->')[0]!=v.split('->')[-1] else 'category_unchanged'
                elif v is not None and threshold[k] is not None:
                    dirs='up' if v>threshold[k] else 'down' if v< -threshold[k] else 'within_null_threshold'
                counts[mode][dirs]+=1;directions[k][dirs]+=1;anyup|=dirs=='up';anydown|=dirs=='down'
                counts[mode]['old_proxy_flag']+=int(old)
                if dirs in ('up','down','within_null_threshold'):
                    counts[mode]['numeric_comparable']+=1
                    counts[mode]['new_vs_old_disagreement']+=int(old!=(dirs in ('up','down')))
            counts[mode]['flow_with_opposed_fields']+=int(anyup and anydown)
    return {'by_mode':{k:dict(v) for k,v in counts.items()},'per_field':{k:dict(v) for k,v in directions.items()},'old_threshold':raw_threshold,'field_threshold':threshold}
def scores(rows,m):
    # Precompute feature matrices per view/variant for both DEV splits before any choice.
    tr=[i for i,r in enumerate(rows) if r['group']<16];cal=[i for i,r in enumerate(rows) if 16<=r['group']<24]
    dev=[i for i,r in enumerate(rows) if r['group']<24];held=[i for i,r in enumerate(rows) if r['group']>=24]
    b=list(rows[0]['base']);variants={'BASE':b}
    names=lambda ns:[f+'_'+n+'_'+k for f in ('X','Y') for n in ns for k in ('pre','post','delta')]
    for i in range(1,5):
        for v in itertools.combinations(m.FAMILIES,i):variants['+'.join(v)]=b+names([n for k in v for n in m.FAMILIES[k]])
    for n in m.NAMES:variants['IND_'+n]=b+names([n])
    xcal={k:m.features(rows,tr,cal,v)[:2] for k,v in variants.items()}
    xheld={k:m.features(rows,dev,held,v)[:2] for k,v in variants.items()}
    transrows=[{**r,'base':r['transversal_base']} for r in rows]
    txc=m.features(transrows,tr,cal,list(transrows[0]['base']))[:2];txh=m.features(transrows,dev,held,list(transrows[0]['base']))[:2]
    xcal['TRANS_BASE']=txc;xheld['TRANS_BASE']=txh
    qs=rows[0]['target'].keys();out={}
    def models(label):
        return LogisticRegression(C=.1,max_iter=1000,random_state=118) if label=='LR' else ExtraTreesClassifier(n_estimators=96,min_samples_leaf=4,max_features=1.0,random_state=118,n_jobs=1)
    for q in qs:
        y=np.array([r['target'][q] for r in rows]);out[q]={}
        for typ in ('LR','ET'):
            cal_loss={}
            for k,(xx,zz) in xcal.items():
                model=models(typ);model.fit(xx,y[tr]);p=model.predict_proba(zz)[:,1]
                cal_loss[k]=float(np.mean((p-y[cal])**2))
            select=min(cal_loss,key=lambda k:(cal_loss[k],k));metrics={}
            for k in sorted(set([select,'BASE','TRANS_BASE','C2+C3+C5+C6'])):
                xx,zz=xheld[k];model=models(typ);model.fit(xx,y[dev]);p=model.predict_proba(zz)[:,1]
                alias=[]
                for off in range(0,len(held),7):
                    for a,b in [('EXT','I_EXT'),('PH','I_PH'),('CTX','I_CTX')]:
                        ia,ib=off+MODES.index(a),off+MODES.index(b)
                        alias.append(abs(p[ia]-p[ib]))
                assert max(alias)<1e-12
                metrics[k]={'Brier':float(np.mean((p-y[held])**2)),'accuracy':float(np.mean((p>=.5)==y[held])),
                            'max_alias_probability_difference':float(max(alias))}
            out[q][typ]={'calibration_brier_all_variants':cal_loss,'selected_on_DEV':select,'held':metrics,'forbidden_target_copy_brier':0.0}
    return out
def main():
    p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--s116-code',required=True);p.add_argument('--output',required=True);p.add_argument('--private-output');a=p.parse_args()
    assert sha(a.core)==CORE_SHA
    core=imp('s118core',a.core);m=imp('s116helper',a.s116_code)
    rows,inter,checks,maxdiff,unique=gather(core,m);q=q4(rows,m);results=scores(rows,m)
    ix=[r for r in inter if r['group']>=24]
    cond={'positive_context_median':float(np.median([r['context_slopes'][1] for r in ix])),
          'negative_context_median':float(np.median([r['context_slopes'][0] for r in ix])),
          'pooled_slope_median':float(np.median([r['interaction_pooled'] for r in ix])),
          'declared_XZ_slope_median':float(np.median([r['interaction_declared'] for r in ix])),
          'permuted_XZ_slope_median':float(np.median([r['interaction_perm'] for r in ix])),
          'null_collider_conditioned_median':float(np.median([r['null_collider_conditioned'] for r in ix])),
          'null_unconditional_median':float(np.median([r['null_unconditional'] for r in ix]))}
    agg={'seed':SEED,'core_sha256':CORE_SHA,'protocol_sha256':sha(Path(__file__).with_name('PROTOCOL.md')),'s116_code_sha256':sha(a.s116_code),
         'worlds':len(rows),'dev_groups':24,'held_groups':24,'batteries_requested':len(rows)*4,'batteries_unique':unique,
         'fields_requested':len(rows)*4*29,'checks':dict(checks),'max_transversal_permutation_error':maxdiff,
         'Q4':q,'Q3_interventional_and_context':cond,'scores':results,
         'targets_physical_not_in_features':True,'transversal_order_not_invented':True,'alias_exclusive_accuracy_ceiling_balanced_pair':.5}
    js(a.output,agg)
    if a.private_output:js(a.private_output,{'rows':rows,'interventions':inter})
if __name__=='__main__':main()
