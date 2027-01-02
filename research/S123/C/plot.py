import argparse,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'svg.hashsalt':'S123C','font.family':'DejaVu Sans','font.size':10})
p=argparse.ArgumentParser();p.add_argument('--result',required=True);p.add_argument('--output',required=True);a=p.parse_args()
r=json.loads(Path(a.result).read_text()); g=r['geometry_summary']; ph=r['physical_summary']['HELD']
names=['native_twonn','native_lb','f3_twonn','f3_lb','pca95','direct_rank']
labels=['TwoNN\nnatif','LB\nnatif','TwoNN\nF3','LB\nF3','PCA95','rang\ndirect']
fig,ax=plt.subplots(2,2,figsize=(12,8.2),constrained_layout=True)
x=np.arange(len(names));w=.36
for i,(view,label,col) in enumerate([('raw','brut','#266abd'),('rotate','rotation','#e78e3f')]):
 ax[0,0].bar(x+(i-.5)*w,[g[view][m]['mae_observed'] for m in names],w,label=label,color=col)
ax[0,0].set_xticks(x,labels);ax[0,0].set_ylabel('MAE vs rang connu');ax[0,0].set_title('80 groupes HELD · métrique brute vs tournée');ax[0,0].legend()
x=np.arange(5);names2=names[:-1]
for i,(view,label,col) in enumerate([('raw','brut','#266abd'),('rotate','rotation','#e78e3f'),('rotate_cap160','rotation + cap160','#a7497c')]):
 ax[0,1].bar(x+(i-1)*.25,[g[view][m]['cal_mae_observed'] for m in names2],.25,label=label,color=col)
ax[0,1].set_xticks(x,labels[:-1]);ax[0,1].set_ylabel('MAE D après calibration DEV');ax[0,1].set_title('La calibration ne garantit pas le transfert');ax[0,1].legend(fontsize=8)
for q,c in zip(range(3),['#23856e','#3869bd','#a7497c']):
 xs=np.arange(1,11);ys=[ph[str(q)]['ref_mae'][str(i)] for i in xs]
 ax[1,0].plot(xs,ys,'o-',label=f'q={q}',c=c)
ax[1,0].set_xticks(xs);ax[1,0].set_xlabel('Référence fixe R');ax[1,0].set_ylabel('MAE de pente h');ax[1,0].set_title('Une même loi de retour · trois moments');ax[1,0].legend()
S=r['physical_summary']['geometry_to_shell']
methods=['known_observed_dim','known_intrinsic_dim','f3_lb'];label2=['rang observé','D latent','LB F3']
for j,(k,label,col) in enumerate([('mae_observed_shell','retour observé','#23856e'),('mae_latent_shell','retour latent','#c75151')]):
 ax[1,1].bar(np.arange(3)+(j-.5)*.36,[S['projection:'+m][k] for m in methods],.36,label=label,color=col)
ax[1,1].set_xticks(np.arange(3),label2);ax[1,1].set_ylabel('MAE h, après projection');ax[1,1].set_title('Projection : dimension observable ≠ dimension latente');ax[1,1].legend()
fig.suptitle('S123-C | Invariance et référence conditionnelle — expérience synthétique',fontsize=16,fontweight='bold')
out=Path(a.output); fig.savefig(out,format=out.suffix[1:],dpi=130,metadata={'Date':None} if out.suffix=='.svg' else None)
