"""Independent arithmetic replay of archived predictions and support/budget contracts."""
import json, hashlib
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
R=ROOT/'result'
P=json.loads((ROOT/'protocol.json').read_text())
F=json.loads((R/'frozen.json').read_text())
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
checks=0
def check(expr):
    global checks
    assert bool(expr)
    checks+=1
def load(p):return json.loads(p.read_text())
for role in ['DEV','CAL','HELD']:
    raw=np.load(R/f'{role}_observations.npz')
    mat=np.load(R/f'{role}_features.npz')
    pr=load(R/f'{role}_predictions.json');M=load(R/f'{role}_metrics.json')
    n=len(raw['group']);check(n==len(set(raw['group'])))
    check(raw['raw'].shape==(n,256));check(raw['redundant'].shape==(n,128));check(raw['camera'].shape==(n,8,16))
    check(set(raw['family'])==set(P['roles'][role]['families']))
    check(np.array_equal(mat['numeric'][:,:256],raw['raw']))
    check(np.array_equal(mat['numeric_camera'][:,:128],raw['raw'][:,:128]))
    check(np.array_equal(mat['numeric_redundant'][:,:128],raw['raw'][:,:128]))
    check(np.array_equal(mat['numeric_derived'][:,:mat['numeric'].shape[1]],mat['numeric']))
    check(np.array_equal(mat['numeric_derived'][:,-192:],mat['derived']))
    check(np.array_equal(mat['numeric_tlog'][:,:mat['numeric'].shape[1]],mat['numeric']))
    for i,x in enumerate(raw['raw']):
        a=np.array([sum(v)/8 for v in x[-64:].reshape(8,8)])
        check(np.allclose(mat['derived'][i,:64].reshape(8,8),abs(a[:,None]-a[None,:]),rtol=0,atol=1e-15))
    for s in M['scores']:
        key=s['key'];q=[d for d in pr if d['arm']+'/'+d['model']==key]
        check(len(q)==n)
        check([d['group'] for d in q]==raw['group'].tolist())
        yy=np.array([d['target'] for d in q]);pp=np.array([d['prob'] for d in q]);qq=np.array([d['c8_qualified'] for d in q])
        check(np.array_equal(yy,raw['y']));check(np.all((pp>=0)&(pp<=1)))
        check(abs(s['brier']-np.mean((pp-yy)**2))<1e-14);check(s['errors']==np.count_nonzero((pp>=.5)!=yy));check(abs(s['coverage']-qq.mean())<1e-14)
        if qq.any():check(abs(s['qualified_brier']-np.mean((pp[qq]-yy[qq])**2))<1e-14)
    mx=np.max(np.array([[d['prob'] for d in pr if d['arm']+'/'+d['model']==s['key']] for s in M['scores']]),axis=0)
    check(M['c7']['false_alarms']==np.count_nonzero((mx>F['c7_threshold'])&(raw['y']==0)))
    if role=='CAL':
        null=np.sort(mx[raw['y']==0]);rank=int(np.ceil((len(null)+1)*.95));check(rank==F['c7_rank']);check(null[rank-1]==F['c7_threshold'])
    if role=='HELD':
        score={s['key']:s['brier'] for s in M['scores']}
        check(len(M['gates'])==10)
        for g in M['gates']:
            check(abs(g['gain']-score[g['base']+'/'+g['model']]+score[g['other']+'/'+g['model']])<1e-14)
            check(g['passes']==(g['gain']>=.01 and g['ci95'][0]>0 and g['holm']<=.05 and min(g['family_gains'].values())>0))
check(F['DEV_sha']==hashfile(R/'DEV_observations.npz'));check(F['CAL_sha']==hashfile(R/'CAL_observations.npz'));check(F['DEV_feature_sha']==hashfile(R/'DEV_features.npz'));check(F['CAL_feature_sha']==hashfile(R/'CAL_features.npz'))
check(F['protocolsha']==hashfile(ROOT/'protocol.json'));check(F['sourcesha']==hashfile(ROOT/'experiment.py'))
print(json.dumps({'assertions':checks,'scope':'arithmetic score and null calibration; shapes, observation budget and derived recurrence; frozen hashes. Not independent truth of physical simulation or proof of exact equal model capacity.'},indent=2))
