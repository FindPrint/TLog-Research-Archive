"""Aggregate visual evidence, no raw cycle traces."""
import json,os
from pathlib import Path
os.environ.setdefault('MPLBACKEND','Agg')
import matplotlib
matplotlib.rcParams['svg.hashsalt']='S107-B'
import matplotlib.pyplot as plt
import numpy as np
HERE=Path(__file__).resolve().parent
r=json.loads((HERE/'results.json').read_text());names=['U_LINEAR','U_NONLINEAR','U_GEOMETRY','T_RAW','T_29','J_SIMPLE','J_FULL','J_C2','J_C3','J_C5','J_C6']
fig,ax=plt.subplots(1,2,figsize=(13,5),layout='constrained');x=np.arange(len(names))
for j,(title,metric) in enumerate([('Brier réservé (plus faible = meilleur)','brier'),('Exactitude réservée','accuracy')]):
 for m,o in [('LR',-.19),('ET',.19)]:
  ax[j].bar(x+o,[r['held'][k+'|'+m][metric] for k in names],.36,label=m,alpha=.85)
 ax[j].set_xticks(x,names,rotation=55,ha='right');ax[j].set_title(title);ax[j].legend();ax[j].grid(axis='y',alpha=.22)
fig.suptitle('S107-B — Vanne hydraulique : 11 réglages de nuisance réservés, 44 cycles\nUn seul banc ; classification rétrospective des réglages stables')
fig.savefig(HERE/'S107_B_Hydraulique.svg',metadata={'Date':None});plt.close(fig)
