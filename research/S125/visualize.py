import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
r=Path(__file__).parent
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(2,2,figsize=(11.4,7.8),layout='constrained')
fig.suptitle('S125 | Combinaisons, récupération et acquisition',fontsize=17,weight='bold')
a=ax[0,0]; names=['Indépendantes','Synchronisées','Mélange 50/50'];vals=[100/64,50,100*33/128];a.barh(names,vals,color=['#8196a5','#216869','#b95c32']);a.set_xlim(0,61);a.set_xlabel('Probabilité conditionnelle des six classes (%)');a.set_title('MC · mêmes marginales 50 %, joints différents')
for i,v in enumerate(vals):a.text(v+1,i,f'{v:.2f} %',va='center')
a=ax[0,1];x=[0,1];w=.34;a.bar([i-w/2 for i in x],[3.088,4.817],w,label='Répéter',color='#b95c32');a.bar([i+w/2 for i in x],[1.057,1.161],w,label='Fixe qualifié',color='#216869');a.plot(x,[1.243,1.326],'o',color='#172554',label='Porte adaptative');a.plot(x,[1.276,1.512],'s',color='#8196a5',label='MC');a.set_xticks(x,['P : absolu','S : relatif']);a.set_ylabel('MSE nominale');a.set_title('B · Coût égal sur la cible');a.legend(frameon=False,fontsize=9)
a=ax[1,0]; x=[0,1,3,4];labels=['LR HELD','ET HELD','LR transfert','ET transfert'];a.bar([i-w/2 for i in x],[.052102,.019258,.152705,.191332],w,label='Direct CSD',color='#216869');a.bar([i+w/2 for i in x],[.040768,.022155,.185345,.219895],w,label='+29',color='#b95c32');a.set_xticks(x,labels,rotation=12);a.set_ylabel('Brier (plus bas = meilleur)');a.set_title('C · CSD : aucun gain conjoint confirmé');a.legend(frameon=False)
a=ax[1,1];x=[48,80];a.plot(x,[.3882,.2317],'o-',label='Persistance directe',color='#216869');a.plot(x,[.6306,.4749],'s-',label='ET classique',color='#8196a5');a.plot(x,[.7642,.4178],'^-',label='ET +29',color='#b95c32');a.set_xticks(x);a.set_ylabel('MAE du déplacement de pression');a.set_xlabel('Nombre de points après commande');a.set_title('D · Soufflerie : 4 runs réservés');a.legend(frameon=False,fontsize=9)
fig.savefig(r/'comparison.png',dpi=165)
