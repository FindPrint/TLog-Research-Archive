import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import hashlib,json,sys,math,copy,collections, pathlib
import numpy as np
from pathlib import Path
P=Path(__file__).resolve().parents[2]/'D'/'public'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
J=json.loads((P/'evidence.json').read_text());R=json.loads((P/'results.json').read_text());DESC=json.loads((P/'descriptive.json').read_text())
count=collections.Counter()
def check(x,k):
    assert x,k
    count[k]+=1
def eq(x,y,k):check(x==y,k)
def close(x,y,k,atol=1e-12):check(np.allclose(x,y,atol=atol,rtol=1e-12),k)
worlds=('PRE','SYNC','POST','CANCEL','GEOM_ONLY','NULL')
roles=('TIME','SPACE','MIX_TIME','MIX_SPACE','TIME29','MIX29')
eq(sha(P/'evidence.json'),R['source_sha256'],'source')
for f in ('GEL_PROTOCOL.sha256','RUN.sha256'):
    for line in (P/f).read_text().splitlines():
        h,n=line.split();eq(sha(P/n),h,'frozen')
groups=J['groups'];ids=[g['group'] for g in groups];eq(len(set(ids)),68,'groups')
eq(collections.Counter((g['D'],g['split']) for g in groups),{(1,'DEV'):16,(1,'HELD'):12,(2,'DEV'):16,(2,'HELD'):12,(3,'TRANSFER'):12},'groups')
req=uniq=0
for g in groups:
    d,s,i=g['D'],g['split'],g['rep']
    rng=np.random.default_rng(np.random.SeedSequence([1294605,d,('DEV','HELD','TRANSFER').index(s),i]))
    eq(g['lambda0'],float(rng.uniform(.08,.20)),'seed')
    eq(g['ell0'],float(rng.uniform(.7,1.5)),'seed')
    eq(g['mask'],sorted(rng.choice(128,64,replace=False).tolist()),'seed')
    w={v['world']:v['stages'] for v in g['worlds']};eq(tuple(w),worlds,'scope')
    for a,b,stages,views in [('PRE','GEOM_ONLY',(0,1),('temporal','spatial',*roles)),('CANCEL','NULL',range(4),('spatial','SPACE','MIX_SPACE'))]:
        for t in stages:
            for view in views:eq(w[a][t][view],w[b][t][view],'passive_alias')
    if s=='HELD':
        a=g['clock_alias']['stages']
        for t in range(4):
            for view in ('temporal','spatial',*roles):eq(a[t][view],w['NULL'][t][view],'clock_alias')
            if t>=2:
                eq(a[t]['true_dt'],4,'clock')
                eq(a[t]['declared_dt'],1,'clock')
                close(a[t]['pulse']['measured_lambda']*4,w['NULL'][t]['pulse']['measured_lambda'],'physical_clock')
    else:eq(g['clock_alias'],None,'scope')
    allrows=[row for w0 in g['worlds'] for row in w0['stages']]
    if g['clock_alias']:allrows+=g['clock_alias']['stages']
    for row in allrows:
        eq(len(row['spatial']),128,'length')
        eq(len(row['temporal']),128,'length')
        p=row['pulse'];a,b=p['response'];lam=-np.log(b['mass']/a['mass'])/(b['t']-a['t'])
        k=-np.log((b['first']/b['mass'])/(a['first']/a['mass']))/((b['t']-a['t'])*p['mu_first'])
        close([lam,k,np.sqrt(k/lam)],[p['lambda'],p['kappa'],p['ell']],'pulse',1e-10)
        for v in ('TIME29','MIX29'):eq(len(row[v]['fields']),29,'registry')
    req+=g['requests'];uniq+=g['unique_calls']
eq(req,J['semantic_batteries'],'counts');eq(uniq,J['actual_batteries'],'counts')
# Recompute every held probability-derived score, confusion and group-bootstrap contrast without author scoring code.
scores={}; gates={}
for split in ('HELD','TRANSFER'):
    gg=[g for g in groups if g['split']==split];n=len(gg);y=np.tile(np.arange(6),n);target=np.eye(6)[y]
    losses={}
    for name,modelset in R['models'].items():
        for model,rs in modelset.items():
            st=rs[split];p=np.array(st['probabilities'])
            eq(p.shape,(6*n,6),'probability_shape')
            check(np.all(np.isfinite(p)&(p>=0)&(p<=1)),'probability_bounds')
            close(p.sum(axis=1),np.ones(len(y)),'simplex')
            loss=np.square(target-p).sum(1);losses[name,model]=loss
            close(loss.mean(),st['brier'],'Brier')
            eq(np.mean(p.argmax(1)==y),st['accuracy'],'accuracy')
            cf=np.bincount(y*6+p.argmax(1),minlength=36).reshape(6,6)
            eq(cf.tolist(),st['confusion'],'confusion')
            if name=='BASE_SPACE':
                close(p[3::6],p[5::6],'spatial_alias_logits')
                close(p[0::6],p[4::6],'spatial_alias_logits')
            if name.startswith('BASE'):scores[f'{split}|{name}|{model}']=st['brier']
    for x,z in [('BASE_TIME','BASE_MIX'),('BASE_MIX','BASE_MIX+29'),('BASE_MIX+29','BASE_MIX+SIGN')]:
        joint=[]
        for model in ('LR','ET'):
            per=(losses[x,model]-losses[z,model]).reshape(n,6).mean(1);per=per[np.argsort([g['group'] for g in gg])]
            rr=np.random.default_rng(1294617)
            bs=per[rr.integers(0,n,(2000,n))].mean(1)
            q=np.quantile(bs,[.05/24,1-.05/24])
            a=R['gates'][x+'->'+z][split][model]
            close(per.mean(),a['gain'],'gate_gain')
            close(q,a['bounds'],'gate_interval')
            eq(bool(q[0]>0),a['passes'],'gate_decision')
            joint.append(a['passes']);gates[f'{split}|{x}->{z}|{model}']=a
        eq(all(joint),R['gates'][x+'->'+z][split]['joint'],'joint')
