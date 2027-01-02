"""Independent aggregation, exact finite set and sampling algebra; no runner import."""
import argparse,json,math
from pathlib import Path
from collections import defaultdict,Counter
from fractions import Fraction as F
def mean(v):return math.fsum(v)/len(v)
def near(a,b):return math.isclose(a,b,abs_tol=2e-14,rel_tol=2e-14)
def main(src,out):
 r=json.loads((src/'results.json').read_text());ex=json.loads((src/'ledger.json').read_text());mc=json.loads((src/'mc_ledger.json').read_text())
 checks=0
 def ck(v):
    nonlocal checks
    assert v
    checks+=1
 uniq={};ag=defaultdict(list);mag=defaultdict(list);groups={};mct={}
 for row in mc:
    k=(row['stress'],row['g'],row['action'],row['proposal'],row['n'])
    ck(k not in mct);mct[k]=row
    ck(sum(row['counts'])==row['n'])
    survivors=set(row['survivors']);weights=r['weights']['duplicate0' if row['proposal']=='row' else 'uniform']
    exact=[F(int(w),sum(map(int,weights))) if i in survivors else F(0) for i,w in enumerate(weights)]
    empir=[F(c,row['n']) if i in survivors else F(0) for i,c in enumerate(row['counts'])]
    for a,b in zip(exact,row['exact']):ck(near(float(a),b))
    for a,b in zip(empir,row['empirical']):ck(near(float(a),b))
    ck(near(float(max(abs(a-b) for a,b in zip(exact,empir))),row['maxerr']))
    hits={i for i in survivors if row['counts'][i]};ck(row['missed']==len(survivors-hits));ck(row['complete']==(hits==survivors));ck(row['zero_hit']==(not hits))
    y=row['y'];p=[float(a/sum(empir)) for a in empir] if sum(empir)>0 else [1/6]*6
    if y<6:ck(near(sum((v-(i==y))**2 for i,v in enumerate(p)),row['brier']))
    ck(row['naive_false_single']==(y<6 and len(hits)==1 and y not in hits))
    mag[(row['stress'],row['action'],row['proposal'],row['n'])].append(row)
 for row in ex:
    k=(row['stress'],row['g'],row['action'],row['weight']);ck(k not in uniq);uniq[k]=row
    x=row['x'];h=(row['stress'],row['g'])
    if h in groups:ck(groups[h]==(x,row['y']))
    else:groups[h]=(x,row['y'])
    # independently calculate overlap from closed interval endpoints.
    def overlap(i,j):
      lo,hi=r['center'][i][j]-r['radius'],r['center'][i][j]+r['radius']
      return lo<=x[j]+.05 and hi>=x[j]-.05
    initial={i for i in range(6) if overlap(i,0) and overlap(i,1)}
    ck(set(row['initial'])==initial)
    n=mct[(row['stress'],row['g'],row['action'],'row',16)]
    sampled={i for i,c in enumerate(n['counts']) if c}
    attempt=row['action']=='fixed' or row['action']=='simple' and len(initial)>1 or row['action']=='mc16' and len(initial&sampled)>1
    ck(row['attempt']==attempt)
    missing=attempt and row['stress']=='missing';ck(row['missing']==missing)
    final={i for i in initial if overlap(i,2)} if attempt and not missing else initial
    ck(set(row['final'])==final);ck(set(n['survivors'])==final)
    w=r['weights'][row['weight']];den=sum(w[i] for i in final)
    p=[w[i]/den if i in final else 0 for i in range(6)] if den else [1/6]*6
    ck(all(near(a,b) for a,b in zip(p,row['p'])))
    y=row['y'];ck(row['cover']==(y in final));ck(row['out_of_catalog']==(not final))
    if y<6:ck(near(sum((v-(i==y))**2 for i,v in enumerate(p)),row['brier']))
    ck(row['conditional_singleton']==(len(final)==1 and attempt and not missing))
    ck(row['null_overlap_count']==sum(overlap(i,3) for i in range(6)))
    ck(row['comparisons']==88+(len(initial) if attempt and not missing else 0))
    ck(row['planning']==(16 if row['action']=='mc16' else 0))
    ag[(row['stress'],row['action'],row['weight'])].append(row)
 ck(len(groups)==800);ck(len(uniq)==16000);ck(len(mct)==25600)
 for k,a in ag.items():
    z=r['summary'][':'.join(k)];ck(z['n']==len(a))
    ck(z['ood']==sum(x['out_of_catalog'] for x in a));ck(near(z['mean_cost'],2+mean([x['attempt'] for x in a])))
    ck(z['singleton']==sum(x['conditional_singleton'] for x in a));ck(z['naive_wrong']==sum(x['naive_wrong'] for x in a))
    if a[0]['y']<6:ck(near(z['brier'],mean([x['brier'] for x in a])));ck(near(z['coverage'],mean([x['cover'] for x in a])))
 for k,a in mag.items():
    z=r['mc'][':'.join(map(str,k))]
    ck(z['any_miss']==sum(x['missed']>0 for x in a));ck(z['zero_hit']==sum(x['zero_hit'] for x in a));ck(z['naive_false_single']==sum(x['naive_false_single'] for x in a))
    ck(near(z['maxerr'],max(x['maxerr'] for x in a)));ck(near(z['mean_maxerr'],mean([x['maxerr'] for x in a])))
    if a[0]['y']<6:ck(near(z['brier'],mean([x['brier'] for x in a])))
 # Matched nul signature alone, all 6 candidates retained absent measurement error. Report efficacy without tuning.
 null={};cost={}
 for st in ('nominal','prevalence','bias','ood','missing'):
    aa=[row for row in ex if row['stress']==st and row['action']=='none' and row['weight']=='uniform']
    p=[]
    for row in aa:
     x=row['x'][3];s={i for i in range(6) if r['center'][i][3]-r['radius']<=x+.05 and r['center'][i][3]+r['radius']>=x-.05}
     if row['y']<6:
      v=[float(i in s)/len(s) for i in range(6)] if s else [1/6]*6
      p.append(sum((a-(i==row['y']))**2 for i,a in enumerate(v)))
    null[st]={'all_compatible':sum(x['null_overlap_count']==6 for x in aa),'brier_null_only':mean(p) if p else None}
    for a in ('none','fixed','simple','mc16'):
      aa=ag[(st,a,'uniform')]
      cost[st+':'+a]={'exact_group_comparisons':mean([12+(len(x['initial']) if x['attempt'] and not x['missing'] else 0) for x in aa]),'exact_duplicate_comparisons':mean([x['comparisons'] for x in aa]),'additional_sampled_id_checks':mean([x['planning'] for x in aa])}
 result=dict(assertions=checks,held_groups=len(groups),scores=len(uniq),mc_records=len(mct),null_diagnostic=null,cost_diagnostic=cost,scope='independent exact arithmetic and synthetic ledger; post-run diagnostic, no tuning')
 out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('src',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.src,a.out)
