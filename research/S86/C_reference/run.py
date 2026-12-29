import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[k]='1'
import numpy as np, argparse, pathlib, hashlib, json, gzip, importlib.util,sys,concurrent.futures,math
SHA='84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3'
SCALES=[1,1.4,2,3,4,6,9,13,18]; NS=[48,96,192,384];MONO=None
def clean(x):
 if isinstance(x,dict):return {str(k):clean(v) for k,v in x.items()}
 if isinstance(x,(tuple,list,np.ndarray)):return [clean(v) for v in x]
 if isinstance(x,(np.integer,)):return int(x)
 if isinstance(x,(np.floating,float)):return float(x) if np.isfinite(x) else None
 if isinstance(x,np.bool_):return bool(x)
 return x
def save(p,x):
 p=pathlib.Path(p);data=json.dumps(clean(x),allow_nan=False,sort_keys=True,separators=(',',':')).encode()+b'\n'
 if p.suffix=='.gz':
  with p.open('wb') as f:
   with gzip.GzipFile(fileobj=f,filename='',mtime=0,mode='wb') as z:z.write(data)
 else:p.write_bytes(data)
def read(p):
 p=pathlib.Path(p); return json.load(gzip.open(p,'rt') if p.suffix=='.gz' else p.open())
def init(p):
 global MONO
 assert hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()==SHA
 sp=importlib.util.spec_from_file_location('tlog86c',p);MONO=importlib.util.module_from_spec(sp);sys.modules[sp.name]=MONO;sp.loader.exec_module(MONO)
def function(u,split,j,a,b):
 if split=='dev':
  v=np.exp(-a*u*u)+.23*np.exp(-b*u*u); der=-2*u*(a*np.exp(-a*u*u)+.23*b*np.exp(-b*u*u))
 elif j%2==0:
  t=np.maximum(0,1-(u/4)**2);v=t**a;der=-a*u/8*t**(a-1)
 else:
  v=(1+a*u*u)**(-b);der=-2*a*b*u*(1+a*u*u)**(-b-1)
 return v,der
def group(arg):
 split,D,p,j=arg;r=np.random.default_rng(np.random.SeedSequence([860301 if split=='dev' else 860399,D,p,j]));a=r.uniform(.6,1.4) if split=='dev' else r.uniform(2,3.5);b=r.uniform(.7,1.8);mass=(-.2,0,.2)[j%3];g=r.uniform(.3,.9)
 out=[]
 for L in SCALES[:7] if split=='dev' else SCALES:
  for n in NS:
   u=np.linspace(0,4,n);u[1:-1]+=r.uniform(-.35,.35,n-2)*4/(n-1);rad=L*u
   h,dh=function(u,split,j,a,b)
   x=L**(-(D-2)/2)*h
   dx=L**(-D/2)*dh
   w=rad**(D-1)
   K=.5*np.trapezoid(w*dx**2,rad)*np.exp(r.normal(0,.004))
   V=np.trapezoid(w*np.abs(x)**p,rad)/p*np.exp(r.normal(0,.004))
   assert K>0 and V>0
   out.append(dict(L=L,n=n,K=K,V=V))
   if L==2 and n==192:
    # ordered radial measurements; no use as physical temporal signal
    vals=x*(1+.004*r.normal(size=n))
    battery=MONO.s57_qualified_battery(vals,backend='f3',order='undeclared',dt=None,clock_provenance=None)
    # full qualification record; native contract governs non-estimability
    field=battery['fields'];assert len(field)==29
 base={z['n']:z['V']/z['K'] for z in out if z['L']==1}
 for z in out:z['Tobs']=-np.log((z['V']/z['K'])/base[z['n']])
 eps=1e-3;W=lambda x:.5*mass*x*x+g*abs(x)**p/p
 curv=(W(eps)+W(-eps)-2*W(0))/eps**2
 return clean(dict(id=f'{split}_{D}_{p}_{j}',D=D,p=p,j=j,profile='gaussian_mix' if split=='dev' else 'compact' if j%2==0 else 'rational',mass=mass,coupling=g,curvature=curv,truth=int(np.sign(mass)),rows=out,fields=field))
def allgroups(split,pool):
 args=[(split,D,p,j) for D in range(1,11) for p in ([4] if split=='dev' else [4,6,8]) for j in range(6)]
 return list(pool.map(group,args,chunksize=2))
def gf(kind,L,a=1):
 L=np.asarray(L,dtype=float)
 if kind=='log':return np.log(L)
 if kind=='linear':return L-1
 if kind=='power':return (L**a-1)/a
 if kind=='saturation':return 1-L**(-a)
 raise ValueError(kind)
def data(gs,subset=None):
 return [(g,z) for g in gs for z in g['rows'] if z['L']>1 and (subset is None or subset(z))]
def model_fit(rows,r,kind,a=1):
 y=np.array([z['Tobs'] for g,z in rows]);v=np.array([(g['D']-r)*gf(kind,z['L'],a) for g,z in rows]);c=max(0,float(v@y/(v@v)))
 return dict(kind=kind,ref=r,c=c,alpha=a)
