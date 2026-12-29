#!/usr/bin/env python3
"""Descriptive figures, fixed panel definitions; no model fit or inference."""
import argparse,gzip,json,pathlib,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams["svg.hashsalt"]="TLog-S84-A-visualization"
p=argparse.ArgumentParser();p.add_argument('held');p.add_argument('out');a=p.parse_args();H=pathlib.Path(a.held);O=pathlib.Path(a.out);O.mkdir(parents=True,exist_ok=True)
with gzip.open(H/'scores.json.gz','rt') as f:s=json.load(f)
t=s['model_scores'];M='meso/meso/';HORIZONS=['micro','meso','macro'];views=['full','raw','trend','residual','pair','triple']
fig,ax=plt.subplots(2,2,figsize=(14,10),constrained_layout=True)
colors=['#295779','#5C946E','#CA8342']
for j,k in enumerate(['simple','29','H8']):
 x=np.arange(len(views));y=[t[M+v+'/'+k]['all']['Brier'] for v in views]
 ax[0,0].bar(x+(j-1)*.24,y,.24,label=k,color=colors[j])
ax[0,0].set_xticks(np.arange(len(views)),views);ax[0,0].set_ylabel('Brier (plus bas = meilleur)');ax[0,0].set_title('Détection méso, mêmes acquisitions totales');ax[0,0].set_ylim(0,.34);ax[0,0].legend(loc='upper center',ncol=3)
for k,aa in [('full/simple',ax[0,1]),('triple/H8',ax[1,0])]:
 A=np.array([[t[h+'/'+q+'/'+k]['all']['Brier'] for q in HORIZONS]for h in HORIZONS])
 im=aa.imshow(A,vmin=0,vmax=.5,cmap='viridis_r')
 for i,j in np.ndindex(A.shape):aa.text(j,i,f'{A[i,j]:.3f}',ha='center',va='center',color='white' if A[i,j]>=.25 else 'black',fontsize=12)
 aa.set_xticks(range(3),HORIZONS);aa.set_yticks(range(3),HORIZONS);aa.set_xlabel('Horizon cible');aa.set_ylabel('Horizon observé');aa.set_title(k+' : Brier, neuf orientations');fig.colorbar(im,ax=aa,shrink=.85)
g=s['gates'][:5]
y=np.arange(5);x=np.array([r['gain'] for r in g]);lo=np.array([r['ci95'][0] for r in g]);hi=np.array([r['ci95'][1] for r in g])
ax[1,1].errorbar(x,y,xerr=[x-lo,hi-x],fmt='o',color='#31577E',capsize=3)
ax[1,1].axvline(0,ls='--',color='#777777');ax[1,1].axvline(.01,ls=':',color='#BD602E');ax[1,1].set_yticks(y,[f'G{i}' for i in range(1,6)]);ax[1,1].invert_yaxis();ax[1,1].set_xlabel('Gain Brier absolu, IC95 apparié');ax[1,1].set_title('Portes d’efficacité préenregistrées')
fig.suptitle('S84-A — Comparaisons synthétiques ; pas de validation physique',fontsize=16)
for ext in ('png','svg'):fig.savefig(O/f'S84_A_scores.{ext}',dpi=160,metadata={'Date':None} if ext=='svg' else None)
plt.close(fig)
