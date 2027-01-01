"""Independent audit for published aggregate metrics and synthetic geometry controls."""
import pathlib,json,hashlib,math,numpy as np,sys
import study
ROOT=pathlib.Path(__file__).resolve().parent
r=json.loads((ROOT/'results.json').read_text());p=json.loads((ROOT/'protocol.json').read_text());t=json.loads((ROOT/'train_seal.json').read_text());n=r['n_test'];k=0
def check(x):
 global k
 assert x
 k+=1
def same(a,b):return abs(a-b)<1e-12
check(r['test_class_counts']==[178,182,177,183,181,182,181,179,174,180]);check(sum(r['test_class_counts'])==1797)
check(len(t['model_prediction_preprocess_seals'])==32)
for name,m in r['test_metrics'].items():
 c=m['confusion'];check(len(c)==10)
 for i,row in enumerate(c):check(len(row)==10 and all(isinstance(v,int) and v>=0 for v in row));check(sum(row)==r['test_class_counts'][i])
 check(same(sum(c[j][j] for j in range(10))/n,m['accuracy']))
 if 'brier' in m:check(0<=m['brier']<=2);check(0<=m['log_loss']<=-math.log(1e-15))
for key,a in r['paired_descriptive'].items():
 arm,model=key.split('|');baseline=r['test_metrics'][a['base']+'|'+model]['brier'];e=r['test_metrics'][key]['brier']
 check(a['wins']+a['ties']+a['losses']==n);check(same((baseline-e)/baseline,a['relative_brier_gain']))
for group,v in r['test_coverage'].items():
 check(v['total']==n and 0<=v['available']<=n)
 check(v['available']<=min(v['per_column']))
 for c in v['per_column']:check(0<=c<=n)
for j,st in enumerate(r['test_status']):check(sum(st.values())==n)
for name in ('LR','ET'):
 check('RAW|'+name in r['test_metrics'])
# independent decisions from aggregates
def gain(a,b,delta):
 return all((r['test_metrics'][b+'|'+name]['brier']-r['test_metrics'][a+'|'+name]['brier'])>=.02*r['test_metrics'][b+'|'+name]['brier'] and r['test_metrics'][a+'|'+name]['accuracy']-r['test_metrics'][b+'|'+name]['accuracy']>=delta for name in ('LR','ET'))
check(r['gates']['shape_gain']==gain('RAW_SHAPE','RAW',0))
check(r['gates']['geometry_gain']==gain('RAW_SHAPE_ALL','RAW_SHAPE',.005))
check(r['gates']['strong_accuracy']==(r['test_metrics']['RAW_SHAPE_ALL|SVC']['accuracy']-r['test_metrics']['RAW|SVC']['accuracy']>=.005))
check(r['gates']['support']==(min(v['available']/n for v in r['test_coverage'].values())>=.9))
# Independent explicit synthetic shape, integer lattice four occupied sites.
x=np.zeros(64);x[[0,1,8,9]]=[1,2,3,4]
z=study.shape(x);check(z[0]==4 and z[1]==10);check(list(z[2:4])==[1,1]);check(np.allclose(z[4:6],[.5,.5]));check(np.allclose(z[6:9],[.25,0,.25]));check(np.allclose(z[9:11],[.25,.25]));check(np.allclose(z[11:13],[math.sqrt(.5),math.sqrt(.5)]));check(np.allclose(z[13:15],[.7,.6]));check(np.allclose(z[15:18],[.21,-.02,.24]));check(np.allclose(z[-5:],[1,1,1,1+.75*(math.sqrt(2)-1),math.sqrt(2)]))
check(len(study.columns('RAW_SHAPE_ALL_MINUS_LB_native'))==6)
# C8 static support small and duplicate-free: no extrapolation for n<20.
m=study.mod();vals,ss=study.geo(m,study.GRID[x>0]);check(np.isnan(vals[0]) and np.isnan(vals[1]));check(len(np.unique(study.GRID[x>0],axis=0))==4)
# Reverify measured invariance arrays against independently instantiated model inputs.
rng=np.random.default_rng(p['seed']+9);pts=rng.uniform(size=(80,2))*[3,7]
a,st=study.geo(m,pts);b,st2=study.geo(m,pts[rng.permutation(80)])
check(np.allclose(a,b,atol=1e-10,rtol=1e-10,equal_nan=True));check(st==st2)
for x in ('permutation','translation','homothety'):
 check(all(r['synthetic_invariance'][x]['value_equal'][:4]));check(all(r['synthetic_invariance'][x]['status_equal'][:4]))
# source split provenance without output of raw rows
if len(sys.argv)>1:
 d=pathlib.Path(sys.argv[1]);tr=np.loadtxt(d/'optdigits.tra',delimiter=',',dtype=int);te=np.loadtxt(d/'optdigits.tes',delimiter=',',dtype=int)
 check(tr.shape==(3823,65));check(te.shape==(1797,65));check(np.bincount(tr[:,-1],minlength=10).tolist()==[376,389,380,389,387,376,377,387,380,382]);check(np.bincount(te[:,-1],minlength=10).tolist()==r['test_class_counts'])
 for name,f in [('train','optdigits.tra'),('test','optdigits.tes')]:check(hashlib.sha256((d/f).read_bytes()).hexdigest()==r['source'][name+'_sha256'])
print(json.dumps({'assertions':k,'status':'PASS','scope':'independent aggregate and small exact synthetic geometry checks; no writer-level inference'},indent=2,sort_keys=True))
