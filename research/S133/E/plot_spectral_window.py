"""Render the deterministic example from the S133-E grid."""
import csv
import sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).parent)
rows=list(csv.DictReader((p/'grid.csv').open()))
fig,ax=plt.subplots(figsize=(8,4.7))
for lo,hi,label,col in [('0.0','inf','Bande entière','#198754'),('0.0','0.5','Hautes fréquences absentes','#B35C00'),('0.125','inf','Basses fréquences absentes','#2C63AB'),('0.125','0.5','Deux coupures','#8F4699')]:
    a=[r for r in rows if r['h']=='1.5' and r['q']=='0.5' and r['lo']==lo and r['hi']==hi]
    ax.plot([float(r['T']) for r in a],[float(r['slope']) for r in a],'-o',label=label,color=col,ms=4)
ax.set_xscale('log',base=2);ax.set_xlabel('Échelle temporelle T (unités normalisées)');ax.set_ylabel('log₂ du rapport de moments dyadiques')
ax.axhline(0,color='black',lw=.7);ax.axhspan(-.02,.02,color='gray',alpha=.16);ax.legend(loc='best',fontsize=8)
ax.grid(alpha=.2);ax.set_title('Même modèle marginal : la bande mesurée modifie le signe',fontsize=12,fontweight='bold')
fig.text(.5,.005,'h = D/a = 1,5 ; q = 0,5. Calcul déterministe, pas une mesure physique.',ha='center',fontsize=9,color='#555555')
fig.tight_layout(rect=(0,.04,1,1));fig.savefig(p/'spectral_window.png',dpi=150)
