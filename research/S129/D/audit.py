"""S129-D independent physical response and acquisition audit; actual frozen F3 sample."""
import argparse,collections,math,json,itertools,sys
from pathlib import Path
import numpy as np
import run
from run import sha,CORE_SHA,PROTO_SHA,WORLDS,FIELDS,SHAPES
C=collections.Counter()
def ck(k,x):assert bool(x),k;C[k]+=1
def truth(world,i,lam0,ell0):
    slow=world in ('PRE','SYNC','POST','CANCEL','CLOCK_CANCEL') and i>=2
    l=lam0/4 if slow else lam0
    onset={'PRE':1,'SYNC':2,'POST':3,'GEOM_ONLY':1}.get(world,4)
    ell=2*ell0 if i>=onset else ell0
    dt=4 if world=='CLOCK_CANCEL' and i>=2 else 1
    return l,ell,dt
def check_pulse(p,lam,ell,shape):
    mu=4*math.sin(math.pi/shape[0])**2;kap=lam*ell*ell
    ck('mu_first',abs(mu-p['mu_first'])<1e-14)
    ck('declared_physics',p['lambda']==lam and p['ell']==ell and abs(p['kappa']-kap)<1e-14)
    for z in p['response']:
        t=z['t'];ck('mass_semigroup',abs(z['mass']-math.exp(-lam*t))<1e-13)
        ck('first_semigroup',abs(z['first']-math.exp(-(lam+kap*mu)*t))<1e-13)
    ck('measured_lambda_exact',abs(p['measured_lambda']-lam)<1e-10)
    ck('measured_kappa_exact',abs(p['measured_kappa']-kap)<1e-10)
    ck('measured_ell_exact',abs(p['measured_ell']-ell)<1e-10)
def independent_noise(spec):
    d,split,rep=spec;shape=SHAPES[d]
    rng=np.random.default_rng(np.random.SeedSequence([1294605,d,('DEV','HELD','TRANSFER').index(split),rep]))
    l=float(rng.uniform(.08,.20));e=float(rng.uniform(.7,1.5));mask=np.sort(rng.choice(128,64,replace=False))
    noise=rng.normal(size=(4,128,*shape));sp=rng.normal(size=(4,*shape));return l,e,mask,noise,sp
def independent_sim(shape,lam,ell,dt,eps,space_eps):
    coord=np.indices(shape);mu=np.zeros(shape)
    for k,L in enumerate(shape):mu+=4*np.sin(np.pi*coord[k]/L)**2
    v=1+ell**2*mu;r=np.exp(-lam*dt*v);sd=1/np.sqrt(v);s=sd*np.sqrt(-np.expm1(-2*lam*dt*v))
    coeff=np.fft.fftn(eps[0],norm='ortho')*sd
    x=np.empty(128);x[0]=np.sum(coeff).real/np.sqrt(128)
    for t in range(1,128):
        coeff=r*coeff+s*np.fft.fftn(eps[t],norm='ortho')
        x[t]=np.sum(coeff).real/np.sqrt(128)
    y=np.fft.ifftn(np.fft.fftn(space_eps,norm='ortho')*sd,norm='ortho').real.ravel()
    return x,y
