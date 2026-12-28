"""Publish only predictive curves and aggregate MAE, not original VB values."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).parent
r=json.loads((root/'held/predictions.json').read_text())['micro']
m=json.loads((root/'held/measurements.json').read_text())
fig,axes=plt.subplots(2,4,figsize=(14,7),sharey=True)
styles=[('BASE','#808080'),('RAW','#235c88'),('RESID','#c35b44'),('PAIR','#258769')]
for j,case in enumerate(range(9,17)):
    a=axes.flat[j];rows=[x for x in m if x['case']==case];n=sum(x['target_status']=='MEASURED' for x in rows)
    for k,color in styles:
        x=[q for q in r[k]['ridge'] if q['case']==case and q['pred_mm'] is not None]
        a.plot([q['run'] for q in x],[q['pred_mm'] for q in x],'.-',c=color,lw=1.5,label=k)
    for q in rows:
        if q['target_status']!='MEASURED':a.axvline(q['run'],c='#c5c5c5',alpha=.5,lw=.7)
    a.set_title(f'Cas {case} | {n}/{len(rows)} cibles mesurées')
    a.set_xlabel('Indice de coupe');a.grid(alpha=.2)
for a in axes[:,0]:a.set_ylabel('VB prédit (mm)')
h,l=axes.flat[0].get_legend_handles_labels();fig.legend(h,l,loc='lower center',ncol=4,frameon=False)
fig.suptitle('S83-C — Prédictions Ridge sur inserts réservés (sans republier les VB originaux)\nTrait gris : cible indisponible ; modèles gelés avant test')
fig.tight_layout(rect=[0,.05,1,.93]);fig.savefig(root/'held_predictions_public.png',dpi=160,metadata={'Software':'S83-C'})