for m in ('LR','ET'):
    calchoice=min((k for k in R['models'] if k.startswith(('FAM_','IND_'))),key=lambda k:(R['models'][k][m]['CAL']['brier'],k))
    eq(calchoice,R['CAL_selection'][m],'CAL_select')
# Adversarial leakage test of actual feature entry point, not model performance.
sys.path.insert(0,str(P));import analyze as A
A.init(str(P/'evidence.json'))
for r,f in zip(A.ROW,A.X):
    poisoned=copy.deepcopy(r);poisoned['world']='UNKNOWN';poisoned['group']='LEAK';poisoned['rep']=-123;poisoned['split']='LEAK'
    for k,row in enumerate(poisoned['stages']):
        for key in ('pulse','true_dt','declared_dt','temporal','spatial','stage'):row[key]=None
    eq(A.features(poisoned),f,'feature_poison')
train,cal,dev=map(lambda q:set(A.G[q]),(A.TRAIN,A.CAL,A.DEV))
held,transfer=map(lambda q:set(A.G[A.TESTS[q]]),('HELD','TRANSFER'))
eq([len(q) for q in (train,cal,dev,held,transfer)],[24,8,32,24,12],'partition')
check(train.isdisjoint(cal) and train|cal==dev and held.isdisjoint(dev) and transfer.isdisjoint(dev|held),'group_disjoint')
# Refit 2 primary held models after poison-held excluded from train (same source design), check actual predictions.
for mode,model in [('BASE_SPACE','LR'),('BASE_MIX','ET')]:
    columns=A.cols(mode);a,b,_=A.design(columns,A.DEV,A.TESTS['HELD'])
    m=A.model(model).fit(a,A.Y[A.DEV]);p=m.predict_proba(b)
    close(p,R['models'][mode][model]['HELD']['probabilities'],'spot_refit',1e-10)
    # Mutate held raw input feature dictionaries; train design must remain byte-identical.
    for i in A.TESTS['HELD']:
        for k in columns:A.X[i][k]=None
    aa,bb,_=A.design(columns,A.DEV,A.TESTS['HELD'])
    check(np.array_equal(a,aa),'fit_independence')
    # Restore all held dictionaries before next fit.
    for i in A.TESTS['HELD']:A.X[i]=A.features(A.ROW[i])
# Signed directions independently recounted from stored fields; no averaging by anchors.
for split in ('HELD','TRANSFER'):
    for world in worlds:
        w=[v['stages'] for g in groups if g['split']==split for v in g['worlds'] if v['world']==world]
        for t in range(3):
            for role in ('TIME29','MIX29'):
                summary=DESC['signed'][f'{split}|{world}|{t}->{t+1}|{role}']
                for name in summary:
                    counts=collections.Counter()
                    for stages in w:
                        a=stages[t][role]['fields'][name];b=stages[t+1][role]['fields'][name]
                        u,v=a['value'],b['value']
                        if not (a['status'].startswith('AVAILABLE') and b['status'].startswith('AVAILABLE')):
                            counts['unavailable']+=1;continue
                        if type(u)==str and type(v)==str:
                            counts['category_same' if u==v else 'category_changed']+=1;continue
                        if type(u) in (int,float) and type(v) in (int,float) and np.isfinite([u,v]).all():
                            counts['paired_numeric']+=1
                            counts['unresolved' if abs(v-u)<=32*max(math.ulp(u),math.ulp(v)) else ('up' if v>u else 'down')]+=1
                            if name in ('TwoNN','LevinaBickel','CorrelationD2','InformationD1'):
                                counts['sign4_flip']+=int((u>4)-(u<4)!=(v>4)-(v<4))
                        else:counts['other']+=1
                    eq(dict(counts),summary[name],'signed_recount')
out={'checks':dict(count),'total':sum(count.values()),'scores':scores,'gates':gates,'CAL_selection':R['CAL_selection'],'source_sha256':sha(P/'evidence.json'),'results_sha256':sha(P/'results.json'),'scope':'all stored held predictions and targeted two retrains; no new F3 batteries or full simulation'}
Path(__file__).with_name('review.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print('PASS',out['total'],dict(count))
