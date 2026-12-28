"""Independent S75-B serialized feature/weight/gate audit. No bank import or HELD refit."""
import argparse, ast, bisect, hashlib, itertools, json, math, os, zipfile
from pathlib import Path
from collections import defaultdict
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np

SIMPLE=('mean','std','median','mad','range','q10','q90','diff_std','lag1','diff_abs','net_change','half_level_shift','positive_fraction','finite_fraction')
STATUSES=('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY','NON_ESTIMABLE','REFUSED_PREFLIGHT')

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text())
def checkeq(a,b):assert np.allclose(a,b,rtol=1e-12,atol=1e-12),(a,b)

def registry(p):
    for node in ast.parse(p.read_text()).body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='V25_BATTERY_CLASSES' for t in node.targets):
            return list(ast.literal_eval(node.value).values())
    raise AssertionError('Missing native literal register')

def schema(names,cats):
    simple=['S:'+n for n in SIMPLE]
    raw={n:[f'RAW:{n}:{i}' for i in range((len(cats)+1) if n=='SpectralRegime' else 2)] for n in names}
    ranks=[f'C7:{n}:{phi}' for n in names if n!='SpectralRegime' for phi in ('.3','.8')]
    quality=[f'C8:{n}:{i}' for n in names for i in range(10)]+['C8:input_pass']
    return simple,raw,ranks,quality,simple+sum(raw.values(),[])+ranks+quality

def columns(view,keys,spec):
    d=dict(zip(('S:'+n for n in SIMPLE),view['simple']))
    for name,f in view['qualified']['fields'].items():
        v=f['value']; raw=[v,v is None] if f['kind']=='numeric' else [v==c for c in spec['categories']]+[v is None]
        for i,c in enumerate(raw):d[f'RAW:{name}:{i}']=c
        if f['kind']=='numeric':
            for phi in ('.3','.8'):
                pool=spec['refs'][phi][name]
                lo=bisect.bisect_left(pool,v) if v is not None else 0;hi=bisect.bisect_right(pool,v) if v is not None else 0
                d[f'C7:{name}:{phi}']=(.5*(lo+hi)+.5)/(len(pool)+1) if pool and v is not None else None
        sup=f['known_support'] if isinstance(f['known_support'],dict) else {}
        def first(ks):
            return next((sup[k] for k in ks if isinstance(sup.get(k),(int,float)) and math.isfinite(sup[k])),None)
        support=[f['status']==s for s in STATUSES]+[first(k) for k in [('n_used','n_observations','n_raw'),('vectors','n_vectors','n_embedded'),('m','m_embed'),('tau',)]]+[f.get('support_qualification') in ('AVAILABLE_LOCAL_DESCRIPTIVE','AVAILABLE_POINT')]
        for i,c in enumerate(support):d[f'C8:{name}:{i}']=c
    d['C8:input_pass']=view['quality_pass'];assert set(d)==set(keys)
    return [float(d[k]) if d[k] is not None else np.nan for k in keys]

def configure_modes(groups,names,simple,raw,ranks,quality,keys,w):
    rawkeys=sum(raw.values(),[]);modes={n:(ks,[1.]*len(ks)) for n,ks in {'SIMPLE':simple,'RAW29':simple+rawkeys,'C7':simple+rawkeys+ranks,'C8':simple+rawkeys+quality,'H8':keys}.items()}
    for name in names:
        ks=simple+raw[name];modes['FIELD_'+name]=(ks,[1.]*len(ks))
    for label,grp in zip((2,3,5,6),groups):
        sub=sum([raw[n] for n in grp],[]);include=simple+sub;exclude=simple+[k for k in rawkeys if k not in sub]
        modes[f'H7_CLASS_{label}']=(include,[1.]*len(include));modes[f'H7_DROP_{label}']=(exclude,[1.]*len(exclude))
    def weighted(grps):
        selected=simple.copy();weights=[1.]*len(simple)
        for g in grps:
            ks=sum([raw[n] for n in g],[]);selected+=ks;weights += [math.sqrt(len(rawkeys)/(len(groups)*len(ks)))]*len(ks)
        return selected,weights
    modes['H7_GROUP']=weighted(groups)
    rng=np.random.default_rng([7510021,121,w])
    sizes=np.cumsum([len(g) for g in groups])[:-1]
    for i in range(16):modes[f'PSEUDO_{i:02d}']=weighted(np.split(rng.permutation(names),sizes))
    return {n:([keys.index(k) for k in ks],ws) for n,(ks,ws) in modes.items()}

