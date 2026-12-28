"""Independent paired metrics and proof of frozen calibration; only HELD with --post-go."""
import argparse, json, math
from pathlib import Path
import numpy as np
from scipy.special import expit
from common_audit import sha,load,write,close,holm,wilson_upper
ROOT=Path(__file__).resolve().parents[1]; d=ROOT/'C'; output=d/'result'; pr=load(d/'protocol.json')
def read(role,fit):
    obs=np.load(output/f'{role}_observations.npz',allow_pickle=False)
    p=load(output/f'{role}_predictions.json')
    feats=np.load(output/f'{role}_features.npz',allow_pickle=False)
    gradients=[]
    n=len(obs['y']); assert len(set(obs['group']))==n
    assert len(p)==len(fit['fits'])*n
    group={x:i for i,x in enumerate(obs['group'])}
    probs={};q={};frac={}
    for key,v in fit['fits'].items():
      rows=[r for r in p if r['arm']+'/'+r['model']==key]; assert len(rows)==n
      rr=sorted(rows,key=lambda r:group[r['group']])
      assert [r['group'] for r in rr]==obs['group'].tolist()
      assert [r['target'] for r in rr]==obs['y'].tolist();assert [r['family'] for r in rr]==obs['family'].tolist()
      probs[key]=np.asarray([r['prob'] for r in rr]);assert np.all((0<=probs[key])&(probs[key]<=1))
      frac[key]=np.asarray([r['c8_out_fraction'] for r in rr]);q[key]=np.asarray([r['c8_qualified'] for r in rr])
      assert np.array_equal(q[key],frac[key]<=v['c8_support_limit'])
      a=feats[key.split('/')[0]][:,v['prep']['idx']]; fin=np.isfinite(a); filled=np.where(fin,a,v['prep']['median'])
      scale=np.clip((filled-v['prep']['median'])/v['prep']['sd'],-12,12)
      fcalc=np.mean((~fin)|(filled<v['prep']['lo'])|(filled>v['prep']['hi']),axis=1);close(fcalc,frac[key])
      if v['model']!='logistic':
        rng=np.random.default_rng(v['seed']);weight=rng.normal(0,1/math.sqrt(scale.shape[1]),(scale.shape[1],128));phase=rng.uniform(0,2*np.pi,128)
        Z=np.sqrt(2/128)*np.cos(scale@weight+phase)
      else: Z=scale
      beta=np.asarray(v['coef']);pred=expit(Z@beta+v['intercept']);close(pred,probs[key])
      if role=='DEV':
        err=pred-obs['y']; C=.3 if v['model']=='logistic' else 10
        grad=np.r_[Z.T@err+beta/C,err.sum()]/n; gradients.append(float(np.max(abs(grad))));assert np.max(abs(grad))<.001
    close(feats['numeric'][:,:256],obs['raw'])
    close(feats['numeric_derived'][:,:feats['numeric'].shape[1]],feats['numeric'])
    close(feats['numeric_derived'][:,feats['numeric'].shape[1]:],feats['derived'])
    close(feats['numeric_tlog'][:,:feats['numeric'].shape[1]],feats['numeric'])
    close(feats['numeric_camera'][:,:128],obs['raw'][:,:128])
    close(feats['numeric_redundant'][:,:128],obs['raw'][:,:128])
    close(feats['numeric_camera'][:,256-72:256-72+128],obs['camera'].reshape(n,128))
    close(feats['numeric_redundant'][:,184:312],obs['redundant'])
    # Independent rendering identity check, same observed prefix and no outcome.
    x=obs['raw'];micro=x[:,-64:].reshape(n,8,8).mean(axis=-1)
    close(feats['derived'][:,:64],np.abs(micro[:,:,None]-micro[:,None,:]).reshape(n,64))
    close(feats['derived'][:,64:128],np.log1p((np.abs(np.fft.rfft(x.reshape(n,8,32),axis=-1)[:,:,1:9])/32)**2).reshape(n,64))
    assert obs['raw'].shape==(n,256) and obs['redundant'].shape==(n,128) and obs['camera'].shape==(n,8,16)
    metrics=load(output/f'{role}_metrics.json'); y=obs['y'];fam=obs['family'];loss={k:(v-y)**2 for k,v in probs.items()}
    for score in metrics['scores']:
      k=score['key'];close(score['brier'],loss[k].mean());assert score['errors']==((probs[k]>=.5)!=y).sum()
      close(score['coverage'],q[k].mean())
      if q[k].any():close(score['qualified_brier'],loss[k][q[k]].mean())
      else:assert score['qualified_brier'] is None
    mx=np.max(np.stack(list(probs.values())),axis=0);null=mx[y==0];cnt=(null>fit['c7_threshold']).sum();assert metrics['c7']['null_count']==len(null) and metrics['c7']['false_alarms']==cnt
    close(metrics['c7']['wilson95'][1],wilson_upper(cnt,len(null)))
    return obs,probs,frac,loss,metrics,gradients