def main():
    p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--evidence',required=True);p.add_argument('--results',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    j=json.loads(Path(a.evidence).read_text());r=json.loads(Path(a.results).read_text());groups=j['groups']
    ck('digests',j['core_sha256']==sha(a.core)==CORE_SHA and j['protocol_sha256']==sha(Path(__file__).parent/'PROTOCOL_S129_D_FR.md')==PROTO_SHA and r['source_sha256']==sha(a.evidence))
    ck('group_count',len(groups)==68 and len({g['group'] for g in groups})==68)
    ck('partition',[(g['D'],g['split'],g['rep']) for g in groups]==run.specs())
    ck('batteries',j['semantic_batteries']==sum(g['requests'] for g in groups) and j['actual_batteries']==sum(g['unique_calls'] for g in groups))
    ck('group_split_sizes',len([g for g in groups if g['split']=='DEV'])==32 and len([g for g in groups if g['split']=='HELD'])==24 and len([g for g in groups if g['split']=='TRANSFER'])==12)
    for g in groups:
        d=g['D'];shape=tuple(g['shape']);l=g['lambda0'];ell=g['ell0'];mask=np.array(g['mask'])
        ck('shape_support',SHAPES[d]==shape and np.prod(shape)==128 and len(set(mask))==64)
        by={w['world']:w for w in g['worlds']};ck('allocation',list(by)==list(WORLDS))
        for w in g['worlds']+([g['clock_alias']] if g['clock_alias'] else []):
            name=w['world']
            for i,z in enumerate(w['stages']):
                la,el,dt=truth(name,i,l,ell)
                check_pulse(z['pulse'],la,el,shape)
                ck('cadence',z['true_dt']==dt and z['declared_dt']==1.)
                ck('equal_scalar_budget',len(z['temporal'])==len(z['spatial'])==128 and len(z['temporal'][-64:])+len(mask)==128)
                x=np.array(z['temporal']);y=np.array(z['spatial'])
                for v,q in ((x,z['TIME']),(x[-64:],z['MIX_TIME'])):
                    ck('direct_time_var',abs(np.var(v)-q['variance'])<1e-13)
                    ck('direct_time_lag1',abs(np.corrcoef(v[:-1],v[1:])[0,1]-q['acf1'])<1e-12)
                for ids,q in ((np.arange(128),z['SPACE']),(mask,z['MIX_SPACE'])):
                    v=y[ids];coord=np.array(np.unravel_index(ids,shape)).T
                    ck('spatial_var',abs(np.var(v)-q['variance'])<1e-13)
                    ck('zero_mode',abs(np.mean(v)**2-q['zero_mode_power'])<1e-13)
                    for ax in range(d):
                        f=np.mean(v*np.exp(-2j*np.pi*coord[:,ax]/shape[ax]))
                        ck('spatial_mode',abs(abs(f)**2-q[f'axis{ax}_mode1_power'])<1e-12)
                for key in ('TIME29','MIX29'):
                    ck('actual_29_registry',set(z[key]['fields'])==set(FIELDS))
                    for f in z[key]['fields'].values():ck('typed_slot',isinstance(f['status'],str) and 'value' in f and 'unit' in f)
            # Physical chronology is directly determined from pulse, not passive feature.
            la=[v['pulse']['measured_lambda'] for v in w['stages']];el=[v['pulse']['measured_ell'] for v in w['stages']]
            onset_l=next((i for i in range(1,4) if la[i]<.5*la[0]),None)
            onset_g=next((i for i in range(1,4) if el[i]>1.5*el[0]),None)
            ck('physical_chronology',onset_l==(2 if name in ('PRE','SYNC','POST','CANCEL','CLOCK_CANCEL') else None) and onset_g=={'PRE':1,'SYNC':2,'POST':3,'GEOM_ONLY':1}.get(name))
        for i in (0,1):
            ck('pre_false_precursor_alias',all(by['PRE']['stages'][i][k]==by['GEOM_ONLY']['stages'][i][k] for k in ('temporal','spatial','TIME29','MIX29')))
        for i in range(4):
            ck('space_alias',all(by['CANCEL']['stages'][i][k]==by['NULL']['stages'][i][k] for k in ('spatial','SPACE','MIX_SPACE')))
            ck('space_geometry_only_alias',all(by['PRE']['stages'][i][k]==by['GEOM_ONLY']['stages'][i][k] for k in ('spatial','SPACE','MIX_SPACE')))
        if g['clock_alias']:
            for i in range(4):
                q=g['clock_alias']['stages'][i];n0=by['NULL']['stages'][i]
                ck('clock_hidden_alias',all(q[k]==n0[k] for k in ('temporal','spatial','TIME29','MIX29','TIME','SPACE','MIX_TIME','MIX_SPACE')))
                if i>=2:
                    ck('clock_actual_return_difference',abs(q['pulse']['measured_lambda']*4-n0['pulse']['measured_lambda'])<1e-12 and q['true_dt']==4 and n0['true_dt']==1)
                    for field,decl in [('TIME29','declared_clock_time29'),('MIX29','declared_clock_mix29')]:
                        for f in FIELDS:
                            ck('declared_clock_field_invariance',q[field]['fields'][f]==q[decl]['fields'][f])
    # Independent RNG generation + representative actual frozen engine re-entry.
    run.load(a.core);actual=0
    for key in [(1,'DEV',1),(2,'HELD',3),(3,'TRANSFER',5)]:
        g=next(x for x in groups if (x['D'],x['split'],x['rep'])==key)
        la0,ell0,mask,noises,sp=independent_noise(key)
        ck('rng_params',la0==g['lambda0'] and ell0==g['ell0'] and mask.tolist()==g['mask'])
        for w in g['worlds']+([g['clock_alias']] if g['clock_alias'] else []):
            for i,z in enumerate(w['stages']):
                la,ell,dt=truth(w['world'],i,la0,ell0)
                x,y=independent_sim(tuple(g['shape']),la,ell,dt,noises[i],sp[i])
                # Different algebra ordering only permits at most rounding-level variation.
                ck('independent_semigroup_temporal',np.max(abs(x-np.array(z['temporal'])))<1e-11)
                ck('independent_semigroup_spatial',np.max(abs(y-np.array(z['spatial'])))<1e-11)
                # Re-enter received archived series, not differently-rounded simulated values.
                x=np.array(z['temporal'])
                for k,arr in [('TIME29',x),('MIX29',x[-64:])]:
                    bb=run.M.s57_qualified_battery(np.ascontiguousarray(arr),backend='f3',order='ordered_time',dt=1.,clock_provenance='S129 synthetic physical tick');actual+=1
                    for f,q in bb['fields'].items():ck('actual_F3_fields',run.clean(q['value'])==z[k]['fields'][f]['value'] and q['status']==z[k]['fields'][f]['status'] and q['unit']==z[k]['fields'][f]['unit'])
                    if w['world']=='CLOCK_CANCEL' and i>=2:
                        bb=run.M.s57_qualified_battery(np.ascontiguousarray(arr),backend='f3',order='ordered_time',dt=4.,clock_provenance='S129 synthetic physical tick');actual+=1
                        decl='declared_clock_time29' if k=='TIME29' else 'declared_clock_mix29'
                        for f,q in bb['fields'].items():ck('actual_declared_clock_fields',run.clean(q['value'])==z[decl]['fields'][f]['value'] and q['status']==z[decl]['fields'][f]['status'] and q['unit']==z[decl]['fields'][f]['unit'])
    # Recompute all held scores and primary group bootstrap contrasts.
    for split in ('HELD','TRANSFER'):
        rows=[(g['group'],w['world'],g['D']) for g in groups if g['split']==split for w in g['worlds']]
        y=np.array([WORLDS.index(w) for _,w,_ in rows]);gg=np.array([g for g,_,_ in rows]);loss=lambda p:((np.eye(6)[y]-p)**2).sum(1)
        for mode,v in r['models'].items():
            for typ,zz in v.items():
                q=zz[split];p0=np.array(q['probabilities']);ck('simplex',p0.shape==(len(rows),6) and np.all(p0>=0) and np.allclose(p0.sum(1),1))
                ck('Brier',abs(loss(p0).mean()-q['brier'])<1e-12);ck('accuracy',np.mean(np.argmax(p0,axis=1)==y)==q['accuracy'])
                if mode=='BASE_SPACE':
                    for g in sorted(set(gg)):
                        idx1=next(i for i,z in enumerate(rows) if z[0]==g and z[1]=='CANCEL');idx2=next(i for i,z in enumerate(rows) if z[0]==g and z[1]=='NULL')
                        ck('space_prediction_alias',np.array_equal(p0[idx1],p0[idx2]))
                        ck('space_prediction_bound',(loss(p0)[idx1]+loss(p0)[idx2])/2>=.5-1e-12)
                        idx1=next(i for i,z in enumerate(rows) if z[0]==g and z[1]=='PRE');idx2=next(i for i,z in enumerate(rows) if z[0]==g and z[1]=='GEOM_ONLY')
                        ck('space_geometry_only_prediction_alias',np.array_equal(p0[idx1],p0[idx2]))
                        ck('space_geometry_only_prediction_bound',(loss(p0)[idx1]+loss(p0)[idx2])/2>=.5-1e-12)
        for a0,b0 in (('BASE_TIME','BASE_MIX'),('BASE_MIX','BASE_MIX+29'),('BASE_MIX+29','BASE_MIX+SIGN')):
            for typ in ('LR','ET'):
                pa=np.array(r['models'][a0][typ][split]['probabilities']);pb=np.array(r['models'][b0][typ][split]['probabilities'])
                dif=loss(pa)-loss(pb);per=np.array([dif[gg==g].mean() for g in sorted(set(gg))]);rng=np.random.default_rng(1294617)
                q=np.percentile(per[rng.integers(len(per),size=(2000,len(per)))].mean(1),[100*.05/24,100*(1-.05/24)])
                z=r['gates'][a0+'->'+b0][split][typ];ck('gate_gain',abs(per.mean()-z['gain'])<1e-12);ck('gate_bounds',np.max(abs(q-z['bounds']))<1e-12);ck('gate_pass',bool(q[0]>0)==z['passes'])
    for typ in ('LR','ET'):
        winner=min((m for m in r['models'] if m.startswith(('IND_','FAM_'))),key=lambda m:(r['models'][m][typ]['CAL']['brier'],m));ck('CAL_only_choice',winner==r['CAL_selection'][typ])
    for label,x in [('constant',np.ones(128)),('gap',np.r_[np.ones(63),np.nan,np.ones(64)]),('short',np.arange(4.))]:
        b=run.M.s57_qualified_battery(x,backend='f3',order='ordered_time',dt=1.,clock_provenance='synthetic check')
        ck('entry_refusal',not any(t['status'].startswith('AVAILABLE') for t in b['fields'].values()))
    result={'checks':dict(C),'total':sum(C.values()),'actual_F3_sample_calls':actual,'input_sha256':sha(a.evidence),'results_sha256':sha(a.results)}
    Path(a.output).write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(result)
if __name__=='__main__':main()
