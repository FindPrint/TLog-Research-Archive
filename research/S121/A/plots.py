"""Deterministic SVGs from aggregate results only."""
import argparse,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'S121A','font.size':10})
def save(f,p):f.tight_layout();f.savefig(p,metadata={'Date':None});plt.close(f)
def main():
    p=argparse.ArgumentParser();p.add_argument('initial',type=Path);p.add_argument('extension',type=Path);p.add_argument('out',type=Path);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    j=json.loads(a.initial.read_text());e=json.loads(a.extension.read_text());d={**j['conditions'],**e['conditions']}
    fig,ax=plt.subplots(1,2,figsize=(10,4))
    levels=[3,4,6,7,8];names=['gasket_m3_k3','gasket_m4_k1','gasket_m6_k1','gasket_m7_k1','gasket_m8_k1']
    v=[d[n]['finite_qualification']['factor_return_over_plateau_at_8192'] for n in names]
    ax[0].bar(levels,v,color=['#b8755a' if z<5 else '#4e9278' for z in v],width=.6);ax[0].axhline(5,ls='--',color='k',label='garde préfixée')
    ax[0].set(title='Retour de facteur vs plateau',xlabel='Niveau du gasket',ylabel='p(8192)/(1/V)',yscale='log');ax[0].legend()
    k=np.arange(1,5);theory=[d[f'gasket_m8_k{i}']['theoretical_spectral_dimension'] for i in k]
    observed=[d[f'gasket_m8_k{i}']['finite_product_d_s_DEV'] for i in k]
    geometry=[d[f'gasket_m8_k{i}']['theoretical_fractal_dimension'] for i in k]
    ax[1].plot(k,theory,'o-',label='spectral théorique');ax[1].plot(k,observed,'s-',label='spectral DEV fini');ax[1].plot(k,geometry,'^-',label='géométrique fractal')
    ax[1].axhline(4,ls='--',color='k',alpha=.5);ax[1].set(xticks=k,title='Dimensions non interchangeables',xlabel='Nombre de facteurs',ylabel='Dimension');ax[1].legend(fontsize=8)
    fig.suptitle('Géométrie fractale : échec de taille initial, extension qualifiée sans déplacer la garde')
    save(fig,a.out/'finite_and_dimension.svg')
    fig,ax=plt.subplots(1,2,figsize=(10,4))
    refs=[2,3,4,5,6]
    for i,obs in enumerate(('S_sync','O_async')):
        q=e['reference_duel']['extension_qualified'][obs]
        for f,label,color in [('DEV_return_spectral','spectral DEV','#427b96'),('theoretical_spectral','spectral théorique','#347959'),('geometric_fractal','géométrique','#b45b3c'),('ambient_embedding','ambiant','#7955a3')]:
            ax[i].plot(refs,[q[f][f'R{r}'] for r in refs],'o-',label=label,color=color)
        ax[i].axhline(q['analytic_kernel'],ls=':',color='k',label='noyau exact')
        ax[i].set(xlabel='Référence R',ylabel='MAE log HELD',title='Rencontres synchrones' if i==0 else 'Intersections asynchrones',xticks=refs);ax[i].grid(alpha=.2)
    ax[1].legend(fontsize=8);fig.suptitle('Extension m7/m8 qualifiée : références conditionnelles 2 et 4 en spectral')
    save(fig,a.out/'reference_duel.svg')
if __name__=='__main__':main()
