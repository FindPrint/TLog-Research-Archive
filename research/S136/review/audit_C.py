"""C and SHORT-R1 independent catalogue set geometry, path support and aggregation."""
import json,sys,hashlib,itertools,math
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
P=Path(__file__).resolve().parents[2]/'C/public';checks=0
def ck(b):
 global checks
 assert b
 checks+=1
def near(x,y):ck(x is None and y is None or x is not None and y is not None and abs(x-y)<2e-12)
states=[(*d,m,g) for d,m,g in itertools.product(((2,2,2),(2,3,4),(2,4,2),(4,3,2),(2,2,4)),('LIN','NONLIN'),(-1,0,1))]
actions=['SHORT','REPEAT','MID','LONG','MID_I','LONG_I','G_M','P','N'];cost=dict(zip(actions,[120,120,180,180,240,240,180,200,240]));cost['F']=300
contexts=['nominal','wide','outer','missing'];stress=['hidden_gain','hidden_intervention','outside','incomplete']
def center(s,a):
 x,y,z,m,g=s;h=-1 if m=='LIN' else 1
 return dict(SHORT=x+g,REPEAT=x+g,MID=y+g,LONG=z+g,MID_I=y,LONG_I=z,G_M=g,P=1,N=h,F=z+h)[a]
def target(s):
 if s is None:return ['UNKNOWN']*6
 x,y,z,m,g=s;d=','.join(map(str,(x,y,z)));p=','.join(map(str,((x>3)-(x<3),(y>3)-(y<3),(z>3)-(z<3))));f=str(z+(-1 if m=='LIN' else 1))
 return [d,m,p,f,str(g),'|'.join((d,m,p,f,str(g)))]
labels=[target(s) for s in states]+[['UNKNOWN']*6]
def support(cx,a,obs):
 u,l,k=set(),set(),set()
 z,e=obs['z'],obs['delta'];ck(e==(90001 if cx=='wide' and a in ('N','LONG_I') else 15001))
 for i,s in enumerate(states+[None]):
  if s is None or(cx=='missing' and a=='G_M' and s[4]==1):
   u.add(i);continue
  outer=cx=='outer' and a in ('MID','LONG') and s[4]==1
  r=180001 if outer else 60001;c=center(s,a)*10**6
  if abs(c-z)<=r+e:
   u.add(i)
   if not outer:
    l.add(i)
    if abs(c-z)+e<=r:k.add(i)
 return u,l,k
