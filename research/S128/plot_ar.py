from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parent
phi=np.linspace(.01,.95,300);fig,axs=plt.subplots(1,3,figsize=(15,4.4),layout='constrained')
a=axs[0];a.plot(phi,1/(1-phi**2),label='Var niveau');a.plot(phi,2/(1+phi),label='Var incrément');a.set(xlabel='φ vrai, q=1',ylabel='Variance',title='Deux signes, même dynamique');a.legend()
a=axs[1];r=np.geomspace(.01,8,300);S=4/3;a.semilogx(r,.5*S/(S+r),label='ρ₁ observée');a.axhline(.5,label='φ vrai et γ₂/γ₁',color='#d55e00',ls='--');a.set(xlabel='Variance r du bruit capteur',ylabel='Persistance',title='Le capteur change la mesure');a.legend()
a=axs[2];d=json.loads((p/'ar_identifiability.json').read_text())['counts'];a.bar(['Cadence native','Cadence paire'],[d['distinct_latent_alias_pairs'],d['even_cadence_distinct_latent_alias_pairs']],label='Paires aliasées (capteur unique)',color='#0072b2');a.bar(['Cadence native','Cadence paire'],[0,d['even_cadence_alias_persists_cross_sensor']],label='Alias restant (2e capteur indépendant)',color='#e69f00');a.set(ylabel='Paires synthétiques exactes',title='Acquisition : une limite de cadence');a.legend(fontsize=8);fig.suptitle('S128-F — Identifiabilité conditionnelle du ralentissement',fontweight='bold');fig.savefig(p/'ar_identifiability.png',dpi=160);plt.close(fig)
