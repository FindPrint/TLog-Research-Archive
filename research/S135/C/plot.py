"""Diagnostic illustration, not a new inference."""
import argparse,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
def main():
 p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--results',required=True);p.add_argument('--out',required=True);a=p.parse_args()
 E=json.loads(Path(a.evidence).read_text());R=json.loads(Path(a.results).read_text());g=next(g for g in E['groups'] if g['split']=='HELD');ww=g['worlds'];names=[w['world'] for w in ww]
 fig,ax=plt.subplots(2,2,figsize=(13,8),layout='constrained')
 x=np.arange(128);base=np.array(ww[0]['post']);rev=np.array(ww[2]['post']);frame=np.array(ww[4]['post'])
 ax[0,0].plot(x,base[:128,0],color='#176b87',lw=1,label='X BASE = REV = FRAME = DIM')
 ax[0,0].plot(x,rev[:128,1],color='#c75c35',lw=1,label='Y rapporté REV = FRAME')
 ax[0,0].set_title('A. Signaux acquis exactement aliassés');ax[0,0].set_xlabel('Pas observé');ax[0,0].legend(fontsize=8)
 for w,style in [(ww[2],'-'),(ww[4],'--')]:
  v=w['physical']['pulse'];ax[0,1].quiver(0,0,*v,angles='xy',scale_units='xy',scale=1,color='#c75c35' if w['world']=='REV' else '#176b87',label=w['world']+' physique')
 v=ww[4]['physical']['reported_pulse'];ax[0,1].scatter(*v,s=90,facecolors='none',edgecolors='black',label='Réponse rapportée REV=FRAME')
 ax[0,1].set_xlim(-.1,1);ax[0,1].set_ylim(-.8,.8);ax[0,1].axhline(0,color='.7');ax[0,1].set_title('B. Impulsion physique, axe Y non identifié');ax[0,1].legend(fontsize=8,loc='upper left')
 modes=['BASE_TIME','BASE_TRANS','BASE_MIX','BASE_MIX+29','BASE_MIX+SIGN'];ticks=['Temps','Transversal','Mix','Mix+29','Mix+signes'];x2=np.arange(len(modes));w=.36
 for j,t in enumerate(('LR','ET')):
  ax[1,0].bar(x2+(j-.5)*w,[R['variants'][m][t]['HELD']['brier'] for m in modes],w,label=t,color=('#176b87','#c75c35')[j])
 ax[1,0].set_xticks(x2,ticks,rotation=15);ax[1,0].legend();ax[1,0].set_ylabel('Brier (plus faible préférable)');ax[1,0].set_title('C. L’acquisition lève les alias, pas le nombre de champs')
 ca=R['cascade'];values=[[r['max_score'] for r in ca['held'] if r['world']==z] for z in names]
 ax[1,1].boxplot(values,tick_labels=names);ax[1,1].axhline(ca['threshold'],color='#c75c35',linestyle='--',label='Seuil maxT CAL')
 ax[1,1].set_title('D. Aucun départ simultanément qualifié');ax[1,1].set_ylabel('Score maximal en IQR du nul');ax[1,1].legend()
 fig.suptitle('S135-C · preuve synthétique conditionnelle — V3.6.7',fontweight='bold')
 fig.savefig(a.out+'.png',dpi=160,metadata={'Software':'S135-C'});fig.savefig(a.out+'.svg',metadata={'Date':None})
if __name__=='__main__':main()
