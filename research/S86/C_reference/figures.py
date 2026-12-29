"""Plot results, not part of calibration/evaluation."""
import gzip,json,pathlib,sys,collections,csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=pathlib.Path(sys.argv[1]);g=json.load(gzip.open(p/'held/groups.json.gz','rt'));s=json.load(open(p/'held/summary.json'))
plt.rcParams.update({'font.size':10,'figure.dpi':150})
fig,ax=plt.subplots(1,3,figsize=(14.2,4.3),layout='constrained')
cols={4:'#0072B2',6:'#D55E00',8:'#009E73'}
for power,color in cols.items():
 xs=np.arange(1,11);ys=[]
 for d in xs:
  selected=[r['Tobs']/np.log(r['L']) for z in g if z['D']==d and z['p']==power for r in z['rows'] if r['L']>1]
  ys.append(np.median(selected))
 ax[0].plot(xs,ys,'o',color=color,label=f'p={power}')
 ax[0].plot(xs,(power/2-1)*(xs-2*power/(power-2)),color=color,lw=1)
 ax[1].plot(xs,[s['summary'][f'{power}_all'][f'log_r{i}']['RMSE'] for i in xs],'-o',color=color,label=f'p={power}')
ax[0].axhline(0,color='gray',ls='--');ax[0].axvline(4,color='gray',ls=':');ax[0].set(title='Pente mesurée des énergies radiales',xlabel='Dimension spatiale D',ylabel='T_obs / ln(L/L0)');ax[0].legend()
ax[1].set(title='Transfert des références gelées sur p=4',xlabel='Référence r candidate',ylabel='RMSE HELD',yscale='log');ax[1].legend()
for k,color in [('Higuchi','#0072B2'),('LevinaBickel','#D55E00'),('TwoNN','#009E73')]:
 y=[np.median([z['fields'][k]['value'] for z in g if z['D']==d]) for d in xs];ax[2].plot(xs,y,'-o',label=k,color=color)
ax[2].plot(xs,xs,':',color='gray',label='D déclaré');ax[2].set(title='Mesure du profil ≠ dimension spatiale',xlabel='Dimension spatiale D',ylabel='Valeur médiane du champ');ax[2].legend(fontsize=8)
fig.suptitle('S86-C — Modèle contrôlé : référence spécifique à l’interaction (aucune donnée réelle)',fontsize=13)
fig.savefig(p/'S86_C_dimensions.png');fig.savefig(p/'S86_C_dimensions.svg')
with (p/'scores.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['interaction_p','subset','model','MSE','RMSE'])
 for k,v in sorted(s['summary'].items()):
  pp,ss=k.split('_');w.writerows([pp,ss,m,z['MSE'],z['RMSE']] for m,z in sorted(v.items()))