def audit(root):
    p=root/'b';prot=load(p/'protocol.json');fit=load(p/'fit.json');dev,ref,held=[load(p/i) for i in ('DEV.json','REF.json','HELD.json')];pred=load(p/'predictions.json');report=load(p/'results.json')
    assert sha(p/'fit.json')=='4fba799dde8232897a8ea1a5a2e313db48f1085421eba50a53a9485c2fc71f2a'
    expected={'S75_B_private_fit_checkpoint.zip':'a50ec7ac15cdf2b604fe485a8fa18c82bae1f52a770ba1aae3e6a5984085fd98','S75_B_private_full_checkpoint.zip':'c79cc735c227039dd4c1b7253f2e690f7c78f40e13261dccf631ee6cc09bcf0b'}
    for name,h in expected.items():
        if (p/name).exists():
            assert sha(p/name)==h
            with zipfile.ZipFile(p/name) as z:
                assert z.testzip() is None
                for n in z.namelist():assert z.read(n)==(p/n).read_bytes()
    for name in ('PRE_DEV.sha256','FIT_FROZEN.sha256','AUX_PRE_HELD.sha256'):
        for line in (p/name).read_text().splitlines():
            hv,n=line.split(maxsplit=1);assert sha(p/n)==hv
    assert fit['source_sha']==sha(p/'monolith.py') and fit['script_sha']==sha(p/'s75b.py') and fit['protocol_sha']==sha(p/'protocol.json')
    groups=registry(p/'monolith.py');names=sum([list(g) for g in groups],[]);assert len(names)==29
    assert [len(z) for z in (dev,ref,held)]==[64,32,64]
    all_groups=list(itertools.product((0,1),repeat=6));
    for bank in (dev,held):
        for record,(gid,bits) in zip(bank,enumerate(all_groups)):
            assert record['gid']==gid and tuple(record['bits'])==bits
            for h,target in zip((32,96,256),record['targets']):assert target==[bits[i] if i!=2 else int(bits[2] and record['event']<256+h) for i in range(6)]
    max_pred_delta=0.;max_kkt=0.;models=0;predictions=0;keys_per_window={};truth=np.array([row['targets'] for row in held]);y_train=np.array([r['targets'] for r in dev]).reshape(64,18)
    for wi,w in enumerate((64,128,256)):
        q=fit['windows'][str(w)];spec=q['spec'];cats=sorted(set(r['views'][wi]['qualified']['fields']['SpectralRegime']['value'] for r in dev)-{None});assert cats==spec['categories']
        for phi in ('.3','.8'):
            for n in names:
                vals=[r['views'][wi]['qualified']['fields'][n]['value'] for r in ref if r['phi']==float(phi) and n!='SpectralRegime' and r['views'][wi]['qualified']['fields'][n]['value'] is not None]
                assert sorted(vals)==spec['refs'][phi][n]
        simple,raw,ranks,quality,keys=schema(names,cats);assert keys==q['keys'] and len(keys)==len(set(keys));keys_per_window[str(w)]=len(keys)
        x0=np.array([columns(r['views'][wi],keys,spec) for r in dev]);z0=np.array([columns(r['views'][wi],keys,spec) for r in held])
        med=[];sd=[];active=[]
        for col in x0.T:
            non=col[np.isfinite(col)];m=float(np.median(non)) if len(non) else 0.;sdev=float(non.std()) if len(non) else 0.;mx=max(1.,float(np.max(np.abs(non)))) if len(non) else 1.;on=sdev>max(64*np.spacing(mx),mx*1e-10);med.append(m);sd.append(sdev if on else 1.);active.append(bool(on))
        pp=q['pp'];assert pp['active']==active;checkeq(pp['center'],med);checkeq(pp['scale'],sd)
        def norm(a):
            result=np.divide(a-np.asarray(pp['center']),pp['scale']);result[~np.isfinite(result)]=0.;result[:,~np.array(active)]=0.;return result.clip(-12,12)
        X,Z=norm(x0),norm(z0);modes=configure_modes(groups,names,simple,raw,ranks,quality,keys,w);assert set(modes)==set(q['fits'])==set(pred[str(w)])
        for name,model in q['fits'].items():
            idx,ws=modes[name];assert model['idx']==idx;checkeq(model['weights'],ws);co=np.array(model['coef']);b=np.array(model['intercept']);train=X[:,idx]*ws;zh=Z[:,idx]*ws;res=train@co+b-y_train
            kkt=max(float(np.max(np.abs(train.T@res+4*co))),float(np.max(np.abs(res.sum(axis=0)))));max_kkt=max(max_kkt,kkt);assert kkt<1e-8
            calc=np.einsum('ij,jk->ik',zh,co)+b;calc=calc.clip(1e-6,1-1e-6).reshape(64,3,6);saved=np.array(pred[str(w)][name]);delta=float(np.max(abs(calc-saved)));max_pred_delta=max(max_pred_delta,delta);assert delta<1e-12
            loss=(saved-truth)**2;err=(saved>=.5)!=truth;s=report['scores'][str(w)][name];checkeq(loss.mean(axis=0),s['brier_by_horizon_axis']);checkeq(loss.mean(axis=(0,2)),s['brier_by_horizon']);assert np.array_equal(err.sum(axis=0),s['errors_by_horizon_axis']);assert np.array_equal(err.sum(axis=(1,2)),s['group_errors'])
            models+=1;predictions+=calc.size
    scores={name:((np.array(v)[:,1,:]-truth[:,1,:])**2).mean(axis=1) for name,v in pred['128'].items()}
    for k,v in scores.items():checkeq(v.mean(),report['primary_means'][k])
    req=[('SIMPLE','RAW29',.01),('RAW29','H7_GROUP',.005),('RAW29','H8',.01)]
    deltas=[scores[a]-scores[b] for a,b,_ in req]
    qual=np.array([row['views'][1]['quality_pass'] for row in held]);n=int(qual.sum());prob=np.array(pred['128']['H8'])[:,1,:];confidence=np.abs(prob-.5).mean(axis=1)
    selection=sorted(range(len(held)),key=lambda i:(-confidence[i],i))[:n];sel=np.zeros(len(held),bool);sel[selection]=True
    assert n==sel.sum()==32
    selected_losses=scores['H8'];deltas.append((np.where(sel,selected_losses,0)-np.where(qual,selected_losses,0))*len(held)/n)
    error=(prob>=.5)!=truth[:,1,:];counts=[int(error[mask].sum()) for mask in (sel,qual)];risks=[count/(6*n) for count in counts]
    gates=[]
    for i,delta in enumerate(deltas):
        rng=np.random.default_rng(7510030+i);bootstrap_idx=rng.integers(0,len(delta),(4000,len(delta)));boots=delta[bootstrap_idx].mean(axis=1);obs=float(delta.mean());perm=(rng.choice([-1,1],(19999,len(delta)))*delta).mean(axis=1);pval=(int(np.count_nonzero(perm>=obs))+1)/20000;ci=np.quantile(boots,[.025,.975]);reported=report['gates'][i];checkeq(obs,reported['gain']);checkeq(ci,reported['ci95']);assert pval==reported['p'];gates.append(dict(gain=obs,ci95=ci.tolist(),p=pval,min_gain=reported['min_gain']))
    previous=0.
    for rank,i in enumerate(sorted(range(4),key=lambda i:gates[i]['p'])):
        previous=max(previous,min(1,(4-rank)*gates[i]['p']));gates[i]['holm_p']=previous
    for i,(g,rep) in enumerate(zip(gates,report['gates'])):
        assert g['holm_p']==rep['holm_p'];g['pass']=g['gain']>=g['min_gain'] and g['ci95'][0]>0 and g['holm_p']<=.05 and (i!=3 or n/len(held)>=.5 and risks[1]<=risks[0]);assert g['pass']==rep['pass']
    paired_diff=float(selected_losses[sel].mean()-selected_losses[qual].mean());checkeq(paired_diff,gates[3]['gain']);checkeq(risks[0],report['gates'][3]['risk_confidence']);checkeq(risks[1],report['gates'][3]['risk_metrology']);checkeq(n/len(held),report['gates'][3]['coverage'])
    assert report['pseudo_equal_or_better']==sum(v.mean()<=scores['H7_GROUP'].mean() for k,v in scores.items() if k.startswith('PSEUDO_'))
    return dict(status='PASS_SERIALIZED_FIT_AND_SCORE',fields=29,keys_per_window=keys_per_window,models=models,predictions=predictions,max_prediction_delta=max_pred_delta,max_kkt=max_kkt,primary_gates=gates,matched_coverage=n/len(held),matched_policy_errors={'confidence':counts[0],'metrology':counts[1],'denominator':n*6},matched_policy_risks={'confidence':risks[0],'metrology':risks[1]},primary_pseudo_equal_or_better=report['pseudo_equal_or_better'],checkpoint_hashes=expected,local_checkpoints_verified=[n for n in expected if (p/n).exists()],fit_sha256=sha(p/'fit.json'),held_refit=False,interpretation='Group-based paired bootstrap perturbs the fixed selection masks computed on the reserved batch; it does not establish future operating thresholds or recompute the top-confidence selection within bootstrap resamples. Top-confidence matched coverage uses only predictions and number of qualified groups, not truth. Equal 84/192 risks are an exact tie, irrespective of floating reduction order.')
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();out=audit(a.root);a.output.write_text(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n');print('PASS: fits',out['models'],'predictions',out['predictions'],'selected errors',out['matched_policy_errors'])
