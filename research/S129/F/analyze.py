import csv,json,sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

p=Path(__file__).resolve().parent
rows=list(csv.DictReader((p/'table2.csv').open()))
assert len(rows)==28
checks=0
def check(x):
 global checks
 assert x;checks+=1
def des(x):
 z=np.log(x);ll=np.log(z);one=np.ones(len(x))
 return {'canonical':(one[:,None],-3*z),'fixed_log':(one[:,None],-3*z-.25*ll),'free_power':(np.c_[one,z],np.zeros(len(x))),'free_log':(np.c_[one,ll],-3*z),'finite_log':(np.c_[one,1/z],-3*z-.25*ll)}
out=[];fig,axes=plt.subplots(2,2,figsize=(11,8),layout='constrained')
for j in range(1,5):
 rs=[r for r in rows if int(r['j'])==j]
 L=np.array([int(r['L']) for r in rs]);h=np.array([float(r['h']) for r in rs]);s=np.array([float(r['sigma_reported']) for r in rs])
 check(np.array_equal(L,[8,12,16,24,32,48,64]));check(np.all(h>0));check(np.all(s>0));check(np.all(np.diff(h)<0))
 y=np.log(h);slog=s/h;fit=L<=32;val=~fit
 ax=axes[(j-1)//2,(j-1)%2];ax.errorbar(L,h*L**3,s*L**3,fmt='ko',label='Tableau 2');ax.axvline(40,color='0.5',ls=':')
 for wmode,w in [('equal',np.ones(len(L))),('reported',1/slog)]:
  for name,(X,offset) in des(L).items():
   x=X[fit];a=w[fit];b=(y-offset)[fit]
   beta=np.linalg.lstsq(x*a[:,None],b*a,rcond=None)[0]
   # independent normal equations as check
   normal=np.linalg.solve(x.T@((a*a)[:,None]*x),x.T@((a*a)*b))
   check(np.allclose(beta,normal,rtol=2e-10,atol=1e-11));check(np.linalg.matrix_rank(x)==x.shape[1])
   pred=offset+X@beta;error=pred[val]-y[val]
   check(np.all(np.isfinite(pred)));check(len(error)==2)
   out.append({'j':j,'weights':wmode,'model':name,'beta':beta.tolist(),'held_mae_log':float(np.mean(np.abs(error))),'held_errors_log':error.tolist(),'held_relative_error':(np.exp(error)-1).tolist(),'held_error_over_marginal_sigma':((np.exp(pred[val])-h[val])/s[val]).tolist(),'train_mae_log':float(np.mean(np.abs(pred[fit]-y[fit])))})
   if wmode=='equal':
    grid=np.geomspace(8,64,200);xd,od=des(grid)[name]
    ax.plot(grid,np.exp(od+xd@beta)*grid**3,label=name)
 ax.set_xscale('log');ax.set_title('Zéro j='+str(j));ax.set_xlabel('Taille physique L');ax.set_ylabel('h_j L³')
 ax.legend(fontsize=7)
fig.suptitle('S129-F — Extrapolation rétrospective des zéros de Lee–Yang (Ising 4D)')
fig.savefig(sys.argv[2],dpi=150,metadata={'Software':'S129-F'});plt.close(fig)
summary={}
for wmode in ('equal','reported'):
 summary[wmode]={}
 for name in des(np.array([8,12])).keys():
  v=[r['held_mae_log'] for r in out if r['weights']==wmode and r['model']==name]
  summary[wmode][name]={'macro_mae_descriptive':float(np.mean(v)),'by_zero':v}
res={'checks':checks,'n_table_rows':28,'held_sizes':[48,64],'fits':out,'summary':summary}
Path(sys.argv[1]).write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(summary,indent=2))
