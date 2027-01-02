"""Independent derived-data review of S126-A and root calculations."""
from pathlib import Path
from collections import defaultdict,Counter
from fractions import Fraction as F
from itertools import product
import hashlib,json,sys,math,subprocess
from zipfile import ZipFile
import numpy as np
BASE=Path(__file__).resolve().parents[3]/'s126'
A=BASE/'A';ROOT=BASE/'root'
def read(p):return json.loads(p.read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 checks=0
 def ck(v):
    nonlocal checks
    assert bool(v)
    checks+=1
 def near(a,b):return math.isclose(a,b,rel_tol=2e-13,abs_tol=2e-13)
 rows=read(A/'private/measurements.json');groups=defaultdict(list);split_groups=defaultdict(set)
 for r in rows:
    split_groups[r['split']].add(r['group']);groups[r['group']].append(r)
 for s,t in product(split_groups,repeat=2):
    if s!=t:ck(not split_groups[s]&split_groups[t])
 for g,rr in groups.items():
    if rr[0]['kind']=='principal':
      ck(len(rr)==2);ck(len({x['split'] for x in rr})==1);ck(sum(x['label']==6 for x in rr)==1);ck(len({x['family'] for x in rr})==1)
      for scale in ('48','80','128'):ck(rr[0]['views']['PRE'][scale]==rr[1]['views']['PRE'][scale])
 dev=[r for r in rows if r['split']=='DEV'];ck(len(dev)==72);ck(len(split_groups['DEV'])==36);ck(len(split_groups['CAL'])==12);ck(len(split_groups['TRANSFER'])==24)
 fields=read(A/'public/results.json')['families'];names=[v for fam in fields.values() for v in fam];ck(len(set(names))==29)
 def sig(r):
    z={}
    for n in ('48','80','128'):
      for k in names:
       x,y=[r['views'][v][n]['fields'][k] for v in ('PRE','POST')]
       z[(n,k)]=y['value']-x['value'] if all(a['status'] in {'AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY'} and type(a['value']) in (int,float) for a in (x,y)) else None
    return z
 ss=[sig(r) for r in dev];coord=[];ctr=[];den=[];mat=[]
 for k in ss[0]:
    v=[s[k] for s in ss]
    if any(x is None for x in v):continue
    span=max(v)-min(v);floor=32*math.ulp(max(map(abs,v)))
    if span<=floor:continue
    coord.append(k);ctr.append(float(np.median(v)));den.append(span);mat.append(v)
 ck(len(coord)==69)
 M=(np.asarray(mat).T-ctr)/den;labels=[r['label'] for r in dev];labs=sorted(set(labels));scores={};distances={}
 cat=read(A/'public/catalogue.json');arch={r['record']:r for r in cat['records']}
 rng=np.random.default_rng(126020722)
 samples={k:[rng.choice(72,size=k,replace=False) for _ in range(128)] for k in (8,16,32)}
 for r in rows:
    if r['split']=='DEV':continue
    key=r['record'];v=[sig(r)[k] for k in coord];a=arch[key]
    if any(x is None for x in v):
      scores[key]=None;ck(a['status']=='REFUSED_SUPPORT');continue
    z=(np.asarray(v)-ctr)/den;d=np.max(abs(M-z),axis=1);distances[key]=d
    sc=[min(d[j] for j,l in enumerate(labels) if l==k) for k in labs];scores[key]=sc
    best=min(d);found=sorted({labels[i] for i,val in enumerate(d) if val==best})
    ck(a['exact']==found);ck(near(a['distance'],best))
    if r['kind']!='mixture':ck(a['contains_true']==(r['label'] in found))
    for k,ss0 in samples.items():
      eq=eqd=truth=0
      for idx in ss0:
       mn=min(d[i] for i in idx);l=sorted({labels[i] for i in idx if d[i]==mn});eq+=l==found;eqd+=mn==best;truth+=r['label'] in l
      b=a['sample'][str(k)];ck(b['exact_set_agreement']==eq);ck(b['exact_distance_agreement']==eqd)
      if r['kind']!='mixture':ck(b['true_in_set']==truth)
 cal=[r for r in arch.values() if r['split']=='CAL' and r['status']=='AVAILABLE' and len(r['exact'])==1]
 candidates=[]
 for t in sorted({r['distance'] for r in cal}):
    accepted=[r for r in cal if r['distance']<=t]
    errors=sum(not r['contains_true'] for r in accepted)
    if F(errors,len(accepted))<=F(1,5):candidates.append((len(accepted),-t))
 cutoff=-max(candidates)[1] if candidates else None
 ck(near(cutoff,cat['threshold_CAL_distance']))
 for r in arch.values():ck(r['accepted']==(r['status']=='AVAILABLE' and len(r['exact'])==1 and cutoff is not None and r['distance']<=cutoff))
 # Every ML threshold is reconstructed using CAL, never HELD. Selected family/individual also verified.
 ml=read(A/'public/results.json');actual={s:[r['label'] for r in rows if r['split']==s and r['kind']=='principal'] for s in ('CAL','HELD','TRANSFER')}
 for k,v in ml['results'].items():
   for model,rr in v['models'].items():
    y=actual['CAL'];p=rr['cal_probabilities'];c=[]
    for t in (0.,.5,.6,.7,.8,.9):
      pr=[(max(z),max(range(7),key=z.__getitem__),a) for a,z in zip(y,p)];ac=[a==b for w,b,a in pr if w>=t]
      if ac and F(sum(not x for x in ac),len(ac))<=F(1,5):c.append((-len(ac),t))
    th=min(c)[1] if c else None;ck(th==rr['threshold_CAL'])
    for sp,pp in [('CAL','cal_probabilities'),('HELD','held_probabilities'),('TRANSFER','transfer_probabilities')]:
      y=actual[sp];p=rr[pp];ck(near(sum(sum((z-(i==a))**2 for i,z in enumerate(v)) for a,v in zip(y,p))/len(y),rr[sp]['brier']))
      accepted=[(a,v) for a,v in zip(y,p) if th is not None and max(v)>=th]
      err=sum(max(range(7),key=v.__getitem__)!=a for a,v in accepted)
      ck(rr['selective_'+sp]['accepted']==len(accepted));ck(rr['selective_'+sp]['errors_accepted']==err)
 for model in ['LR','ET']:
   ck(ml['selected_only_CAL'][model]==min((k for k in ml['results'] if k.startswith(('FAM_','IND_'))),key=lambda k:(ml['results'][k]['models'][model]['CAL']['brier'],k)))
 # root calibration threshold from independently reconstructed distances
 root=read(ROOT/'group_catalogue.json')
 for a0,l in root['levels'].items():
    gg=[rr for rr in groups.values() if rr[0]['split']=='CAL' and rr[0]['kind']=='principal']
    sc=[max(scores[r['record']][labs.index(r['label'])] if scores[r['record']] is not None else math.inf for r in rs) for rs in gg]
    rank=math.ceil((len(sc)+1)*(1-F(a0)));t=sorted(sc)[rank-1] if rank<=len(sc) else math.inf
    ck(rank==l['rank']);ck(near(t,l['threshold']))
    for sp,m in l['stats'].items():
      gg=[rs for rs in groups.values() if rs[0]['split']==sp and rs[0]['kind']=='principal'];q=cov=groupcov=groupqual=si=err=sz=0
      for rs in gg:
       gq=gc=True
       for r in rs:
        ss=scores[r['record']]
        if ss is None:gq=gc=False;continue
        found={lab for lab,d in zip(labs,ss) if d<=t};q+=1;covered=r['label'] in found;cov+=covered;gc&=covered
        sz+=len(found);si+=len(found)==1;err+=len(found)==1 and not covered
       groupcov+=gc;groupqual+=gq
      ck((q,cov,groupcov,groupqual,si,err)==tuple(m[x] for x in ['qualified','covered','group_covered','group_qualified','singletons','singleton_errors']))
      ck(near(sz/q,m['mean_set_size']))
 # Root uncertainty envelope: min and max L-infinity distance from rectangular box to a prototype.
 margin=read(ROOT/'margin_catalogue.json');t=margin['threshold']
 for sp,radrows in margin['results'].items():
    rr=[r for r in rows if r['split']==sp and r['kind']=='principal']
    for rad,r0 in radrows.items():
      rad=float(rad);m=Counter()
      for r in rr:
       v=[sig(r)[k] for k in coord]
       if any(x is None for x in v):m['refused']+=1;continue
       d=distances[r['record']]
       pp={labels[i] for i,x in enumerate(d) if max(0,x-rad)<=t};gg={labels[i] for i,x in enumerate(d) if x+rad<=t}
       ck(gg<=pp);m['qualified']+=1;m['possible_contains_true']+=r['label'] in pp;m['robust_supported_true']+=r['label'] in gg
       m['possible_singletons']+=len(pp)==1;m['false_possible_singletons']+=len(pp)==1 and r['label'] not in pp;m['robust_compatible_singletons']+=len(pp)==1 and pp==gg
       m['out_of_catalog']+=not pp;m['possible_total']+=len(pp);m['robust_total']+=len(gg)
      for k in r0:
       if k not in ('n','mean_possible','mean_robust'):ck(m[k]==r0[k])
 # Exact rank, direct independent order statistic using cumulative weights rather than duplicated rows.
 rank=read(ROOT/'group_rank.json')
 for cell in rank['group_rows']:
    n=cell['groups'];alpha=F(cell['alpha']);mult=cell['low_group_multiplicity'];gcount=rcount=0
    for held in range(n):
      gcount+=held<math.ceil(n*(1-alpha))
      ww=[0 if i==held else mult if i<3*n//4 else 1 for i in range(n)]
      k=math.ceil((sum(ww)+1)*(1-alpha))
      rcount+=sum(ww[:held])<k
    ck(gcount==cell['group_covered']);ck(rcount==cell['row_covered'])
 for c in rank['multiscale']:
    n=c['groups'];a=F(c['alpha']);k=math.ceil(n*(1-a))
    lists=[set(i for i in range(n) if (i+j*n//3)%n<k) for j in range(3)]
    ck(len(set.intersection(*lists))==c['intersection_pointwise'])
    scores0=[max((i+j*n//3)%n for j in range(3)) for i in range(n)]
    agg=sum(sum(v<s for v in scores0)<k for s in scores0)
    ck(agg==c['simultaneous_group_max'])
 # Exact interval model by distance-to-box, and all four observation corners.
 CAT=[((-2,0),(-1,1)),((0,2),(-1,1)),((-1,1),(0,2)),((2,3),(-2,-1))]
 exact=read(ROOT/'uncertainty_margin_exact.json')
 for w,s in exact['summaries'].items():
    w=F(w);summ=Counter()
    for x in product([F(i,2) for i in range(-6,9)]+[None],repeat=2):
      poss=robu=0
      for c in CAT:
       poss+=all(v is None or max(lo-v,v-hi,0)<=w for v,(lo,hi) in zip(x,c))
       robu+=all(v is not None and min(v-lo,hi-v)>=w for v,(lo,hi) in zip(x,c))
      summ['groups']+=1;summ['possible_single']+=poss==1;summ['robust_single']+=robu==1;summ['out_of_catalog']+=poss==0 and None not in x;summ['missing']+=None in x
    ck(dict(summ)==s)
 # Real reruns of root scripts; independent audit already checked calculation.
 replays={}
 for n in ['group_rank','group_catalogue','uncertainty_margin_exact','margin_catalogue']:
    p=ROOT/(n+'.json');raw=subprocess.check_output([sys.executable,str(ROOT/(n+'.py'))],cwd=ROOT)
    ck(raw==p.read_bytes());ck(raw==(ROOT/(n+'_replay.json')).read_bytes());replays[n]=sha(raw)
 # Check archived A original/replay pair files each against verification declarations.
 for name,info in read(A/'public/replay_verification.json').items():
    raw=(A/name).read_bytes();replay=(A/info['replay']).read_bytes()
    ck(raw==replay);ck(sha(raw)==info['sha256']);ck(len(raw)==info['bytes'])
 archives={}
 for zpath in sorted(A.glob('*.zip')):
    with ZipFile(zpath) as z:
      names=z.namelist();ck(z.testzip() is None);ck(len(names)==len(set(names)))
      manifest=z.read('ARCHIVE_SHA256SUMS').decode().splitlines();seen=set()
      for line in manifest:
       h,n=line.split();ck(sha(z.read(n))==h);seen.add(n)
      ck(seen==set(names)-{'ARCHIVE_SHA256SUMS'})
      manifest2=z.read('public/SHA256SUMS').decode().splitlines()
      for line in manifest2:
       h,n=line.split();ck(sha(z.read('public/'+n))==h)
      archives[zpath.name]={'members':len(names),'sha256':sha(zpath.read_bytes()),'root_manifest':len(seen),'public_manifest':len(manifest2)}
 return {'checks':checks,'rows':len(rows),'dev_groups':len(split_groups['DEV']),'coordinates':len(coord),'root_replays':replays,'archives':archives,'scope':'derived synthetic evidence and exact arithmetic; no refit or F3 recomputation'}
if __name__=='__main__':print(json.dumps(main(),sort_keys=True,indent=2))
