"""Deterministic summary figure from published tabular results, no re-fitting."""
import json, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
R=Path(__file__).resolve().parent.parent
def read(p):return json.loads((R/p).read_text())
def main(target):
    f=read('root/finite_questions.json')['counts']
    b=read('B/public/result.json')
    c=read('C/public/summary_HELD.json')['summary']
    d=read('D/public/results.json')['reference_duel']
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'font.family':'DejaVu Sans'})
    fig,ax=plt.subplots(2,2,figsize=(12,8),constrained_layout=True)
    fig.patch.set_facecolor('#fafafa')
    fig.suptitle('TLog · S120 — certificats, réactions et références conditionnelles',fontsize=16,fontweight='bold')
    x=ax[0,0]
    vals=[f['early_unique'],f['singleton_without_witness']]
    bar=x.bar(['Unicité avant\nraffinement complet','Singleton supérieur\nsans témoin'],vals,color=['#276c84','#c18034'])
    x.bar_label(bar,fmt='%.0f',padding=3);x.set_ylim(0,max(vals)*1.2)
    x.set_title('A · 196 608 projections (énumération exacte)',loc='left',fontweight='bold');x.set_ylabel('Nombre de questions')
    x=ax[0,1]
    modes=['AMP_Y','ORDER_X','ORDER_Y','AR_X','AR_Y']
    data=b['why']['opposition_by_mechanism_flow']
    opp=[data[m]['opposite_pairs'] for m in modes];same=[data[m]['same_sign_pairs'] for m in modes]
    xx=np.arange(len(modes));x.bar(xx,same,label='Même sens',color='#276c84');x.bar(xx,opp,bottom=same,label='Sens opposés',color='#a94555')
    x.set_xticks(xx,modes,rotation=20);x.set_ylabel('Paires résolues (pas indépendantes)');x.set_title('B · Réactions orientées des estimateurs',loc='left',fontweight='bold');x.legend(loc='upper left',fontsize=8)
    x=ax[1,0]
    for policy,col in [('fixed','#276c84'),('random','#46529d'),('contextual','#bc7d35'),('minimax','#a94555')]:
        rec=c['480|True|nominal|'+policy];x.scatter(rec['mean_cost'],rec['dynamics']['correct'],s=70,color=col,label=policy)
        if policy=='random':
            offset=(4,5)
        elif policy=='contextual':offset=(-25,-15)
        else:offset=(5,-3)
        x.annotate(policy,(rec['mean_cost'],rec['dynamics']['correct']),xytext=offset,textcoords='offset points',fontsize=8)
    x.set_title('C · Acquisition nominale (plafond 480)',loc='left',fontweight='bold');x.set_xlabel('Coût déclaré moyen, calcul inclus');x.set_ylabel('Dynamiques identifiées /40');x.set_ylim(0,44);x.set_xlim(345,455)
    x=ax[1,1]
    lab=['Meilleure R fixe','R=z / 2z','z estimé indépendamment']
    ys=[]
    for key in ['all:S_sync','all:O_async']:
        r=d[key];ys.append([min(r['fixed'].values()),r['model_specific'],r['independent_z_plugin']])
    xx=np.arange(3);x.bar(xx-.17,ys[0],.33,label='Synchrone',color='#276c84');x.bar(xx+.17,ys[1],.33,label='Asynchrone',color='#a94555')
    x.set_xticks(xx,lab,rotation=12,ha='right');x.set_ylabel('MAE logarithmique, inférieur préférable')
    x.set_title('D · Diffusion à transport variable',loc='left',fontweight='bold');x.legend(fontsize=8)
    fig.savefig(target,dpi=150,metadata={'Software':'S120 deterministic plot','Title':'S120 conditional results'})
if __name__=='__main__':main(sys.argv[1])