p=argparse.ArgumentParser();p.add_argument('--post-go',action='store_true');a=p.parse_args()
fit=load(output/'frozen.json');assert fit['protocolsha']==sha((d/'protocol.json').read_bytes()) and fit['sourcesha']==sha((d/'experiment.py').read_bytes())
for role in ['DEV','CAL']:
 assert fit[role+'_sha']==sha((output/f'{role}_observations.npz').read_bytes())
 assert fit[role+'_feature_sha']==sha((output/f'{role}_features.npz').read_bytes())
dev,dp,df,dl,dm,gr=read('DEV',fit);cal,cp,cf,cl,cm,_=read('CAL',fit)
assert set(dev['group']).isdisjoint(cal['group'])
for k,f in fit['fits'].items():close(f['c8_support_limit'],np.quantile(cf[k],.995,method='higher'))
calnull=np.max(np.stack(list(cp.values())),axis=0)[cal['y']==0];rk=math.ceil((len(calnull)+1)*.95)
assert fit['c7_rank']==rk and fit['c7_n']==len(calnull);close(fit['c7_threshold'],sorted(calnull)[rk-1])
report={'fit_sha256':sha((output/'frozen.json').read_bytes()),'dev_groups':len(dev['group']),'cal_groups':len(cal['group']),'pre_reserve_scores_recomputed':len(dp)+len(cp),'max_dev_gradient':max(gr),'pre_reserve_prediction_values_recomputed':len(dev['y'])*len(dp)+len(cal['y'])*len(cp),'c7_rank':rk,'c7_threshold':fit['c7_threshold'],'budget':{'numeric':256,'derived':256,'numeric_camera':128+8*16,'numeric_redundant':128+128},'scope':'synthetic data only, scalar budget; 12 scores/arms and matching groups; no camera acquisition claim'}
if a.post_go:
  held,hp,hf,hl,hm,_=read('HELD',fit);assert set(held['group']).isdisjoint(set(dev['group'])|set(cal['group']));assert set(held['family']).isdisjoint(set(dev['family'])|set(cal['family']))
  assert hm['frozen_sha']==report['fit_sha256']
  y=held['y']; fam=held['family'];rng=np.random.default_rng(pr['randomization_seed']); point=[];ps=[];ci=[]
  for base,alt in pr['gates']:
    for m in pr['models']:
      dd=hl[base+'/'+m]-hl[alt+'/'+m];row=hm['gates'][len(point)]
      assert (row['base'],row['other'],row['model'])==(base,alt,m);close(row['gain'],dd.mean())
      jj=np.concatenate([rng.choice(np.flatnonzero(fam==k),size=(pr['bootstrap_B'],sum(fam==k)),replace=True) for k in np.unique(fam)],axis=1)
      vals=np.quantile(dd[jj].mean(axis=1),[.025,.975]);close(row['ci95'],vals);ci.append(vals)
      signs=rng.choice([-1,1],size=(pr['permutation_B'],len(y)));pv=(1+np.count_nonzero((signs*dd).mean(1)>=dd.mean()))/(len(signs)+1)
      close(row['p'],pv);ps.append(pv)
      for k in np.unique(fam):close(row['family_gains'][str(k)],dd[fam==k].mean())
      point.append(dd.mean())
  adjusted=holm(ps)
  for i,row in enumerate(hm['gates']):
    close(row['holm'],adjusted[i]);passed=point[i]>=.01 and ci[i][0]>0 and adjusted[i]<=.05 and min(row['family_gains'].values())>0
    assert row['passes']==passed
  report.update(held_groups=len(held['group']),held_prediction_rows=len(held['group'])*len(hp),gate_model_tests=len(point),gates=hm['gates'],c7=hm['c7'])
write(ROOT/'review'/('C_FINAL.json' if a.post_go else 'C_DEV.json'),report);print(json.dumps(report,indent=2))