def run(path,short=False):
 E=json.loads((path/'evidence.json').read_text());S=json.loads((path/'summary.json').read_text())
 ck(S['source_sha']==hashlib.sha256((path/'evidence.json').read_bytes()).hexdigest());ck(E['protocol_sha']==hashlib.sha256((path/'PROTOCOL_FR.md').read_bytes()).hexdigest())
 tab=defaultdict(lambda:defaultdict(list));gs=E['groups'];gcal=[];cost_stats=defaultdict(list)
 for g in gs:
  cx=g['context'];sp=g['split'];rep=g['rep'];ck(cx==(contexts[rep%4] if sp<3 else stress[rep//4]));ck(len(g['worlds'])==30)
  scores=[]
  for w in g['worlds']:
   i=w['i'];truth=tuple(w['truth']);s=states[i];truth0=(2,3,2,s[3],s[4]) if cx=='outside' and s[:3]==(2,3,4) else s
   ck(truth==truth0)
   for a,ob in w['observations'].items():
    z,e=ob['z'],ob['delta'];rd=ob['reads']
    ck(z==round(((rd[1]-rd[0])+(rd[3]-rd[2]))*.5e6))
    mu=center(truth,a)+(1 if cx=='hidden_gain' and a in ('MID','LONG') else 0)+(2 if cx=='hidden_intervention' and a=='N' and s[3]=='LIN' else 0);ck(ob['mu']==mu)
    scores.append(abs(z-center(s,a)*10**6)/e)
   if sp<2:ck(not w['policies']);continue
   su={a:support(cx,a,w['observations'][a]) for a in actions}
   for r in w['policies']:
    pol=r['policy'];u={i for i,v in enumerate(states) if cx!='incomplete' or v[4]!=1};k=l=set(u)
    if cx=='incomplete':u.add(30)
    spent=pl=0;seen=[];reading=0
    if short:ck(r['path'][0]=='SHORT')
    for t,j in enumerate(r['trace']):
     a=j['action'];pl+=j['debit'];ck(j['debit']>=0)
     if a!='STOP':
      ck(a in actions and a not in seen);seen.append(a);spent+=cost[a];reading+=4
      uu,ll,kk=su[a];u=u&uu;l=l&ll;k=k&kk
     ck(set(j['U'])==u and set(j['L'])==l and set(j['K'])==k)
     ck(k<=l<=u);ck(spent+pl<=1100 and reading<=16)
     if j['scores'] is not None:
      scores0=j['scores'];best=min(scores0,key=lambda x:(-scores0[x][0],cost[x],x))
      ck((a=='STOP' and scores0[best][0]<=0) or best==a)
     if pol=='MC8_OBS':ck(a not in ('P','N'))
     if pol.endswith('_PRUNED'):ck(a not in ('REPEAT','P'))
    ck(seen==r['path']);ck(spent==r['acq'] and pl==r['planning'] and spent+pl==r['total'] and reading==r['readings']);ck('F' not in seen)
    lab=[sorted({labels[i][j] for i in u}) for j in range(6)]
    ne=[v[0] if len(v)==1 and v[0]!='UNKNOWN' else None for v in lab]
    ans=[q if q is not None and l and k and cx!='incomplete' else None for q in ne]
    ck(lab==r['labels'] and ne==r['necessary'] and ans==r['ans'])
    tr=target(truth);ck(r['correct']==[q==v for q,v in zip(ans,tr)]);ck(r['false']==[q is not None and q!=v for q,v in zip(ans,tr)]);ck(r['truth_retained']==(truth in states and states.index(truth) in u))
    if sp==2:ck(not any(r['false']) and r['truth_retained'])
    for k0 in ([cx,'HELD'] if sp==2 else [cx]):tab[k0][pol].append((r,w))
  near(max(scores),g['cal_score'])
  if sp==1:gcal.append(g['cal_score'])
 rank=(8 if short else 24);width=sorted(gcal)[rank-1]
 ck(rank==E['calibration']['rank']);near(width,E['calibration']['width'])
 for g in gs:ck(g['cal_covered']==(g['cal_score']<=width))
 for s,t in S['calibration'].items():
  groups=[g for g in gs if g['split']==int(s)];ck(t['n']==len(groups));ck(t['covered']==sum(g['cal_covered'] for g in groups))
 for cx,ps in tab.items():
  for pol,rows in ps.items():
   rr=[r for r,w in rows];d=S['tables'][cx][pol];ck(d['n']==len(rr))
   for k in ('correct','false'):ck(d[k]==[sum(int(r[k][j]) for r in rr) for j in range(6)])
   for k,source in [('abstained','ans'),('necessary','necessary')]:
    ck(d[k]==[sum((r[source][j] is None) if k=='abstained' else (r[source][j] is not None) for r in rr) for j in range(6)])
   ck(d['truth_retained']==sum(r['truth_retained'] for r in rr));ck(d['stop']==Counter(r['stop'] for r in rr));ck(d['action_counts']==Counter(a for r in rr for a in r['path']))
   for k in ('acq','planning','total','readings'):near(d[k],math.fsum(r[k] for r in rr)/len(rr))
   rrw=[(w['observations']['F'],int(r['ans'][3])) for r,w in rows if r['ans'][3] is not None]
   ro=d['oracle_future'];ck(ro['n']==len(rrw))
   z=[abs(o['z']-v*10**6) for o,v in rrw];ck(ro['compatible']==sum(d<=o['delta']+60001 for d,(o,v) in zip(z,rrw)));ck(ro['contained']==sum(d+o['delta']<=60001 for d,(o,v) in zip(z,rrw)));near(ro['measurement_mae'],(math.fsum(z)/len(z)/10**6) if z else None)
 # All exact alias sets.
 for key,v in S['aliases'].items():
  by=defaultdict(list)
  for i,s in enumerate(states):by[tuple(center(s,a) for a in key.split('+'))].append(i)
  ck(v['profiles']==len(by));ck(v['identified_states_by_question']==[sum(len(v) for v in by.values() if len({labels[i][j] for i in v})==1) for j in range(6)])
  ck(v['cross_mechanism_pairs']==sum(sum(states[i][3]!=states[j][3] for i,j in itertools.combinations(v,2)) for v in by.values()))
 # Reconstruct stratified bootstrap from one observation per independent simulation group (not per state).
 held=[g for g in gs if g['split']==2];rng=np.random.default_rng(13615122 if short else 13605122);C=4 if short else 8
 inds=np.concatenate([rng.choice([i for i,g in enumerate(held) if g['context']==cx],size=(10000,C),replace=True) for cx in contexts],axis=1)
 for z in S['contrasts']:
  P,Q,j=z['P'],z['Q'],z['question'];d=[]
  for g in held:
   a=0
   for w in g['worlds']:
    rr={r['policy']:r for r in w['policies']};a+=int(rr[P]['correct'][j])-int(rr[Q]['correct'][j])
   d.append(a/30)
  d=np.asarray(d);ci=np.quantile(d[inds].mean(1),[.05/(6 if short else 8),1-.05/(6 if short else 8)])
  near(z['difference'],float(d.mean()));near(z['CI'][0],ci[0]);near(z['CI'][1],ci[1]);ck(z['gate']==(ci[0]>0 and not S['tables']['HELD'][P]['false'][j] and not S['tables']['HELD'][Q]['false'][j]))
 if short:
  v=json.loads((path/'pruning.json').read_text())
  for p in v['comparisons']:
   rows=[]
   for g in held:
    for w in g['worlds']:
     rr={r['policy']:r for r in w['policies']};rows.append((rr[p['P']],rr[p['Q']]))
   ck(p['n']==len(rows));ck(p['equal_answers']==sum(a['ans']==b['ans'] for a,b in rows));ck(p['equal_path']==sum(a['path']==b['path'] for a,b in rows));ck(p['equal_possible_labels']==sum(a['labels']==b['labels'] for a,b in rows));delta=[a['total']-b['total'] for a,b in rows];near(p['cost_saved_mean'],sum(delta)/len(delta));ck(p['cost_saved_max']==max(delta));ck(p['cost_saved_min']==min(delta));near(p['mean_acquisition_cost_difference'],sum(a['acq']-b['acq'] for a,b in rows)/len(rows))
 return {'groups':len(gs),'decisions':sum(len(w['policies']) for g in gs for w in g['worlds']),'contrasts':S['contrasts'],'calibration':S['calibration']}
out={'primary':run(P),'short_R1':run(P/'SHORT_R1',True),'checks':checks,'scope':'Independent integer interval sets, paths, selection among recorded scores (not re-computed counterfactual planner), aliases, bootstrap and pruning. Source actual V367 spot checks supplied by author, not independently repeated.'}
Path(sys.argv[1]).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(out)
