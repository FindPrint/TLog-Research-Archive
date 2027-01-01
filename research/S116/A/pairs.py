"""Every unordered estimator pair, explicit sign orientation; no averaging of anchors."""
import gzip,json,itertools,collections,math
from pathlib import Path
H=Path(__file__).resolve().parent
def num(v):return type(v) in (int,float) and math.isfinite(v)
def compare(x,y):
 if not(num(x) and num(y)):return None
 d=x-y
 return 0 if abs(d)<=32*math.ulp(max(abs(x),abs(y),1e-300)) else 1 if d>0 else -1
def dump(p,x):
 b=(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
 p.write_bytes(gzip.compress(b,mtime=0) if p.suffix=='.gz' else b)
def main():
 rows=json.loads(gzip.decompress((H/'measurements.json.gz').read_bytes()));held=[r for r in rows if r['split']==1]
 keys=sorted(held[0]['scales']['128']['base']['A']['fields']);assert len(keys)==29
 out=[];counts={};checks=0
 for task,a,b in [('PHYS_FILTER','PHYS','FILTER'),('TRANSPORT_SHAM','TRANSPORT','SHAM')]:
  for n,c,st in itertools.product((128,256,512),('A','B','C','W'),('ALL','a<1.5','a>=1.5')):
   rr=[r for r in held if st=='ALL' or (r['alpha']<1.5)==(st=='a<1.5')];data=[]
   for r in rr:
    p=r['scales'][str(n)]['end'];data.append({f:compare(p[a][c]['fields'][f]['v'],p[b][c]['fields'][f]['v']) for f in keys})
   alias=(task=='PHYS_FILTER' and c in 'ABW') or (task=='TRANSPORT_SHAM' and c in 'ABC')
   if alias:assert all(v is None or v==0 for x in data for v in x.values());checks+=1
   summary=collections.Counter()
   for f,g in itertools.combinations(keys,2):
    z=collections.Counter(f'{x[f]},{x[g]}' if x[f] is not None and x[g] is not None else 'NON_COMPARABLE' for x in data)
    assert sum(z.values())==len(rr);checks+=1
    opp=z['-1,1']+z['1,-1'];same=z['-1,-1']+z['1,1'];both=opp+same
    rec={'task':task,'n':n,'channel':c,'stratum':st,'pair':[f,g],'n_groups':len(rr),'joint':dict(z),'opposed':opp,'concordant':same,'both_nonzero':both}
    out.append(rec)
    summary['pairs']+=1;summary['pairs_any_opposition']+=int(opp>0);summary['pairs_all_available_unresolved']+=int(sum(z.values())-z['NON_COMPARABLE']>0 and sum(z.values())-z['NON_COMPARABLE']==z['0,0']);summary['pairs_no_joint_numeric']+=int(z['NON_COMPARABLE']==len(rr));summary['sign_comparisons_opposed']+=opp;summary['sign_comparisons_concordant']+=same
   counts[f'{task}:{n}:{c}:{st}']=dict(summary)
 result={'scope':'EXPLORATORY_ALREADY_SEEN_HOLDOUT','groups':len(held),'pair_rows':len(out),'checks':checks,'pairs_percell':406,'summary':counts,'physical_causality':False}
 dump(H/'pairs.json.gz',out);dump(H/'pairs_summary.json',result);print(result['pair_rows'],result['checks'])
if __name__=='__main__':main()
