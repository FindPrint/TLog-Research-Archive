"""Visualize measured wear separately from predictions and withheld supports."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).parent
def get(x):return json.loads((ROOT/x).read_text())
def main():
    p=get('held/predictions.json')['micro'];obs=get('held/measurements.json');sm=get('held/summary.json')
    fig,ax=plt.subplots(2,4,figsize=(16,8),sharey=True)
    styles=[('RAW','#2c648c'),('RESID','#bf5848'),('PAIR','#2c8c62'),('BASE','#909090')]
    for k,case in enumerate(range(9,17)):
        a=ax.flat[k];rr=sorted([r for r in obs if r['case']==case],key=lambda v:v['run'])
        runs=[r['run'] for r in rr];ys=[r['vb_mm'] for r in rr]
        ix=[i for i,y in enumerate(ys) if y is not None]
        a.scatter([runs[i] for i in ix],[ys[i] for i in ix],c='black',s=21,zorder=8,label='VB mesuré')
        for model,color in styles:
            v=[r for r in p[model]['ridge'] if r['case']==case and r['pred_mm'] is not None]
            if v:a.plot([r['run'] for r in v],[r['pred_mm'] for r in v],'.-',c=color,alpha=.9,lw=1.4,label=model)
        for run,vb in zip(runs,ys):
            if vb is None:a.axvline(run,color='#c9c9c9',alpha=.5,lw=.7)
        a.set_title(f'Insert/cas {case} • {len(ix)}/{len(rr)} VB')
        a.set_xlabel('Coupe, indice déclaré');a.grid(alpha=.15)
    for a in ax[:,0]:a.set_ylabel('Usure de flanc VB (mm)')
    h,l=ax.flat[0].get_legend_handles_labels();fig.legend(h,l,loc='lower center',ncol=5,frameon=False)
    fig.suptitle('S83-C • Prédictions Ridge gelées avant réserve, cibles VB mesurées (points noirs)\nTrait gris vertical : VB absent, jamais interpolé',fontsize=14)
    fig.tight_layout(rect=[0,.055,1,.93]);fig.savefig(ROOT/'held_wear_trajectories.png',dpi=160,metadata={'Software':'S83-C'})
    fig,axs=plt.subplots(1,2,figsize=(12,4.5),sharey=True)
    for j,l in enumerate(['ridge','et']):
        a=axs[j]
        branches=['BASE','RAW','RAW_HIST','RESID','TREND','PAIR','RAW_RESID']
        # Partial-case scores only, each group explicit; no fake global average.
        for i,case in enumerate(range(9,17)):
            vals=[sm['scores']['micro'][b][l]['by_case'][str(case)]['mae'] for b in branches]
            a.plot(range(len(branches)),[float('nan') if v is None else v for v in vals],'.-',label=str(case))
        a.set_xticks(range(len(branches)),branches,rotation=40,ha='right');a.set_title(l);a.grid(alpha=.2)
    axs[0].set_ylabel('MAE VB (mm) par cas, ≥3 cibles');axs[1].legend(title='Cas',fontsize=7,ncols=2)
    fig.suptitle('S83-C • Comparaisons appariées sur nouveaux inserts, pas de faux agrégat global')
    fig.tight_layout(rect=[0,0,1,.94]);fig.savefig(ROOT/'held_case_scores.png',dpi=160,metadata={'Software':'S83-C'})
if __name__=='__main__':main()
