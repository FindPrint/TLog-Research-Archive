"""S128-H/I diagnostic from actual synthetic/archive measurements; not physical d_c inference."""
from pathlib import Path
import json,numpy as np,sys
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parent
source=Path(sys.argv[1]) if len(sys.argv)>1 else p.parent/'H/public/results.json'
if not source.is_file():source=p.parent/'H/private/first/results.json'
h=json.loads(source.read_text())['summaries'];ms=[2,4,6,8]
fig,ax=plt.subplots(1,2,figsize=(12,4.4),layout='constrained')
a=ax[0]
for lag,col in [(1,'#0072b2'),(4,'#e69f00')]:
 v=[h[f'white:512:1:{m}:{lag}:f3:base']['LevinaBickel']['median'] for m in ms];a.plot(ms,v,'o-',label=f'Bruit blanc τ={lag}',color=col)
a.plot(ms,ms,ls=':',color='gray',label='Dimension du support exacte m');a.axhline(4,color='k',ls='--',label='Référence 4');a.set(xlabel='Dimension du plongement m',ylabel='Levina–Bickel médian',title='Bruit blanc, 512 points, six répétitions',xticks=ms);a.legend(fontsize=8)
a=ax[1];labels=['M native\nm=4','M native\nm=8','M F3\nm=8','Permuté F3\nm=8','Blanc F3\nm=8'];vals=[3.513,5.859,5.909,6.455,7.292];a.bar(labels,vals,color=['#999','#999','#0072b2','#009e73','#e69f00']);a.axhline(4,color='k',ls='--');a.set(ylabel='Levina–Bickel médian',title='Ising D spatial=4, 16 chaînes historiques');a.tick_params(axis='x',labelsize=8);a.bar_label(a.containers[0],fmt='%.2f');fig.suptitle('D spatial ≠ m du plongement ≠ dimension estimée',fontweight='bold',fontsize=15);fig.savefig(p/'embedding_comparison.png',dpi=165);plt.close(fig)
