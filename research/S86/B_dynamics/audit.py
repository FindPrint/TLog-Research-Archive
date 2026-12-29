"""Frozen visualization and gate summary."""
from run import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
if sys.argv[1]=='dev':
 d=read(P/'DEV.json.gz')
 assert len(d['rows'])==1602 and len(d['nulls'])==456 and len(d['embed'])==105
 u={r['group'] for r in d['rows']};assert len(u)==267
 z={'groups':len(u),'rows':len(d['rows']),'nulls':len(d['nulls']),'embed':len(d['embed']),'statuses':dict(collections.Counter(v['status'] for r in d['rows'] for v in r['fields'].values()))}
 dump(P/'DEV_audit.json',z)
else:
 e=read(P/'result.json');d=read(P/'HELD.json.gz')
 assert len(d['rows'])==1602 and len(d['nulls'])==456 and len(d['embed'])==105
 fields=('TwoNN','LevinaBickel','CorrelationD2','InformationD1');dim=e['dimension']['128/projection']
 alias=len(e['aliases'])==81 and all(a['signal_equal'] and a['fields_equal'] and a['opposite_chaos'] for a in e['aliases'])
 def wins(name):return [k for k,v in e['primary'].items() if v['paired'][name][0]>=.01 and v['paired'][name][1]>0]
 def mean(t,k):return float(np.mean(e['primary'][t][k]))
 chaosgain=mean('chaos','axis1_all29')-mean('chaos','all29')
 g5=all(dim[k]['n']>=.8*dim[k]['total'] and dim[k]['mae']<=.5 and dim[k]['ref4_mismatch']/dim[k]['n']<=.1 for k in fields)
 g6=all(v['total']>0 and v['switches']/v['total']<=.1 for v in e['embed'].values())
 g7=all(e['nulls']['iaaft/linfast'][k][1]>=3 and e['nulls']['iaaft/linfast'][k][0]==0 for k in fields)
 gains={k:sum(v['simple']-v['all29']>=.01 for v in ds.values()) for k,ds in e['orientation'].items()}
 g8=sum(x>=(3 if k=='transition' else 5) for k,x in gains.items())>=4
 gates=[bool(v) for v in (alias,len(wins('all29'))>=4,len(wins('H8_projection'))>=4,chaosgain>=.03,g5,g6,g7,g8)]
 dump(P/'gates.json',dict(gates=gates,passing=sum(gates),all29_wins=wins('all29'),H8_wins=wins('H8_projection'),chaos_projection_gain=chaosgain,orientation_wins=gains))
 fig,axs=plt.subplots(1,2,figsize=(13,5),layout='constrained')
 t=list(TASKS);names=('simple','all29','H4','H8_projection','typed');x=np.arange(len(t))
 for j,n in enumerate(names):axs[0].bar(x+(j-2)*.16,[mean(k,n) for k in t],width=.16,label=n)
 axs[0].set_xticks(x,t,rotation=35);axs[0].set_ylabel('Brier binaire ↓');axs[0].set_title('Comparaison des huit cibles — 128');axs[0].legend(fontsize=7)
 for k in fields:
  rs=[r for r in d['rows'] if r['n']==128 and r['view']=='projection' and r['truth']['support_dim'] is not None and valid(r['fields'][k]['value'])]
  axs[1].scatter([r['d'] for r in rs],[r['fields'][k]['value'] for r in rs],s=8,alpha=.35,label=k)
 axs[1].plot([1,10],[1,10],'k--',label='D = mesure');axs[1].axhline(4,color='red',ls=':');axs[1].set_xlabel('Dimension de support déclarée');axs[1].set_ylabel('Estimation instrumentale');axs[1].set_title('Estimands distincts, projection scalaire');axs[1].legend(fontsize=7)
 fig.savefig(P/'atlas.png',dpi=160);plt.close(fig)
 fig,axs=plt.subplots(2,4,figsize=(12,6),layout='constrained')
 for ax,k in zip(axs.flat,TASKS):
  data=np.full((3,3),np.nan)
  for i,a in enumerate(NS):
   for j,b in enumerate(NS):
    v=e['orientation'][k].get(f'{a}->{b}')
    if v:data[i,j]=v['simple']-v['all29']
  im=ax.imshow(data,vmin=-.15,vmax=.15,cmap='coolwarm_r');ax.set_xticks(range(3),NS);ax.set_yticks(range(3),NS);ax.set_title(k)
  for i,j in itertools.product(range(3),range(3)):
   if np.isfinite(data[i,j]):ax.text(j,i,f'{data[i,j]:.2f}',ha='center',va='center',fontsize=8)
 fig.colorbar(im,ax=axs,label='Brier simple − Brier 29 champs (positif = gain)')
 fig.savefig(P/'orientation.png',dpi=160);plt.close(fig)
