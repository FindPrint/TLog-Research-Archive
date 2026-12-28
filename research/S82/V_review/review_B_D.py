"""Independent targeted gate readback. No fitting, no new HELD generation.
D R1 corrects a dimensional normalization mistake in its frozen sign-flip test
solely as a post-HELD arithmetic diagnostic; original outputs remain intact.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import gzip,hashlib,json,math
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1];N=0

def read(p):return json.loads(gzip.decompress(p.read_bytes())) if p.suffix=='.gz' else json.loads(p.read_text())

def ok(cond,label):
    global N
    if not bool(cond):raise AssertionError(label)
    N+=1

def near(a,b,label,tol=1e-11):ok(np.allclose(a,b,atol=tol,rtol=tol),label)

def checksums(path):
    for l in path.read_text().splitlines():
        d,f=l.split(maxsplit=1);f=path.parent/f.lstrip('* ');ok(hashlib.sha256(f.read_bytes()).hexdigest()==d,'manifest '+str(f.name))

def holm(p):
    inds=sorted(range(len(p)),key=lambda j:p[j]);r=[0.]*len(p);v=0.
    for i,j in enumerate(inds):v=min(1,max(v,(len(p)-i)*p[j]));r[j]=v
    return r

def wilson(k,n):
    z=1.959963984540054;t=k/n;den=1+z*z/n;mid=(t+z*z/(2*n))/den;span=z*math.sqrt(t*(1-t)/n+z*z/(4*n*n))/den
    return [max(0.,mid-span),min(1.,mid+span)]

def mean(v):return math.fsum(v)/len(v)


def audit_B():
    b=ROOT/'B';checksums(b/'PRE_DEV.sha256');checksums(b/'PREHELD.sha256')
    summary=read(b/'held/summary.json');pred=read(b/'held/predictions.json.gz');fit=read(b/'dev/fit.json');gd=read(b/'held/held_groups.json.gz');gby={g['id']:g for g in gd}
    ok(len(gby)==len(pred)==90,'B groups');ok(set(v['id'] for v in pred)==set(gby),'B ID align');ok(set(v['D'] for v in pred)=={3,5},'B D support')
    for p in pred:
        g=gby[p['id']];x=np.log(g['coupling']['b']);y=np.array(g['coupling']['logu_observed']);xm=x.mean();ym=y.mean();pente=-np.dot(x-xm,y-ym)/np.dot(x-xm,x-xm);near(pente,p['target']['global'],'B observed slope');
        for h in ('micro','meso','macro'):
            z=p['h'][h];v=z['d_selected'];fx=z['fixed_predictions']
            for r in [2,3,4,5,8]:near(v-r,fx[str(r)],'B fixed reference')
            near(v-fit['references'][p['coupling_family']]['free'],fx['free'],'B free reference')
    gate_values=[[] for _ in range(6)];subsets=[[] for _ in range(6)]
    alt=str(summary['alternative_4_selected_dev']);ok(int(alt)==fit['references']['canonical4']['best_alt_for_4'],'B DEV alt')
    for p in pred:
        y=p['target']['global'];cf=p['coupling_family'];mac=p['h']['macro'];fx=p['h']['meso']['fixed_predictions'];m=p['pred'];geo='novel_torus' if p['geometry']=='torus' else 'same_geometry'
        def gain(a,b):return abs(a-y)-abs(b-y)
        z=[abs(mac['raw_selected']-p['D'])-abs(mac['d_selected']-p['D']),gain(fx['family_mean'],fx['free']) if cf.startswith('canonical') else None,gain(fx[alt],fx['4']) if cf=='canonical4' else None,gain(fx['4'],fx['free']) if cf.startswith('canonical') else None,gain(m['meso/global/geo'],m['meso/global/geo+29']),gain(m['meso/global/H4/all'],m['meso/global/H8/all'])]
        for i,x in enumerate(z):
            if x is not None:gate_values[i].append(x);subsets[i].append(geo)
    pvals=[];recalc=[];margins=[.05,.10,.10,.10,.03,.03]
    for i,(v,geo,g) in enumerate(zip(gate_values,subsets,summary['gates'])):
        aa=np.asarray(v);rng=np.random.default_rng(np.random.SeedSequence([828200,i+1,0]));ci=np.quantile(np.mean(aa[rng.integers(len(v),size=(5000,len(v)))],axis=1),[.025,.975]);s=rng.choice([-1.,1.],size=(9999,len(v)));p=(1+np.count_nonzero((s@aa)/len(aa)>=aa.mean()))/10000;pvals.append(p)
        near(mean(v),g['gain'],'B gain');near(ci,g['ci95'],'B CI');near(p,g['p'],'B p');ok(len(v)==g['n']==g['eligible'],'B counts and coverage')
        sg={k:mean([x for x,s in zip(v,geo) if s==k]) for k in sorted(set(geo))} if i!=3 else {}
        for k,q in sg.items():near(q,g['subgroups'][k],'B subgroup')
        pass0=mean(v)>=margins[i] and ci[0]>0 and all(x>0 for x in sg.values());ok(pass0==g['pass_preholm'],'B preholm');recalc.append(dict(gain=mean(v),ci95=ci.tolist(),p=p,pass0=pass0))
    for x,g,q in zip(recalc,summary['gates'],holm(pvals)):
        near(q,g['holm_p'],'B Holm');x['pass']=x['pass0'] and q<=.05;ok(x['pass']==g['passed'],'B pass')
    n=read(b/'held/null_decisions.json.gz');f=fit['nullfit'];
    # Gate 7 independently use archived ranks (CAL-to-rank verified in B's own audit).
    count=sum(v['global_p']<=.05 for v in n);w=wilson(count,len(n));g7=summary['gate7_null'];ok(count==1==g7['false_alerts'] and len(n)==64,'B null');near(w[1],g7['wilson95_upper'],'B Wilson');ok(g7['passed']==(w[1]<=.1 and len(n)/64>=.9),'B G7')
    return dict(gates=[q['pass'] for q in recalc]+[g7['passed']],gains=[q['gain'] for q in recalc],holm=holm(pvals),null_FP=count,null_n=len(n),null_upper=w[1],n_groups=len(pred),novel_torus_r4_gain=summary['gates'][2]['subgroups']['novel_torus'])


def audit_D():
    d=ROOT/'D';checksums(d/'PRE_DEV.sha256');checksums(d/'PRE_HELD.sha256')
    summary=read(d/'held/summary.json');g=read(d/'held/groups.json');p=read(d/'held/predictions.json.gz');f=read(d/'held/features.json.gz');stress=read(d/'held/stress.json');fit=read(d/'dev/fit.json');cf=['stable','step','oscillation','stairs'];tf=['new_interaction','two_couplings','hidden_bias','rapid_alias'];ids={v['id']:v for v in g};ok(len(ids)==368,'D group count');ok(len(p)==29808 and len(f)==4416,'D counts');pi={(r['id'],r['W'],r['H'],r['method'],r['rep']):r for r in p};fi={(r['id'],r['W'],r['n'],r['shift']):r for r in f};ok(len(pi)==len(p) and len(fi)==len(f),'D unique records');seed=82028029
    for v in p:ok(v['true']==ids[v['id']]['future'][str(v['H'])],'D truth horizon')
    for kind,name in [('stable','G1_nominal_stable'),('new_interaction','G2_new_interaction')]:
        subset=[fi[(v['id'],128,64,False)] for v in g if v['kind']==kind];maes={k:np.array([abs(v['flow'][k]-v['sample_truth_D']) for v in subset]) for k in fit['flow']['params']};orig=summary['gates'][name]
        for key,x in maes.items():near(x.mean(),orig['mae'][key],'D MAE '+name)
        diff=maes[fit['flow']['best_fixed']]-maes['free'];rng=np.random.default_rng(seed+100);ci=np.quantile(diff[rng.integers(0,len(diff),size=(3000,len(diff)))].mean(axis=1),[.025,.975]);near(ci,orig['CI95'],'D current CI');near(diff.mean(),orig['gain'],'D current gain');ok(orig['pass']==(diff.mean()>=.1 and ci[0]>0 and maes['free'].mean()<=.25),'D current pass')
    cells=summary['gates']['G3_predictive']['cells'];correct=[];r0=[];maeg=[];tmp=[]
    for i,v in enumerate(cells):
        w,h,m=v['W'],v['H'],v['method'];diff=[];errs=[];families={}
        for name in cf+tf:
            vals=[]
            for gid in [r['id'] for r in g if r['kind']==name]:
                q1=pi[(gid,w,h,m,'simple')];q2=pi[(gid,w,h,m,'enhanced')];a=abs(q1['pred']-q1['true']);b=abs(q2['pred']-q2['true']);vals.append(a-b)
                if name in cf:errs.append([a,b])
            if name in cf:diff+=vals
            families[name]=mean(vals);near(families[name],v['family_gain'][name],'D family gain')
        aa=np.array(diff);near(np.mean(errs,axis=0),[v['nominal_mae_simple'],v['nominal_mae_enriched']],'D nominal model MAE');near(aa.mean(),v['gain'],'D nominal gain');rng=np.random.default_rng(seed+200+i);bs=aa[rng.integers(0,len(aa),size=(3000,len(aa)))].mean(axis=1);ci=np.quantile(bs,[.025,.975]);near(ci,v['CI95'],'D nominal CI')
        rng=np.random.default_rng(seed+300+i);signs=rng.choice([-1.,1.],size=(9999,len(aa)));sums=signs@aa
        # reproduce frozen R0's unit error, then correct to mean/mean with same draws.
        p0=(1+np.count_nonzero(sums>=aa.mean()-1e-15))/10000;pc=(1+np.count_nonzero(sums/len(aa)>=aa.mean()-1e-15))/10000
        near(p0,v['p'],'D R0 p reproduces sum vs mean');r0.append(p0);correct.append(pc);maeg.append(float(aa.mean()));tmp.append(dict(W=w,H=h,method=m,n=len(aa),gain=float(aa.mean()),CI95=ci.tolist(),p_R0=p0,p_normalized_R1=pc,min_family_gain=min(families.values())))
    for i,(v,q0,q1) in enumerate(zip(cells,holm(r0),holm(correct))):
        near(q0,v['p_holm'],'D frozen Holm');row=tmp[i];row['holm_R0']=q0;row['holm_normalized_R1']=q1;row['pass_R0']=bool(row['gain']>=.1 and row['CI95'][0]>0 and q0<.05 and row['min_family_gain']>=-.1);row['pass_R1']=bool(row['gain']>=.1 and row['CI95'][0]>0 and q1<.05 and row['min_family_gain']>=-.1);ok(row['pass_R0']==row['pass_R1']==v['pass']==False,'D unchanged negative result')
    # G4 C7 independently computed from raw feature rows; G5 C8; G6 alias.
    thresh=sorted(fit['cal_max'])[math.ceil(.95*(len(fit['cal_max'])-1))];near(thresh,fit['c7_threshold'],'D threshold');gm={v['id']:max(x['C7'] for x in f if x['id']==v['id']) for v in g};ok(gm==summary['C7_global_max'],'D maxima')
    fp=sum(gm[v['id']]>thresh for v in g if v['kind'] in cf);tp=sum(gm[v['id']]>thresh for v in g if v['kind']=='two_couplings');wc=wilson(fp,160);co=summary['gates']['G4_C7'];ok(fp==co['nominal_FP'] and tp==co['per_family']['two_couplings']['k'],'D FP/TP');near(wc,co['nominal_CI95'],'D Wilson');ok(co['pass']==(fp/160<=.05 and wc[1]<=.10 and tp/40>=.7),'D G4')
    refusals=sum(v['status']!='AVAILABLE_CONTRACT_ONLY' for v in stress);clean=[v for v in g if v['kind'] in cf];avail=sum(fi[(v['id'],64,64,False)]['status']=='AVAILABLE_CONTRACT_ONLY' for v in clean);z=summary['gates']['G5_C8'];ok(refusals==72==z['refusal'] and avail==160==z['clean_available'],'D C8');hidden=[v for v in g if v['kind']=='hidden_bias' and gm[v['id']]<=thresh];mae=mean([abs(fi[(v['id'],128,64,False)]['flow']['free']-fi[(v['id'],128,64,False)]['sample_truth_D']) for v in hidden]);ok(len(hidden)==z['hidden_bias_C7_and_C8_admitted'],'D hidden admits');near(mae,z['hidden_bias_MAE_if_admitted'],'D hidden MAE')
    same=0
    for i in range(24):
        aa=f'06-{i:04d}-future2';bb=f'06-{i:04d}-future6';ok(ids[aa]['input_sha256']==ids[bb]['input_sha256'],'D identical prefix hashes')
        for w in [64,128,256]:
            for h in [64,128,256]:
                for m in ['Ridge','ExtraTrees']:
                    for rep in ['simple','enhanced']:
                        a,b=pi[(aa,w,h,m,rep)],pi[(bb,w,h,m,rep)];ok(a['pred']==b['pred'] and a['true']==2 and b['true']==6,'D alias equality');same+=1
    ok(same==864,'D alias count');gatepass={k:v['pass'] for k,v in summary['gates'].items()};ok(sum(gatepass.values())==3==summary['passed'],'D 3 gates')
    return dict(gates=gatepass,R0_signflip_unit_error=True,R1_postheld_corrected_cells=tmp,R1_G3_pass=False,max_predictive_gain=max(maeg),nominal_FP=fp,mixture_TP=tp,hidden_bias_admitted=len(hidden),hidden_bias_mae=mae,aliases=same)

if __name__=='__main__':
    res={'B':audit_B(),'D':audit_D()};res['assertions']=N;res['pass_arithmetic']=True
    print(json.dumps(res,sort_keys=True,indent=2,allow_nan=False,default=lambda v:v.item()))
