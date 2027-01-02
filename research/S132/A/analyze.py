import argparse,itertools,json,math,collections
from pathlib import Path
import numpy as np
from run import sha,dump,SPLITS
def interval(m):
 x,y=np.array(m['x']),np.array(m['y']);d=m['epsilon'];lo=-math.inf;hi=math.inf
 for i,j in itertools.combinations(range(len(x)),2):
  dx=x[j]-x[i];dy=y[j]-y[i]
  if dx==0:
   if abs(dy)>2*d:return None
   continue
  lo=max(lo,(dy-2*d)/dx);hi=min(hi,(dy+2*d)/dx)
 return None if lo>hi else [float(lo),float(hi)]
def mid(x):return sum(x)/2
def sign(x):return 1 if x[0]>0 else -1 if x[1]<0 else None
def contains(x,v):return x is not None and x[0]<=v<=x[1]
def disjoint(a,b):return max(a[0],b[0])>min(a[1],b[1])
def observations(g):
 iv={k:interval(g[k]) for k in ('G','K','F','Y')}
 assert all(x is not None for x in iv.values())
 G,K=iv['G'],iv['K'];phi=[-iv['F'][1],-iv['F'][0]];p=g['p'];h=g['declared_h'];w=(p-2)/2
 gd=[(G[0]-K[1])/2,(G[1]-K[0])/2]
 can=[p*K[0]/2-w*G[1],p*K[1]/2-w*G[0]]
 fld=[G[0]-p*phi[1]-h,G[1]-p*phi[0]-h]
 allowed=not disjoint(phi,gd) and not g['declared_anomaly'] and h==0
 return {'iv':iv,'delta':phi,'gaussian_delta':gd,'canonical':can,'field':fld,'canonical_qualified':allowed,
         'sign_can_raw':sign(can),'sign_can_qualified':sign(can) if allowed else None,'sign_field':sign(fld),
         'consistent_can_Y':not disjoint(can,iv['Y']),'consistent_field_Y':not disjoint(fld,iv['Y'])}
def analyze(e):
 rows=[]
 for g in e['groups']:
  a=observations(g);t=g['truth'];a['split']=g['split'];a['id']=g['id'];a['p']=g['p'];a['truth_y']=t['y']
  a['coverage']={'D_eff':contains(a['iv']['G'],t['D_eff']),'a':contains(a['iv']['K'],t['a_ref']),'delta':contains(a['delta'],t['delta']),
                 'canonical':contains(a['canonical'],t['y']),'field':contains(a['field'],t['y']),'Y_physical':contains(a['iv']['Y'],t['y']),'Y_received':contains(a['iv']['Y'],t['y']+t['gain'])}
  rows.append(a)
 train=[r for r in rows if r['split']=='DEV'];ref=float(np.mean([mid(r['iv']['Y'])/((r['p']-2)/2)+mid(r['iv']['G']) for r in train]))
 for r in rows:
  G=mid(r['iv']['G']);w=(r['p']-2)/2
  pred={'canonical':mid(r['canonical']),'fixed4':w*(4-G),'free_R':w*(ref-G),'field':mid(r['field'])}
  r['predictions']=pred;r['loss']={k:{'abs_y':abs(v-r['truth_y']),'abs_received':abs(v-mid(r['iv']['Y']))} for k,v in pred.items()}
 summary={}
 for sp in SPLITS:
  rr=[r for r in rows if r['split']==sp];o={'n':len(rr),'canonical_qualified':sum(r['canonical_qualified'] for r in rr),'coverage':{},'consistency':{},'certificates':{},'model':{}}
  for k in rr[0]['coverage']:o['coverage'][k]=sum(r['coverage'][k] for r in rr)
  for k in ('consistent_can_Y','consistent_field_Y'):o['consistency'][k]=sum(r[k] for r in rr)
  for k in ('sign_can_raw','sign_can_qualified','sign_field'):
   vv=[r for r in rr if r[k] is not None];o['certificates'][k]={'certified':len(vv),'errors':sum(r[k]!=(0 if abs(r['truth_y'])<1e-12 else int(np.sign(r['truth_y']))) for r in vv)}
  for k in rr[0]['loss']:o['model'][k]={z:float(np.mean([r['loss'][k][z] for r in rr])) for z in rr[0]['loss'][k]}
  summary[sp]=o
 atlas=e['atlas']['rows'];ar={}
 for kind in ('ISO','ANISO'):
  aa=[r for r in atlas if r['kind']==kind];ar[kind]={'n':len(aa),'sign_mismatch_fixed4':sum(r['tension_sign']!=r['fixed4_sign'] for r in aa),'strict_opposite':sum(r['tension_sign']*r['fixed4_sign']==-1 for r in aa),'gaussian_IR_divergent':sum(r['IR_variance_diverges'] for r in aa),'noninteger_R':sum('/' in r['R'] for r in aa)}
 tests=[summary[s] for s in ('HELD_ISO','HELD_ANISO')]
 g1=all(x['relative_error'] is None or x['relative_error']<1e-7 for x in e['flows'])
 g2=all(z['coverage']['canonical']==z['n'] and z['certificates']['sign_can_qualified']['errors']==0 and all(z['model']['canonical']['abs_received']<z['model'][k]['abs_received'] for k in ('fixed4','free_R')) for z in tests)
 g3=all(summary[s]['coverage']['field']==summary[s]['n'] and summary[s]['certificates']['sign_field']['errors']==0 for s in ('DECLARED_FIELD','DECLARED_DERIVATIVE'))
 return {'rows':rows,'summary':summary,'free_R_DEV':ref,'atlas_summary':ar,'gates':{'G1':g1,'G2':g2,'G3':g3,'G4':'DESCRIPTIVE'}}
def main():
 p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--output',required=True);a=p.parse_args();j=json.loads(Path(a.evidence).read_text());r=analyze(j);r['source_sha']=sha(a.evidence);dump(a.output,r);print(r['gates'])
if __name__=='__main__':main()
