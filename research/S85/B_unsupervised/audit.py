"""Deterministic postfit descriptive diagnostics; no fitting or threshold tuning."""
from run import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
f=read(P/'fit.json')
def redundancy(rows):
 out={}
 for a,b,fun in [('Hurst','DFA_Dim',lambda x:2-x),('SpectralDimensionBruteInfo','SpectralBeta',lambda x:(5-x)/2)]:
  ds=[abs(r['fields'][a]['value']-fun(r['fields'][b]['value'])) for r in rows if valid(r['fields'][a]['value']) and valid(r['fields'][b]['value'])]
  out[a]={'n':len(ds),'exact_1e-12':sum(x<=1e-12 for x in ds),'max_error':max(ds) if ds else None}
 return out
if sys.argv[1]=='dev':
 dump(P/'redundancy_DEV.json',redundancy(read(P/'DEV.json.gz')))
else:
 e=read(P/'result.json');held=read(P/'HELD.json.gz')
 dump(P/'redundancy_HELD.json',redundancy(held))
 names=f['names'];ix=[i for i,n in enumerate(names) if n!='SpectralRegime'];p=np.array(f['parts']['cluster'])[ix];idx=np.argsort(p,kind='stable')
 fig,ax=plt.subplots(1,2,figsize=(16,8),layout='constrained')
 for a,d,t in zip(ax,(f['dist'],e['held_dist']),('DEV — partition gelée','HELD — même ordre')):
  im=a.imshow(np.asarray(d)[np.ix_(idx,idx)],vmin=0,vmax=1,cmap='viridis');a.set_title(t);a.set_yticks(range(28),[names[ix[i]] for i in idx],fontsize=7);a.set_xticks([])
 fig.colorbar(im,ax=ax,label='1 − |rho de Spearman|');fig.savefig(P/'distance.png',dpi=160);plt.close(fig)
 metrics=['simple','all29','cluster','H4','H8_projection','typed','each','mask','value']
 fig,ax=plt.subplots(figsize=(10,4),layout='constrained')
 ax.bar(metrics,[np.mean(e['primary'][n]) for n in metrics]);ax.tick_params(axis='x',rotation=30);ax.set_ylabel('Brier multiclasses (plus bas = mieux)');ax.set_title('Réserve 128→128 : familles inédites')
 fig.savefig(P/'brier.png',dpi=160);plt.close(fig)
 g1=np.median(f['bootstrap_ari'])>=.6 and e['held_ari']>=.4 and e['held_ari']>e['placebo_ari95']
 g2=min(list(f['views'].values())+list(e['held_views'].values()))>=.4
 good=lambda n:e['paired'][n]['gain']>=.01 and e['paired'][n]['conservative_ci'][0]>0
 ps=[np.mean(v) for n,v in e['primary'].items() if n.startswith('placebo')]
 cl=np.mean(e['primary']['cluster'])
 gates=[bool(x) for x in [g1,g2,good('simple') and good('all29'),all(good(n) for n in ('H4','H8_projection','typed','each')),cl<=np.quantile(ps,.05),cl<np.mean(e['primary']['mask']) and e['instrument']['cluster']>=cl]]
 dump(P/'gates.json',dict(gates=gates,passing=sum(gates),placebo_q05=float(np.quantile(ps,.05)),placebo_better=int(sum(v<=cl for v in ps)),cluster=float(cl)))
