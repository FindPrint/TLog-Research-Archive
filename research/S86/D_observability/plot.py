"""Descriptive graph from compact held results only."""
import json,pathlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=pathlib.Path(__file__).resolve().parent
r=json.loads((P/'held/results.json').read_text())
fig,ax=plt.subplots(1,2,figsize=(10,4.2))
for a,col in [('redundant','#9b4543'),('complement','#216b9a')]:
    q=r['risk'][a];ax[0].plot([x['coverage']*100 for x in q],[x['risk']*100 for x in q],'o-',label={'redundant':'redondant','complement':'complémentaire'}[a],color=col)
    ax[0].plot([x['coverage']*100 for x in q],[x['oracle_bound']*100 for x in q],'--',color=col,alpha=.6)
ax[0].set(title='Risque et couverture (480 décisions)',xlabel='Couverture (%)',ylabel='Erreur (%)',ylim=(-2,55))
ax[0].plot([],[],'--',color='gray',label='borne oracle');ax[0].legend(fontsize=8)
labels=['AR','Phase','Signal']
v=[r['nulls'][n]['complement']['independent_ar']['rate']*100 for n in ['independent_ar','random_phase']]+[0]
# The signal bar for the AR-only threshold was not recorded, so mark as missing.
v[-1]=float('nan')
w=[r['nulls'][n]['complement']['union']['rate']*100 for n in ['independent_ar','random_phase']]+[r['C7_signal_exceedance']['complement']['fraction']*100]
x=[0,1,2];ax[1].bar([i-.18 for i in x],v,.35,label='Seuil AR seul',color='#c88f39');ax[1].bar([i+.18 for i in x],w,.35,label='Seuil union',color='#216b9a')
ax[1].set_xticks(x,labels);ax[1].set(title='C7 : dépassements (complément)',ylabel='Dépassements (%)',ylim=(0,35));ax[1].legend(fontsize=8);ax[1].text(2,2,'AR seul :\nnon calculé',ha='center',fontsize=7)
for i in x: ax[1].text(i+.18,.5,'0 %',ha='center',color='#216b9a',fontsize=8)
fig.tight_layout();fig.savefig(P/'S86D_risk_nulls.png',dpi=170)
