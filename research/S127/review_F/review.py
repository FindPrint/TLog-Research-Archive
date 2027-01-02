"""Independent interval-union sweep review of S127-F, no imports from author."""
from pathlib import Path
import json,hashlib,sys,subprocess
from fractions import Fraction as F
from collections import Counter
from itertools import product
ROOT=Path(__file__).resolve().parent.parent
def main():
 d=json.loads((ROOT/'geometry.json').read_text());checks=0;stats=Counter()
 def ck(v):
    nonlocal checks
    assert v;checks+=1
 def merge_cover(intervals,l,u):
    """Closed interval unions cover [l,u] iff sorted intervals bridge every gap."""
    reach=l
    active=False
    for a,b in sorted(intervals):
        if b<l or a>u:continue
        if not active:
            if a>l:return False
            active=True;reach=max(reach,b)
        else:
            if a>reach:return False
            reach=max(reach,b)
        if reach>=u:return True
    return False
 def result(cat,box=None,pts=None):
    # All classes are single labels in this finite fixture, not inferred or multi-label.
    labels=sorted(set(c for c,_ in cat))
    if box is not None:
      (l,u),(b,t)=box
      possible=[i for i,(c,((x0,x1),(y0,y1))) in enumerate(cat) if x1>=l and x0<=u and y1>=b and y0<=t]
      robust=[i for i,(c,((x0,x1),(y0,y1))) in enumerate(cat) if x0<=l<=u<=x1 and y0<=b<=t<=y1]
      xs=sorted({F(l),F(u)}|{F(x) for c,r in cat for x in r[0] if l<=x<=u})
      probes=xs+[(a+b)/2 for a,b in zip(xs,xs[1:])]
      def cover(rows):
        return all(merge_cover([(r[1][0],r[1][1]) for c,r in rows if r[0][0]<=x<=r[0][1]],b,t) for x in probes)
      fp=sorted({cat[i][0] for i in possible});fr=[c for c in labels if cover([(z,r) for z,r in cat if z==c])]
      gc=cover(cat)
    else:
      def hit(r,p):return all(a<=v<=b for v,(a,b) in zip(p,r))
      # Direct logical quantifiers over discrete nonempty support.
      possible=[i for i,(_,r) in enumerate(cat) if any(hit(r,p) for p in pts)]
      robust=[i for i,(_,r) in enumerate(cat) if all(hit(r,p) for p in pts)]
      fp=sorted({cat[i][0] for i in possible})
      fr=[c for c in labels if all(any(z==c and hit(r,p) for z,r in cat) for p in pts)]
      gc=all(any(hit(r,p) for z,r in cat) for p in pts)
    return dict(possible=possible,robust=robust,family_possible=fp,family_covering=fr,global_cover=gc,outside_possible=not gc,outside_only=not possible,unique_class=fp[0] if len(fp)==1 and fr==fp else None)
 def add(s,r,cat):
    stats[s+':cases']+=1
    stats[s+':global_cover']+=r['global_cover'];stats[s+':outside_possible']+=r['outside_possible']
    stats[s+':only_outside']+=r['outside_only'];stats[s+':unique_family']+=r['unique_class'] is not None
    stats[s+':union_family_extra']+=bool(set(r['family_covering'])-{cat[i][0] for i in r['robust']})
    stats[s+':singleton_non_robust']+=len(r['possible'])==1 and not r['robust']
    stats[s+':unique_possible_family_not_covering']+=len(r['family_possible'])==1 and not r['family_covering']
 diag=[(i,i) for i in range(7)];anti=[(i,6-i) for i in range(7)];box=((0,6),(0,6))
 for k in range(2):ck(sorted(p[k] for p in diag)==sorted(p[k] for p in anti))
 for row in d['rows']:
    cat=row['catalogue'];a=result(cat,box=box);b=result(cat,pts=diag);c=result(cat,pts=anti)
    for s,r in [('rect',a),('diag',b),('anti',c)]:
      ck(r==row[s]);add(s,r,cat)
    stats['same_marginal_different_diag']+=b!=c
    stats['same_marginal_different_possible_family']+=b['family_possible']!=c['family_possible']
    stats['same_marginal_different_global_cover']+=b['global_cover']!=c['global_cover']
 ck(dict(stats)==d['stats']);ck(len(d['rows'])==1024)
 # Independent exact witnesses: union same label, across labels, hole, alias, boundary.
 def r(a,b,c,e):return [[a,b],[c,e]]
 for name,cat in {
 'same_class_union':[('C_A',r(0,3,0,6)),('C_A',r(3,6,0,6))],
 'cross_class_union':[('C_A',r(0,3,0,6)),('C_B',r(3,6,0,6))],
 'interior_hole':[('C_A',r(0,6,0,2)),('C_A',r(0,6,4,6)),('C_A',r(0,2,2,4)),('C_A',r(4,6,2,4))],
 'alias':[('C_A',r(0,6,0,6)),('C_B',r(0,6,0,6))],
 'possible_singleton':[('C_A',r(0,3,0,6))]}.items():ck(result(cat,box=box)==d['witnesses'][name])
 ck(result([('C_A',r(0,3,0,6))],pts=[(3,6)])==d['witnesses']['boundary'])
 cat=[('C_A',r(0,3,0,3)),('C_A',r(3,6,3,6)),('C_B',r(0,3,3,6)),('C_B',r(3,6,0,3))]
 ck(result(cat,pts=diag)==d['witnesses']['same_marginals_joint_support']['diag'])
 ck(result(cat,pts=anti)==d['witnesses']['same_marginals_joint_support']['anti'])
 # Adversarial extended witnesses: boundary overlap disallows unique-class guarantee, singleton U, degenerate box.
 cat=[('C_A',r(0,6,0,6)),('C_B',r(6,7,6,7))]
 zz=result(cat,box=box);ck(zz['global_cover'] and zz['family_covering']==['C_A'] and zz['family_possible']==['C_A','C_B'] and zz['unique_class'] is None)
 zz=result([('C_A',r(0,3,0,6)),('C_A',r(3,6,0,6))],box=((3,3),(1,5)));ck(zz['unique_class']=='C_A' and zz['robust']==[0,1])
 # Exact marginal probabilities need not imply joint: ten disjoint single-failure events.
 n=10
 outcomes=[[i!=j for j in range(n)] for i in range(n)]
 ck(all(sum(v[j] for v in outcomes)==9 for j in range(n)));ck(sum(all(v) for v in outcomes)==0)
 replay=ROOT/'review_F/geometry_replay.json'
 subprocess.check_output([sys.executable,str(ROOT/'geometry.py'),str(replay)])
 ck(replay.read_bytes()==(ROOT/'geometry.json').read_bytes()==(ROOT/'geometry_replay.json').read_bytes())
 return {'checks':checks,'catalogues':1024,'supports':3072,'root_replay_sha256':hashlib.sha256(replay.read_bytes()).hexdigest(),'scope':'conditional exact geometry, no physical inference; exclusive synthetic labels only','stats':dict(stats)}
if __name__=='__main__':print(json.dumps(main(),sort_keys=True,indent=2))
