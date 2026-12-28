import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
r=Path(__file__).parent
fit=json.loads((r/'dev/fit.json').read_text())
held=json.loads((r/'held/readings.json').read_text())
fig,ax=plt.subplots(1,3,figsize=(13,4),sharey=True)
f=np.linspace(8,30,200)
for j,g in enumerate([3,4,5]):
    for s in held:
        if s['config']!=g:continue
        rr=[x for x in s['rows'] if x['eligible'] and s['valid_n']>=4]
        rej=[x for x in s['rows'] if not x['eligible'] or s['valid_n']<4]
        ax[j].scatter([x['f_hz'] for x in rr],[x['k_rad_m'] for x in rr],s=15,c='#137e6d',alpha=.65)
        ax[j].scatter([x['f_hz'] for x in rej],[x['k_rad_m'] for x in rej],s=12,c='#999999',alpha=.45,marker='x')
    for m,col in [('p4','#cb5348'),('p2','#154592'),('free_power','#69339b'),('quadratic','#f09c38')]:
        a,b,c=fit['models'][m]['coef'];ax[j].plot(f,np.exp(a+b*np.log(f)+c*np.log(f)**2),color=col,label=m,lw=2)
    ax[j].set_title(f"Réserve : x={ [51,56,66][j] } m, 5 tirs")
    ax[j].set_xlabel('Fréquence mesurée (Hz)');ax[j].set_ylim(0,1.55)
    ax[j].grid(alpha=.2)
ax[0].set_ylabel('k par phase spatiale (rad/m)')
ax[1].legend(fontsize=8,loc='lower right')
fig.suptitle('Dispersion observée : tirs réservés ; points gris = mesures non qualifiées (même site WGHS)')
fig.tight_layout()
fig.savefig(r/'dispersion_held.png',dpi=160,metadata={'Software':'S82-C standalone'})