def predict(m,g,z):
 if m['kind']=='physical':return (g['p']/2-1)*(g['D']-2*g['p']/(g['p']-2))*np.log(z['L'])
 if m['kind']=='flexible':return m['slopes'][str(g['D'])]*np.log(z['L'])
 if m['kind']=='n':return (m['c']*g['D']+m['intercept'])*np.log(z['n']/100)
 return m['c']*(g['D']-m['ref'])*gf(m['kind'],z['L'],m['alpha'])
def loss(m,rows):return np.mean([(z['Tobs']-predict(m,g,z))**2 for g,z in rows])
def fit(gs):
 rows=data(gs);y=np.array([z['Tobs'] for g,z in rows]);models={}
 for r in range(1,11):models[f'log_r{r}']=model_fit(rows,r,'log')
 for kind,alphas in [('linear',[1]),('power',[.25,.5,1.5,2]),('saturation',[.25,.5,1,2])]:
  candidates=[model_fit(rows,4,kind,a) for a in alphas];models[kind]=min(candidates,key=lambda m:loss(m,rows))
 L=np.array([np.log(z['L']) for g,z in rows]);D=np.array([g['D'] for g,z in rows]);c,i=np.linalg.lstsq(np.c_[D*L,L],y,rcond=None)[0]
 models['free_ref']=dict(kind='log',c=c,ref=-i/c,alpha=1)
 N=np.array([np.log(z['n']/100) for g,z in rows]);c,i=np.linalg.lstsq(np.c_[D*N,N],y,rcond=None)[0];models['n']=dict(kind='n',c=c,intercept=i)
 models['physical']=dict(kind='physical');sl={}
 for d in range(1,11):
  k=D==d;sl[str(d)]=float(L[k]@y[k]/(L[k]@L[k]))
 models['flexible']=dict(kind='flexible',slopes=sl)
 return dict(models=models,DEV_MSE={k:loss(m,rows) for k,m in models.items()})
def result(gs,f):
 models=f['models'];rng=np.random.default_rng(860397);summ={};losses={}
 for p in [4,6,8]:
  G=[g for g in gs if g['p']==p]
  for subset in ['all','new']:
   rows=lambda g:[z for z in g['rows'] if z['L']>1 and (subset=='all' or z['L']>9)]
   ll={k:np.array([np.mean([(z['Tobs']-predict(m,g,z))**2 for z in rows(g)]) for g in G]) for k,m in models.items()}
   losses[p,subset]=ll
   summ[f'{p}_{subset}']={k:dict(MSE=np.mean(v),RMSE=np.sqrt(np.mean(v))) for k,v in ll.items()}
 def duel(p,subset,against):
  ll=losses[p,subset];k=min(against,key=lambda k:ll[k].mean());d=ll[k]-ll['log_r4'];ci=np.quantile(d[rng.integers(len(d),size=(10000,len(d)))].mean(1),[.025,.975]);gain=d.mean()/ll[k].mean()
  return dict(p=p,subset=subset,opponent=k,gain=gain,CI=ci,passed=gain>=.2 and ci[0]>0)
 refs=[f'log_r{i}' for i in range(1,11) if i!=4]
 g1=duel(4,'all',refs);g2=[duel(i,'all',refs) for i in (6,8)];g3=duel(4,'new',['linear','power','saturation']);g4=duel(4,'all',['n'])
 stable={}
 for p in [4,6,8]:
  G=[g for g in gs if g['p']==p];y=np.array([g['truth'] for g in G]);actual=np.array([np.sign(g['curvature']) if abs(g['curvature'])>1e-5 else 0 for g in G]);assert np.all(actual==y)
  t=np.array([(g['D']-4)*np.log(9) for g in G]);pred=np.where(abs(t)<=.03,0,np.where(t<0,1,-1));ba=np.mean([np.mean(pred[y==v]==v) for v in [-1,0,1]])
  stable[str(p)]={'balanced_accuracy':ba,'curvature_correct':int(sum(actual==y)),'sign_correct':int(sum(pred==y)),'n':len(y)}
 g5=stable['4']['balanced_accuracy']>=.9;g6=all(summ[f'{p}_all']['physical']['RMSE']<=.1 for p in [4,6,8])
 return dict(summary=summ,gates={'G1':g1,'G2':{'duels':g2,'passed':all(x['passed'] for x in g2)},'G3':g3,'G4':g4,'G5':{'passed':g5},'G6':{'passed':g6}},stability=stable)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('phase',choices=['dev','held']);ap.add_argument('--mono',required=True);ap.add_argument('--out',required=True);ap.add_argument('--fit');ap.add_argument('--jobs',type=int,default=2);a=ap.parse_args();p=pathlib.Path(a.out);p.mkdir(parents=True,exist_ok=True);init(a.mono)
 with concurrent.futures.ProcessPoolExecutor(max_workers=a.jobs,initializer=init,initargs=(a.mono,)) as pool:
  G=allgroups(a.phase,pool)
 save(p/'groups.json.gz',G)
 if a.phase=='dev':save(p/'fit.json',fit(G))
 else:save(p/'summary.json',result(G,read(a.fit)))
 print(a.phase,len(G),flush=True)
if __name__=='__main__':main()
