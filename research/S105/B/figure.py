"""Visual explanation only: read frozen DEV world 0 and serialized held metrics."""
import gzip,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
matplotlib.rcParams['svg.hashsalt']='S105-B'
import matplotlib.pyplot as plt
import numpy as np
H=Path(__file__).parent
r=json.loads((H/'results.json').read_text())
g=json.loads(gzip.decompress((H/'worlds/DEV/000.json.gz').read_bytes()))
fig=plt.figure(figsize=(12,8.5),layout='constrained')
gs=fig.add_gridspec(2,3,height_ratios=[1,1])
for i,(arm,title,col) in enumerate([('COMP_POS','Sens + (DEV 0)','#037a76'),('COMP_NEG','Sens − (DEV 0)','#d7603b')]):
    ax=fig.add_subplot(gs[0,i]);x=np.array(g['signals']['target'][:48]);y=np.array(g['signals'][arm][:48])
    ax.scatter(x,y,s=10,color='#626e78',alpha=.75,label='mêmes points')
    ax.plot(x,y,color=col,lw=1.4,alpha=.75)
    for j in [5,16,30,41]:
        ax.annotate('',(x[j+1],y[j+1]),(x[j],y[j]),arrowprops=dict(arrowstyle='-|>',color=col,lw=1.5))
    ax.set(xlim=(-1.8,1.8),ylim=(-1.6,1.6),xlabel='Flux x',ylabel='Flux y',title=title)
    ax.set_aspect('equal');ax.grid(alpha=.2)
ax=fig.add_subplot(gs[0,2]);ax.axis('off')
ax.text(0,.95,'Même ensemble de points\n≠ même orientation',fontsize=15,weight='bold',va='top')
ax.text(0,.67,'Chaque flèche nécessite\nl’ordre réel des mesures.\nSans cet ordre, les deux\nétats sont exactement\nindiscernables (PHASE).',fontsize=12,va='top')
ax.text(0,.18,'Exemple synthétique DEV,\nchoisi avant toute lecture\ndes scores HELD.',fontsize=10,va='top',color='#53636e')
for j,f in enumerate(('PHASE','COUPLE')):
    ax=fig.add_subplot(gs[1,j])
    labels=['Redondant\nTEM','Compl.\nTRANS','Compl.\nTEM','TEM+29','TEM+signes']
    keys=[('RED','TEMP_SIMPLE'),('COMP','TRANS_SIMPLE'),('COMP','TEMP_SIMPLE'),('COMP','TEMP_PLUS29'),('COMP','TEMP_SIGNED')]
    pos=np.arange(len(keys));width=.36
    for i,(m,col) in enumerate([('LR','#037a76'),('ET','#d7603b')]):
        vals=[r['held_models']['|'.join((*k,m))]['by_mechanism'][f]['Brier'] for k in keys]
        ax.bar(pos+(i-.5)*width,vals,width,label=m,color=col)
    ax.axhline(.25,ls='--',color='grey',lw=1)
    ax.set_xticks(pos,labels,fontsize=8);ax.set_ylabel('Brier (plus bas = mieux)');ax.set_ylim(0,.32);ax.set_title(f'{f} : 32 groupes HELD')
    ax.grid(axis='y',alpha=.2);ax.legend(loc='upper right',fontsize=8)
ax=fig.add_subplot(gs[1,2]);pos=np.arange(2)
keys=['COMP|TEMP_SIMPLE|LR','COMP|TEMP_SIMPLE|ET']
for i,(label,ref,col) in enumerate([('Nominal','ordinary_Brier','#037a76'),('Polarité cachée','Brier_if_both_signs_sensor_reversed','#d7603b')]):
    ax.bar(pos+(i-.5)*.36,[r['C8']['hidden_sensor_stress'][k][ref] for k in keys],.36,color=col,label=label)
ax.set_xticks(pos,['LR','ET']);ax.set_ylim(0,1);ax.set_ylabel('Brier');ax.set_title('64 paires : inversion capteur');ax.legend(fontsize=8);ax.grid(axis='y',alpha=.2)
fig.suptitle('S105-B — L’information conjointe dépend du mécanisme et du support',fontsize=16,weight='bold')
fig.savefig(H/'S105_B_observabilite.svg',metadata={'Date':None})
