"""Deterministic SVG illustrations from archived aggregate JSON only."""
import argparse,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
plt.rcParams.update({'font.family':'DejaVu Sans','svg.hashsalt':'S120D','font.size':10})
def save(fig,p):
    fig.tight_layout();fig.savefig(p,metadata={'Date':None});plt.close(fig)
def main():
    p=argparse.ArgumentParser();p.add_argument('results',type=Path);p.add_argument('spectral',type=Path);p.add_argument('out',type=Path);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    j=json.loads(a.results.read_text());s=json.loads(a.spectral.read_text())
    fig,ax=plt.subplots(1,2,figsize=(10,4))
    for q,label in enumerate(('S_sync','O_async')):
        for z,c in ((1.25,'#b34d36'),(1.5,'#426e88'),(2.0,'#509657')):
            v=j['reference_duel'][f'{z}:{label}'];x=np.array(sorted(float(k[1:]) for k in v['fixed']))
            y=np.array([v['fixed'][f'R{k:g}'] for k in x])
            ax[q].plot(x,y,'o-',color=c,label=f'z={z:g}')
            r=z*(q+1);ax[q].scatter([r],[v['model_specific']],marker='*',s=160,color=c,zorder=3)
        ax[q].set(xlabel='Référence spatiale fixe R',ylabel='MAE logarithmique HELD',title='Rencontres synchrones' if q==0 else 'Intersections asynchrones')
        ax[q].legend();ax[q].grid(alpha=.2)
    fig.suptitle('La référence dépend de la loi de transport (* : hypothèse conditionnelle préfixée)')
    save(fig,a.out/'reference_duel.svg')
    fig,ax=plt.subplots(1,2,figsize=(10,4.4))
    names=[('D4_z1.5','original'),('D4_z1.5_projection2','projection 2 axes'),('D4_z1.5_wrap8','tore L=8'),('D4_z1.5_cadence4','cadence /4'),('D4_z1.5_bins2','bins 2')]
    for n,label in names:
        v=j['conditions'][n];x=v['physical_endpoints'];Y=np.array(v['pair_counts']['HELD']['mean']);SE=np.array(v['pair_counts']['HELD']['block_SE'])
        for q in range(2):
            line=ax[q].errorbar(x,Y[:,q],yerr=SE[:,q],fmt='o-',capsize=2,label=label)
            e=s['conditions'][n].get('kernel_expected_counts')
            if e is not None:ax[q].plot(x,np.asarray(e)[:,q],'--',color=line[0].get_color(),alpha=.55)
    for q in range(2):
        ax[q].set(xscale='log',yscale='log',xlabel='Temps simulé physique',ylabel='Compte cumulé moyen HELD',title='S synchrones' if q==0 else 'O asynchrones')
        ax[q].grid(alpha=.2)
    ax[1].legend(fontsize=8,loc='upper left');fig.suptitle('Mêmes marches D4, z=1,5 : effet des opérateurs d’observation')
    save(fig,a.out/'observation_controls.svg')
    fig,ax=plt.subplots(1,2,figsize=(10,4.2))
    for name,v in s['conditions'].items():
        if any(k in name for k in ('projection','cadence','bins','wrap')):continue
        model=v['declared_asymptotic_spectral_d'];finite=v['finite_scale_d_s_from_independent_kernel'];emp=v['empirical_d_s_DEV']
        ax[0].scatter(model,finite,color='#426e88',label='Noyau fini' if name=='D1_z1.25' else None)
        if emp is not None:ax[0].scatter(model,emp,color='#b34d36',marker='x',s=70,label='Retour empirique qualifié' if name=='D1_z1.5' else None)
        zz=j['conditions'][name]['declared_z'];zhat=v['median_transport_z_DEV'];ax[1].scatter(zz,zhat,color='#509657')
    ax[0].plot([0,9],[0,9],'k--',alpha=.4);ax[0].set(xlabel='2D/z déclaré',ylabel='d_s indépendant / fini',title='Dimension spectrale');ax[0].legend(fontsize=8)
    ax[1].plot([1,2.2],[1,2.2],'k--',alpha=.4);ax[1].set(xlabel='z déclaré',ylabel='z estimé depuis rayon médian DEV',title='Transport indépendant')
    for q in ax:q.grid(alpha=.2)
    fig.suptitle('Géométrie, transport et dimension spectrale : trois mesures distinctes')
    save(fig,a.out/'spectral_transport.svg')
if __name__=='__main__':main()
