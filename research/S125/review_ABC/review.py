"""Targeted independent S125 review: arithmetic, catalogues, calibration and archive boundaries."""
import hashlib,importlib.util,io,json,math,zipfile
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
S=Path(__file__).resolve().parents[2]
CNT=Counter()
def ck(ok,key):
    assert ok,key
    CNT[key]+=1
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def eq(a,b,tol=1e-11):return abs(float(a)-float(b))<=tol*max(1,abs(float(b)))
def loadmod(p,name):
    spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
FIELDS='Higuchi Katz Petrosian Sevcik BoxCounting DFA_Dim PermutationEntropy CorrelationD2 InformationD1 TwoNN VisibilityGraph FisherInfo LevinaBickel PCAIntrinsic95 LocalPCA GraphDimension MFA_Dim LZ76_Witness SpectralBeta SpectralR2 SpectralDimension SpectralDimensionBruteInfo SpectralRegime Hurst HurstRS_Raw SampleEn MaxLyapunov MultifractalDeltaAlpha SingularityFmax'.split()
def selected(z,mapping):return {t:min((k for k in mapping if k.startswith(('IND_','FAM_'))),key=lambda k:(z(k,t),k)) for t in ('ET','LR')}
def A():
    rows=read(S/'A/private/measurements.json');r=read(S/'A/public/results.json');c=read(S/'A/public/catalogue.json')
    gen=loadmod(S/'A/public/generate.py','A_generator').build()
    with np.load(S/'A/private/raw.npz',allow_pickle=False) as source:
        ck(set(source.files)==set(gen),'A.seed_keys')
        for k in gen:ck(np.array_equal(source[k],gen[k]),'A.seed_regeneration')
    for i,x in enumerate(rows):
        ck(x['group']==int(gen['group'][i]) and x['split']==gen['split'][i] and x['label']==int(gen['label'][i]),'A.seed_record')
        if x['context']=='orientation_declared':
            ck(np.array_equal(gen['raw_reading'][i],-gen['true_signal'][i]) and np.array_equal(gen['observed'][i],gen['true_signal'][i]),'A.orientation_restored')
    c5=[]
    for i,x in enumerate(rows):
        if x['label']==4 and x['split']=='HELD' and x['kind']=='principal':
            p=np.corrcoef(gen['true_signal'][i,0],gen['control'][i,0])[0,1]
            q=np.corrcoef(gen['true_signal'][i,1],gen['control'][i,1])[0,1]
            c5.append(q-p)
    ck(len(c5)==8 and all(x>0 for x in c5),'A.C5_external_control_positive')
    dev=[x for x in rows if x['split']=='DEV'];held=[x for x in rows if x['split']=='HELD'];pri=[x for x in held if x['kind']=='principal']
    ck(len({x['group'] for x in dev})==56 and len({x['group'] for x in pri})==56,'A.split')
    ck(not ({x['group'] for x in dev}&{x['group'] for x in held}),'A.disjoint')
    ck(sum(x['rep']==3 for x in dev)==14 and sum(x['rep']!=3 for x in dev)==42,'A.train_CAL')
    ck(r['input_sha256']==sha(S/'A/private/measurements.json'),'A.input_sha')
    y=np.array([x['label'] for x in pri]);hot=np.eye(7)[y];mask=np.array([x['context'] in ('nominal','orientation_declared') for x in pri]);ck(mask.sum()==28,'A.gate_support')
    for variant,z in r['results'].items():
      for t,x in z['models'].items():
        p=np.array(x['held_probabilities']);loss=np.sum((p-hot)**2,axis=1)
        ck(np.allclose(p.sum(1),1,atol=1e-12),'A.proba_mass')
        ck(eq(loss.mean(),x['HELD']['brier']),'A.brier')
        ck(eq(np.mean(np.argmax(p,axis=1)==y),x['HELD']['accuracy']),'A.accuracy')
        alias=np.array(x['alias_probabilities']);ck(np.array_equal(alias[::2],alias[1::2]),'A.alias_model')
    for gate,items in r['gates_nominal_and_declared_orientation'].items():
        a,b=gate.split('->')
        ps=[]
        for t in ('LR','ET'):
            d=(np.sum((np.asarray(r['results'][a]['models'][t]['held_probabilities'])-hot)**2,axis=1)-np.sum((np.asarray(r['results'][b]['models'][t]['held_probabilities'])-hot)**2,axis=1))[mask]
            rr=np.random.default_rng(1250218);draw=[]
            for k in range(7):
                u=d[y[mask]==k];draw.append(u[rr.integers(0,len(u),(2000,len(u)))].mean(1))
            bounds=np.quantile(np.sum(draw,axis=0)/7,[.05/8,1-.05/8]);z=items[t]
            ck(eq(z['gain'],d.mean()) and np.allclose(bounds,z['ci_simultaneous_per_contrast'],rtol=0,atol=1e-13),'A.gate_bootstrap')
            ck(z['passes']==(bounds[0]>0),'A.gate_pass');ps.append(bounds[0]>0)
        ck(items['joint']==all(ps),'A.gate_joint')
    sel=selected(lambda k,t:r['results'][k]['models'][t]['CAL']['brier'],r['results'])
    ck(sel==r['selected_only_CAL'],'A.selection_CAL')
    # Independent signed profile construction (no importing A analysis).
    def delta(x,n,f):
        a,b=(x['views'][v][str(n)]['fields'][f] for v in ('PRE','POST'))
        if any(q['status'] not in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY') for q in (a,b)):return None
        v,w=a['value'],b['value']
        return float(w-v) if isinstance(v,(float,int)) and isinstance(w,(float,int)) and not isinstance(v,bool) and not isinstance(w,bool) else None
    coords=[];den=[];columns=[]
    for n in (48,80,128):
      for f in FIELDS:
        v=[delta(x,n,f) for x in dev]
        if any(x is None for x in v):continue
        span=max(v)-min(v)
        if span<=32*np.spacing(max(abs(x) for x in v)):continue
        coords.append((n,f));den.append(span);columns.append(v)
    ck(len(coords)==68,'A.catalogue_coordinates')
    for (n,f),s,z in zip(coords,den,c['coordinates']):
        ck((n,f)==(z['scale'],z['field']) and eq(s,z['DEV_range']),'A.coordinate_DEV')
    mat=np.asarray(columns).T/den;labs=np.array([x['label'] for x in dev])
    rng=np.random.default_rng(125020711);samples={k:[rng.choice(len(dev),size=k,replace=False) for _ in range(256)] for k in (8,16,32)}
    byrecord={x['record']:x for x in held}
    for rec in c['rows']:
        x=byrecord[rec['record']]
        v=[delta(x,n,f) for n,f in coords]
        if any(q is None for q in v):
            ck(rec['status']=='REFUSED_PROFILE_SUPPORT','A.refused_profile');continue
        d=np.max(np.abs(mat-np.asarray(v)/den),axis=1);best=min(d);labels=sorted(set(labs[d==best]))
        ck(rec['status']=='AVAILABLE' and eq(rec['distance'],best) and rec['exact']==labels,'A.exact_catalogue')
        if x['kind']!='mixture':ck(rec['contains_true']==(x['label'] in labels),'A.catalogue_contains')
        for k,arr in samples.items():
            exact=dist=true=0
            for ids in arr:
                dd=d[ids];mn=min(dd);ll=sorted(set(labs[ids][dd==mn]))
                exact+=ll==labels;dist+=mn==best;true+=x['label'] in ll
            out=rec['sample'][str(k)]
            ck(out['replicates']==256 and out['exact_label_set_agreement']==exact and out['exact_distance_agreement']==dist,'A.sample_catalogue')
            if x['kind']!='mixture':ck(out['true_label_in_set']==true,'A.sample_truth')
    return {'held':len(pri),'DEV':len(dev),'CAL_selection':sel,'gates':r['gates_nominal_and_declared_orientation'],'catalogue_qualified':sum(x['status']=='AVAILABLE' for x in c['rows']),'C5_generator_control_delta':[float(x) for x in c5],'catalogue_scope':'one shared joint profile index; exact ties kept; exploratory, same held bank; no causal identification'}
def B():
    path=S/'B/private/first';r=read(S/'B/public/results.json');ledger=read(path/'ledger.json');inputs=read(path/'calibration_inputs.json')
    ck(len(ledger)==32400 and len(inputs)==3600,'B.count')
    # Recreate inputs using the original seed and generator ONLY, independent of policy functions.
    gen=loadmod(S/'B/public/run.py','B_generator')
    rng=np.random.default_rng(125022)
    dev=[x for g in range(80) for x in gen.group(rng,g,'nominal')]
    fixed={str(h)+q:int(np.argmin(np.concatenate([x['cal'] for x in dev if x['h']==h and x['q']==q]).mean(0))) for h in (1,4,16) for q in ('P','S')}
    ck(fixed==r['fixed'],'B.fixed_DEV')
    cal=[x for g in range(80,160) for x in gen.group(rng,g,'nominal')]
    held=[x for i,c in enumerate(('nominal','transfer','common','hidden','attrition')) for g in range(160+120*i,280+120*i) for x in gen.group(rng,g,c)]
    ck(all(x['g']<80 for x in dev) and all(80<=x['g']<160 for x in cal) and all(x['g']>=160 for x in held),'B.seed_disjoint')
    check_inputs={(x['g'],x['h'],x['q']):x for x in inputs}
    known=('T','A','B','L')
    def action(x):
        e=np.asarray(x['cal']);mu=e.mean(0);diff=e[:,[0]]-e[:,1:]
        i=int(np.argmax(diff.mean(0)));lb=diff.mean(0)-2.394*diff.std(0,ddof=1)/6
        gate=i+1 if lb[i]>.01 else 0
        j=int(np.argmin(mu));boot=e[np.asarray(x['boot'])].mean(1);prob=float(np.mean(np.all(boot[:,[j]]+.01<boot[:,np.arange(4)!=j],axis=1))) if j else 0.
        mc=j if prob>.975 else 0
        return {'T':0,'A':1,'B':2,'L':3,'fixed':fixed[str(x['h'])+x['q']],'local':j,'gate':gate,'mc':mc},lb[i],prob
    # Evaluate CAL independently for quantiles, excluding oracle (known latent).
    calibration=defaultdict(list)
    for x in cal:
        acts,_,_=action(x)
        for p,a in acts.items():
            value=x['X'] if x['lost'][a] else x['estimate'][a]
            calibration[x['h'],x['q'],p].append(abs(value-x['truth']))
    for (h,q,p),e in calibration.items():
        ck(len(e)==80,'B.CAL_n');ck(eq(sorted(e)[76],r['quantiles'][f'{h}{q}:{p}']),'B.CAL_rank77')
    byledger={(x['g'],x['h'],x['q'],x['policy']):x for x in ledger}
    for x in held:
        k=x['g'],x['h'],x['q'];o=check_inputs[k]
        ck({k:v for k,v in x.items() if k!='boot'}==o,'B.seed_replay_input')
        acts,lb,prob=action(x)
        for p,a in acts.items():
            z=byledger[*k,p];ck(z['a']==known[a] and z['lost']==x['lost'][a],'B.operation_choice')
            v=x['X'] if x['lost'][a] else x['estimate'][a]
            ck(eq(z['estimate'],v) and eq(z['error'],v-x['truth']),'B.fallback')
            ck(eq(z['mc_prob'],prob) and eq(z['gate_lb'],lb),'B.paired_bootstrap')
        # Oracle is synthetic truth only; derive risk with independent residual covariance expansion.
        vi,vc,vx,va,vb,vl,lag,bias,orient,miss=gen.params(x['h'],x['c'],x['stress'])
        allrisk=[]
        for a in range(4):
            if a==0:u=vi+vx/2
            elif a==1:u=(1-orient)**2*vi+vx+va+bias*bias
            elif a==2:u=(1-orient)**2*vi+vx+vb+bias*bias
            else:u=vi*(1+orient*orient-2*orient*lag)+vx+vl+bias*bias
            if (a==2 and x['q']=='P') or (a!=2 and x['q']=='S'):u+=vc
            if a:u=(1-miss)*u+miss*(vi+vx+(vc if x['q']=='S' else 0))
            allrisk.append(u)
        ck(byledger[*k,'oracle']['a']==known[int(np.argmin(allrisk))],'B.oracle_conditional')
    agg=defaultdict(list);loss={}
    for x in ledger:
        for h in (x['h'],0):agg[x['stress'],x['q'],h,x['policy']].append(x)
        loss[x['g'],x['h'],x['q'],x['policy']]=x['error']**2
    for k,x in r['results'].items():
        s,q,h,p=k.split(':');rr=agg[s,q,int(h),p];ck(len(rr)==x['n'] and eq(sum(z['error']**2 for z in rr)/len(rr),x['mse']),'B.summary')
        ck(eq(sum(z['cover'] for z in rr)/len(rr),x['coverage']),'B.coverage')
    brng=np.random.default_rng(125023)
    for stress in ('nominal','transfer','common','hidden','attrition'):
      for q in ('P','S'):
       for a,b in [('fixed','gate'),('gate','mc'),('fixed','local'),('T','gate')]:
        g=sorted({z['g'] for z in agg[stress,q,0,a]})
        d=np.array([sum(loss[i,h,q,a]-loss[i,h,q,b] for h in (1,4,16))/3 for i in g])
        ci=np.quantile(d[brng.integers(0,len(g),(1000,len(g)))].mean(1),[.025,.975]);z=r['contrasts'][f'{stress}:{q}:{a}->{b}']
        ck(eq(d.mean(),z['gain']) and np.allclose(ci,z['ci95'],atol=1e-12,rtol=0),'B.bootstrap_contrast')
    def gate(a,b):return all(r['contrasts'][f'nominal:{q}:{a}->{b}']['relative_gain']>=.05 and r['contrasts'][f'nominal:{q}:{a}->{b}']['ci95'][0]>0 for q in ('P','S'))
    ck(r['gates']=={'G1':gate('fixed','gate'),'G2':gate('gate','mc'),'G3':all(r['results'][f'nominal:{q}:0:gate']['coverage']>=.93 for q in ('P','S'))},'B.gates')
    return {'gates':r['gates'],'n_held_rows':len(ledger),'n_selection_inputs':len(inputs),'fixed':fixed,'cost_scope':'equal two target acquisitions; prewindow 36 external standards separate assumed support; not end-to-end equal cost. With 5 simultaneous scalar observations (X,T,A,B,L) and 2 distinct target standards P,S per prewindow, illustrative bookkeeping 252 scalars/scale if separate. Fixed can reuse its DEV calibration; no hardware cost inferred.'}
def C():
    rows=read(S/'C/public/measures.json')['rows'];r=read(S/'C/public/results.json')
    by=defaultdict(list)
    for x in rows:by[x['group']].append(x)
    ck(len(by)==72 and len(rows)==288,'C.worlds')
    ck(Counter(g.split('|')[1] for g in by)=={'DEV':32,'HELD':24,'TRANSFER':16},'C.group_split')
    for group,rr in by.items():
        model,split,rep=group.split('|');rep=int(rep)
        ck(len(rr)==4 and set(x['world'] for x in rr)==set(('CSD_FIXED_INNOV','CSD_FIXED_VAR','NOISE_ONLY','MEAN_OR_FREQ')),'C.complete_worlds')
        ck((model=='MIX')==(split=='TRANSFER'),'C.external_family')
        rng=np.random.default_rng(np.random.SeedSequence([12563019,('OU','OSC','MIX').index(model),('DEV','HELD','TRANSFER').index(split),rep]))
        lam0=rng.uniform(.18,.35);om0=rng.uniform(.18,.55)
        for x in rr:
            ck(x['dt']==1+rep%2,'C.cadence')
            ck(x['y']==int(x['world'].startswith('CSD')),'C.label')
            for st,z in enumerate(x['response']):
                lam=lam0/2**st if x['y'] else lam0
                om=om0*(1+st*.7) if model=='OSC' and x['world']=='MEAN_OR_FREQ' else om0
                ck(eq(z['lam'],lam) and eq(z['omega'],om),'C.seed')
                t=np.arange(128);norm=np.exp(-lam*t) if model!='MIX' else np.sqrt((np.exp(-2*lam*t)+np.exp(-1.1*t))/2)
                last=np.flatnonzero(norm>1/math.e)[-1]
                ck(z['recovery']==(None if last==127 else last+1),'C.independent_return')
                expected=-math.log(norm[64]/norm[32])/32
                ck(abs(z['rate_read']-expected)<1e-7,'C.return_rate')
                ck(z['state_dim']==(1 if model=='OU' else 2),'C.dimension')
            for k,v in x['views'].items():
                st,n=map(int,k.split('|'));ck(v['last_absolute_tick']<x['response'][st]['event'],'C.future_free')
                ck(v['ids'][1]-v['ids'][0]==(n-1)*x['dt'],'C.prefix_cadence')
    for split in ('HELD','TRANSFER'):
        rr=[x for x in rows if x['split']==split];y=np.array([x['y'] for x in rr]);groups=np.array([x['group'] for x in rr])
        for mode,zz in r['models'].items():
            for t,z in zz.items():
                p=np.array(z[split]['probabilities']);ck(eq(np.mean((p-y)**2),z[split]['brier']),'C.brier')
        for gate,items in r['gates'].items():
            a,b=gate.split('->');ps=[]
            for t in ('ET','LR'):
                e=(np.array(r['models'][a][t][split]['probabilities'])-y)**2-(np.array(r['models'][b][t][split]['probabilities'])-y)**2
                d=np.array([e[groups==k].mean() for k in sorted(set(groups))]);rng=np.random.default_rng(12563027);ci=np.quantile(d[rng.integers(len(d),size=(2000,len(d)))].mean(1),[.05/16,1-.05/16]);z=items[split][t]
                ck(eq(d.mean(),z['gain']) and np.allclose(ci,z['bounds'],atol=1e-13,rtol=0),'C.gate_bootstrap')
                ck(z['passes']==(ci[0]>0),'C.gate_pass');ps.append(ci[0]>0)
            ck(items[split]['joint']==all(ps),'C.joint')
    sel=selected(lambda k,t:r['models'][k][t]['CAL']['brier'],r['models'])
    ck(sel==r['CAL_exploratory_selection'],'C.CAL_selection')
    return {'groups':len(by),'gates':r['gates'],'CAL_selection':sel,'scope':'norm response analytic for OU/OSC and two-rate mixture; strict sustained return convention, independent response diagnostic not feature, MIX held-family transfer synthetic not physical cohort'}
def archives():
    out=[]
    for p in sorted(S.glob('*/*.zip')):
        with zipfile.ZipFile(p) as z:
            ns=z.namelist();ck(z.testzip() is None,'zip.CRC');ck(len(ns)==len(set(ns)) and all(not n.startswith('/') and '..' not in Path(n).parts for n in ns),'zip.paths')
            if p.parent.name=='D':ck(not any(n.endswith(('.csv','.mat','.npz')) or Path(n).name=='source.zip' for n in ns),'D.raw_excluded')
            if p.parent.name=='A':
                n=next((n for n in ns if n.endswith('/raw.npz')),None)
                if n:
                    with np.load(io.BytesIO(z.read(n)),allow_pickle=False) as f, np.load(S/'A/private/raw.npz',allow_pickle=False) as g:
                        ck(set(f.files)==set(g.files),'A.zip_synth_keys')
                        for k in f.files:ck(np.array_equal(f[k],g[k]),'A.zip_synth_arrays')
            if p.parent.name=='B':
                ck(not any(n.endswith(('.csv','.mat','.npz')) for n in ns),'B.no_raw_binary')
                for n in ns:
                    if n.endswith('/calibration_inputs.json'):ck(z.read(n)==(S/'B/private/first/calibration_inputs.json').read_bytes(),'B.zip_synth_calibration')
                    if n.endswith('/ledger.json'):ck(z.read(n)==(S/'B/private/first/ledger.json').read_bytes(),'B.zip_synth_ledger')
            if p.parent.name=='E':
                cand=next(n for n in ns if Path(n).name=='TLog_V3_6_3_Universel_Candidate.py')
                ck(hashlib.sha256(z.read(cand)).hexdigest()==sha(S/'E/public/TLog_V3_6_3_Universel_Candidate.py'),'E.zip_candidate')
            count=0
            for mf in [n for n in ns if 'SHA256SUMS' in Path(n).name]:
                for line in z.read(mf).decode().splitlines():
                    digest,rel=line.split(maxsplit=1);name=str(Path(mf).parent/rel.lstrip('*'))
                    ck(name in ns,'zip.manifest_path');ck(hashlib.sha256(z.read(name)).hexdigest()==digest,'zip.manifest_entry');count+=1
            out.append({'path':str(p.relative_to(S)),'sha256':sha(p),'members':len(ns),'manifest_entries':count})
    return out
if __name__=='__main__':
    r={'A':A(),'B':B(),'C':C(),'archives':archives()}
    r['assertions']=dict(CNT);r['total_assertions']=sum(CNT.values())
    print(json.dumps(r,sort_keys=True,indent=2,default=lambda x:x.item()))
