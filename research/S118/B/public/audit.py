"""Independent structural, physical-support and algebraic audit of S118-B outputs."""
import argparse,collections,hashlib,itertools,json,math
from pathlib import Path
import numpy as np

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('data',type=Path);p.add_argument('R1',type=Path);p.add_argument('R2',type=Path);p.add_argument('results',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    X=np.load(a.data,allow_pickle=False)['X'];j=json.loads(a.results.read_text());r=json.loads(a.R2.read_text());r1=json.loads(a.R1.read_text());n=0
    assert X.shape==(2,2,12,3,2,256,4);n+=1
    assert np.isfinite(X).all() and np.array_equal(X[...,0],abs(X[...,3]));n+=2
    assert np.all((X[...,0]>=0)&(X[...,0]<=1)) and np.all(abs(X[...,1])<=1) and np.all(X[...,2]>=0);n+=3
    hashes={sha(a.data)};assert j['data_sha256'] in hashes and j['measurements_sha256']==sha(a.R2);n+=2
    # Distinct generated chains; not proof of thermodynamic mixing, but no duplicate bytes.
    hs={hashlib.sha256(X[key].tobytes()).hexdigest() for key in np.ndindex(X.shape[:5])}
    assert len(hs)==288;n+=1
    assert len(r1)==len(r)==144 and len({tuple(x['key']) for x in r})==144;n+=2
    assert set(tuple(x['key']) for x in r)==set(np.ndindex(X.shape[:4]));n+=1
    assert a.R1.read_bytes()==a.R2.read_bytes();n+=1
    c=collections.Counter();slots=0
    for u,v in zip(r1,r):
        assert u['key']==v['key'];n+=1
        for k,row in u['views'].items():
            t=v['views'][k];assert len(row['fields'])==29 and row['simple']==t['simple'] and row['status']==t['status'];n+=3
            for f,one in row['fields'].items():
                assert one==t['fields'][f];n+=1;slots+=1;c[one['status']]+=1
    assert slots==29232;n+=1
    z={tuple(v['key']):v for v in r}
    opposite=0;relation=0;max_error=0.
    for i,jj,k,l in itertools.product(range(2),range(2),range(12),range(2)):
        aa,bb=z[i,jj,k,l],z[i,jj,k,l+1]
        for v in aa['views']:
            f,g=aa['views'][v]['fields'],bb['views'][v]['fields']
            p,q=f['SpectralBeta']['value'],f['SpectralDimensionBruteInfo']['value']
            p2,q2=g['SpectralBeta']['value'],g['SpectralDimensionBruteInfo']['value']
            if all(isinstance(v,(int,float)) for v in (p,q,p2,q2)):
                e1=abs(q-(5-p)/2);e2=abs(q2-(5-p2)/2)
                assert e1==e2==0.;relation+=1;n+=2
                opposite+=int((p2-p)*(q2-q)<0);max_error=max(max_error,e1,e2)
    assert relation==opposite==672;n+=1
    for k,b in j['prediction'].items():
        assert len(b)==41;n+=1
        for name,value in b.items():
            for m,s in value['models'].items():
                assert len(s['block_brier'])==s['n_independent_held_blocks']==12;n+=1
                assert 0<=s['brier']<=1 and 0<=s['accuracy']<=1;n+=2
                assert math.isclose(np.mean(s['block_brier']),s['brier'],abs_tol=1e-15,rel_tol=1e-14);n+=1
                assert s['n_held']==(24 if k.endswith('Q1') else 36);n+=1
    signs=collections.Counter()
    for d in j['signed_Q4']['per_field'].values(): signs.update(d)
    assert sum(signs.values())==19488;n+=1
    a.out.write_text(json.dumps({'assertions':n,'distinct_generated_chains':len(hs),'R1_R2_field_slots_compared':slots,'measurement_bytes_equal':True,'field_status':dict(c),
      'spectral_algebraic_pair':{'identity':'SpectralDimensionBruteInfo=(5-SpectralBeta)/2','adjacent_comparisons':relation,'opposite_sign_changes':opposite,'max_pointwise_identity_error':max_error},
      'signed_counts':dict(signs),'results_sha256':sha(a.results)},sort_keys=True,indent=2)+'\n')
    print('assertions',n)
if __name__=='__main__':main()
