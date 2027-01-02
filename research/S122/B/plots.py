"""Deterministic SVG figures from frozen S122-B scores."""
import argparse,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'S122B','font.size':10})
def main():
    p=argparse.ArgumentParser();p.add_argument('results',type=Path);p.add_argument('out',type=Path);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    j=json.loads(a.results.read_text());r=j['prediction'];fig,ax=plt.subplots(2,2,figsize=(10,7))
    opts=[('shape_power','forme+puissance','#b8755a'),('all29','+29','#427b96'),('all29_signed','+contrastes signés','#7955a3'),('direct_phase','courant+phase','#347959'),('projection_all29','projection +29','#999999')]
    for i,m in enumerate(('drift','vortex')):
        for k,mod in enumerate(('LR','ET')):
            a0=ax[i,k]
            for n,label,c in opts:
                a0.plot([64,128,256],[r[f'{m}:{t}:Qdir'][n]['models'][mod]['clean']['brier'] for t in (64,128,256)],'o-',label=label,color=c)
            a0.axhline(.25,color='k',ls='--',alpha=.4,label='probabilité .5')
            a0.set(title=f'{m} / {mod}',xlabel='Ticks observés',ylabel='Brier direction HELD',xticks=[64,128,256]);a0.grid(alpha=.2)
    ax[0,1].legend(fontsize=8);fig.suptitle('Même noyau de retour, direction différente : information orientée')
    fig.tight_layout();fig.savefig(a.out/'direction_scale.svg',metadata={'Date':None});plt.close(fig)
    fig,ax=plt.subplots(1,2,figsize=(10,4))
    for i,m in enumerate(('drift','vortex')):
        v=r[f'{m}:256:Qdir'];names=['clean','noise','coarse','reflected'];x=np.arange(4)
        for k,(n,label,c) in enumerate(opts[1:4]):
            a0=ax[i];a0.bar(x+(k-1)*.24,[v[n]['models']['ET'][z]['accuracy'] for z in names],width=.22,label=label,color=c)
        a0.set(title=m,xticks=x,xticklabels=['Brut','Bruit','Résolution','Réflexion'],ylim=(0,1.05),ylabel='Exactitude ET HELD');a0.axhline(.5,color='k',ls='--',alpha=.4);a0.grid(axis='y',alpha=.2)
    ax[1].legend(fontsize=8);fig.suptitle('Transfert du modèle gelé : le capteur peut inverser ou effacer le courant')
    fig.tight_layout();fig.savefig(a.out/'held_interventions.svg',metadata={'Date':None});plt.close(fig)
if __name__=='__main__':main()
