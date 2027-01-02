"""S121 deterministic figure, sourced from qualified reports without refitting."""
from pathlib import Path
import json,sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent.parent
def read(p):return json.loads((R/p).read_text())
def main(path):
    a=read('A/public/results_extension.json')['reference_duel']['extension_qualified']
    b=read('B/public/result.json')
    c=read('C/public/summary_HELD.json')['summary']
    d=read('D/public/droplet_R1_results.json')['summary']
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'font.family':'DejaVu Sans'})
    fig,ax=plt.subplots(2,2,figsize=(12,8),constrained_layout=True)
    fig.patch.set_facecolor('#fafafa');fig.suptitle("TLog · S121 — spectre, spatial, acquisition et mesure réelle",fontsize=15,fontweight='bold')
    x=ax[0,0];refs=[2,3,4,5,6]
    x.plot(refs,[a['S_sync']['DEV_return_spectral']['R'+str(r)] for r in refs],'o-',label='Synchrone',color='#276c84')
    x.plot(refs,[a['O_async']['DEV_return_spectral']['R'+str(r)] for r in refs],'o-',label='Asynchrone',color='#a94555')
    for t,col in [('S_sync','#276c84'),('O_async','#a94555')]:x.axhline(a[t]['analytic_kernel'],ls='--',color=col,alpha=.7,label='Noyau exact' if t=='S_sync' else None)
    x.set_xticks(refs);x.set_xlabel('Référence spectrale R');x.set_ylabel('MAE log réservée');x.set_title('A · Fractales m7/m8 (8 conditions)',loc='left',fontweight='bold');x.legend(fontsize=8)
    x=ax[0,1];v=[b['graph_witness'][k]['edges'] for k in ['N','C3']]
    bb=x.bar(['Graphe de référence','Graphe modifié'],v,color=['#276c84','#a94555'])
    x.bar_label(bb,fmt='%.0f',padding=3);x.set_ylim(0,450);x.set_ylabel('Nombre d’arêtes');x.set_title('B · Topologies distinctes, observations identiques',loc='left',fontweight='bold')
    x.text(.5,.12,'29 champs identiques sur les alias\nLe capteur de connectivité est complémentaire',transform=x.transAxes,ha='center',bbox=dict(fc='white',ec='#bbbbbb',alpha=.95),fontsize=9)
    x=ax[1,0];policies=['simple','mc_plan','fixed','random'];xx=np.arange(4)
    for off,mode,col,label in ((-.17,'question','#276c84','Arrêt par question'),(.17,'all','#c18034','Arrêt global')):
        m=[c[f'nominal|10500|True|{mode}|{p}']['mean_cost'] for p in policies]
        bars=x.bar(xx+off,m,.33,color=col,label=label)
        x.bar_label(bars,labels=[str(c[f'nominal|10500|True|{mode}|{p}']['correct'])+'/20' for p in policies],padding=2,fontsize=8)
    x.set_xticks(xx,['Simple','MC-plan','Fixe','Aléatoire']);x.set_ylim(0,11000);x.set_ylabel('Coût déclaré moyen');x.set_title('C · 20 mondes réservés nominaux, même plafond',loc='left',fontweight='bold');x.legend(fontsize=8)
    x=ax[1,1];m=d['macro_MAE'];vals=[m['Gaussian'],m['empirical_prefix']]
    bar=x.bar(['Gaussien isotrope','Retour empirique préfixe'],vals,color=['#c18034','#276c84'])
    x.bar_label(bar,labels=[f'{v:.5f}' for v in vals],padding=3);x.set_ylim(0,max(vals)*1.25)
    x.set_ylabel('MAE des fréquences de retour');x.set_title('D · Quatre gouttelettes réelles réservées',loc='left',fontweight='bold')
    fig.savefig(path,dpi=150,metadata={'Software':'S121 deterministic plot','Title':'S121 results'})
if __name__=='__main__':main(sys.argv[1])
