"""Deterministic plots of archived results. No labels or images used in predictive features."""
import argparse,gzip,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':130})
def save(fig,out,name):
    fig.savefig(out/(name+'.png'),dpi=150,bbox_inches='tight',metadata={'Software':'S82-D deterministic evidence plot'})
    # SVG id salts permit exact replay on same toolchain; suppress timestamps.
    with matplotlib.rc_context({'svg.hashsalt':'S82-D-v1'}):fig.savefig(out/(name+'.svg'),bbox_inches='tight',metadata={'Date':None})
    plt.close(fig)
def main():
    p=argparse.ArgumentParser();p.add_argument('--held',default='held');p.add_argument('--dev',default='dev');p.add_argument('--out',default='visuals');a=p.parse_args()
    held,dev,out=Path(a.held),Path(a.dev),Path(a.out);out.mkdir(parents=True,exist_ok=True)
    s=json.loads((held/'summary.json').read_text());fit=json.loads((dev/'fit.json').read_text())
    ff=json.loads(gzip.decompress((held/'features.json.gz').read_bytes()));gg=json.loads((held/'groups.json').read_text())
    by={(r['id'],r['W'],r['n'],r['shift']):r for r in ff}
    ser=s['gates']['G3_predictive']['cells']; vmax=max(.1,max(abs(x['gain']) for x in ser))
    fig,axs=plt.subplots(1,2,figsize=(8.3,4.5),layout='constrained')
    for ax,model in zip(axs,['Ridge','ExtraTrees']):
        M=np.array([[next(x['gain'] for x in ser if x['W']==w and x['H']==h and x['method']==model) for h in [64,128,256]] for w in [64,128,256]])
        im=ax.imshow(M,vmin=-vmax,vmax=vmax,cmap='RdBu')
        for i in range(3):
            for j in range(3): ax.text(j,i,f'{M[i,j]:+.3f}',ha='center',va='center',color='white' if abs(M[i,j])>.6*vmax else 'black')
        ax.set(xticks=range(3),xticklabels=['64','128','256'],yticks=range(3),yticklabels=['64','128','256'],xlabel='Horizon futur H',ylabel='Fenêtre passée W',title=model)
    fig.colorbar(im,ax=axs,shrink=.85,label='MAE simple − MAE enrichie (positif = gain)')
    fig.suptitle('S82-D — Neuf orientations, 160 groupes propres réservés\nSimulation, 64 paquets identiques par vue; aucun refit')
    save(fig,out,'orientations_mae')
    fig,axs=plt.subplots(1,3,figsize=(11,4.6),sharex=True,sharey=True,layout='constrained')
    for ax,fam in zip(axs,['stable','new_interaction','hidden_bias']):
        rr=[by[(g['id'],128,64,False)] for g in gg if g['kind']==fam]
        d=np.array([r['sample_truth_D'] for r in rr]);fv=[r['flow']['free'] for r in rr];fixed=[r['flow'][fit['flow']['best_fixed']] for r in rr];gc=[r['geo_cal'][1] for r in rr]
        ax.scatter(d,fv,label='Flot libre',s=20,alpha=.70,edgecolors='none',color='#006E9A')
        ax.scatter(d,fixed,label=fit['flow']['best_fixed'],s=20,alpha=.7,marker='x',color='#DB5B3B')
        xx=[i for i,g in enumerate(gc) if g is not None];ax.scatter(d[xx],np.array(gc,dtype=object)[xx].astype(float),label='LB calibré',s=16,alpha=.5,marker='^',color='#5B8C2A')
        ax.plot([1.6,6.4],[1.6,6.4],'k--',lw=1,alpha=.55)
        ax.set(xlim=(1.6,6.4),xlabel='D moyen aux temps acquis',title={'stable':'Nominal stable','new_interaction':'Interaction différente','hidden_bias':'Biais latent'}[fam]);ax.grid(alpha=.12)
    axs[0].set_ylabel('Valeur estimée / descripteur');axs[-1].legend(fontsize=8,loc='upper left')
    fig.suptitle('S82-D — Deux voies conservées séparément\nW128, n64 ; nuage non homogène hors stable, LB descriptif')
    save(fig,out,'dimension_measurement')
    fig,ax=plt.subplots(figsize=(10.5,4.5),layout='constrained')
    fams=['stable','step','oscillation','stairs','new_interaction','two_couplings','hidden_bias','rapid_alias']
    values=[[s['C7_global_max'][g['id']] for g in gg if g['kind']==fam] for fam in fams]
    ax.boxplot(values,showfliers=True,tick_labels=['Stable','Saut','Oscillation','Escalier','Interaction\nchangée','Deux\ncouplages','Biais\nlatent','Alias\nrapide'])
    ax.axhline(fit['c7_threshold'],ls='--',color='#B82D38',lw=1.8,label='Seuil CAL préfigé q95')
    ax.set(ylabel='Maximum C7 sur les 12 vues',title='S82-D — Qualification de l’adéquation du flot scalaire\nTous les groupes HELD (nominal et transfert), pas un test d’identité physique')
    ax.legend();ax.grid(axis='y',alpha=.25)
    save(fig,out,'C7_support')
    fig,axs=plt.subplots(1,3,figsize=(11,4.7),sharey=True,layout='constrained')
    # First rapid_alias group in generation order, not selected by results.
    gid=next(g['id'] for g in gg if g['kind']=='rapid_alias')
    for w,ax in zip([64,128,256],axs):
        rows=[by[(gid,w,n,sh)] for n,sh in [(32,False),(64,False),(128,False),(64,True)]]
        xx=np.arange(4);labels=['32','64','128','64\nphase B']
        ax.plot(xx,[r['sample_truth_D'] for r in rows],'o-',label='D moyen échantillonné',color='#141414')
        ax.plot(xx,[r['full_truth_D'] for r in rows],'--',label='D sur fenêtre entière',color='#777777')
        ax.plot(xx,[r['flow']['free'] for r in rows],'s-',label='D flot',color='#006E9A')
        ax.plot(xx,[np.nan if r['geo_cal'][1] is None else r['geo_cal'][1] for r in rows],'^-',label='LB calibré',color='#5B8C2A')
        ax.set(xticks=xx,xticklabels=labels,title=f'W={w}',xlabel='Nombre de paquets et phase')
        ax.axhline(4,color='#B82D38',alpha=.5,lw=1);ax.grid(alpha=.2)
    axs[0].set_ylabel('Dimension / descripteur')
    axs[-1].legend(fontsize=8,loc='best')
    fig.suptitle(f'S82-D — Sensibilité à la cadence (premier témoin alias {gid})\nMême système, même durée, mesures géométriques et dynamiques distinctes')
    save(fig,out,'alias_multiscale')
if __name__=='__main__':main()
