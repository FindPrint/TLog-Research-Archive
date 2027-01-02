"""Independent exported-ledger audit; no monolith / run module imported, no model refit."""
import argparse, hashlib, json, math
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.spatial.distance import cdist
P=2147483629
MECH=['ROT','EXP','IID']
VIEWS=['FIRST','MIX_LO','MIX_HI','MIX_HI_DECIM','MIX_HI_PERM','MIX_HI_SHORT']
N=0
def ck(x):
    global N;assert x;N+=1
def finite(v):return isinstance(v,(float,int)) and math.isfinite(v)
def sign(a,b):
    if isinstance(a,str) and isinstance(b,str):return 'CATEGORY_SAME' if a==b else 'CATEGORY_CHANGED'
    if not finite(a) or not finite(b):return 'UNAVAILABLE'
    t=32*math.ulp(max(abs(a),abs(b)))
    return 'UP' if b-a>t else ('DOWN' if a-b>t else 'UNRESOLVED')
def hash_(v):return hashlib.sha256(v.tobytes()).hexdigest()
def near(x,y):return (x is None and y is None) or (finite(x) and finite(y) and math.isclose(x,y,abs_tol=1e-10,rel_tol=1e-10))
def geo_oracle(c):
    z=(c-c.mean(0))/c.std(0);D=cdist(z,z);np.fill_diagonal(D,np.inf)
    d=np.sort(D,axis=1)
    v=np.sort(np.log(d[:,1])-np.log(d[:,0]))
    q=(np.arange(len(v))+.5)/len(v)
    filt=(q>=.1)&(q<=.9);x=v[filt];y=-np.log1p(-q[filt])
    two=float(x@y/(x@x))
    sums=(np.log(d[:,9,None])-np.log(d[:,:9])).sum(1)
    lb=float(9/sums.mean())
    return two,lb
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    load=lambda f:json.loads((a.evidence/f).read_text())
    rows=load('measurements.json');geom=load('geometry.json');pair=load('pairs.json');models=load('predictions.json');out=load('results.json');reg=load('registry.json')
    ck(len(rows)==96);ck(len(geom)==64);ck(len(pair)==544);ck(len(reg)==29);ck(Counter(reg.values())=={'C2':7,'C3':5,'C5':6,'C6':11})
    ck(all(pow(2,j,P)!=1 for j in range(1,257)));ck(all(P%d for d in range(2,math.isqrt(P)+1)))
    alias=0;raw=0;fields=0;deps=Counter();overshoot=Counter()
    for g in range(32):
        rng=np.random.default_rng(12913000+g);init=rng.integers(0,P,8,dtype=np.int64);inc=rng.integers(P//20,P//4,8,dtype=np.int64)
        rot=np.array([(init+j*inc)%P for j in range(256)])
        exp=np.array([[(int(i)*pow(2,j,P))%P for i in init] for j in range(256)],dtype=np.int64)
        ck(len(np.unique(exp,axis=0))==256)
        iid=rng.integers(0,P,(256,8),dtype=np.int64);iid[0]=init
        snap=rng.integers(0,P,(128,8),dtype=np.int64);perms=[rng.permutation(128) for j in range(3)]
        lo,hi=((1,5) if not g%2 else (3,7)) if g>=26 else ((2,6) if not g%2 else (4,8))
        for d,rec in zip((lo,hi),geom[2*g:2*g+2]):
            ang=2*np.pi*snap[:,:d]/P;c=np.concatenate([np.cos(ang),np.sin(ang)],axis=1)
            t,l=geo_oracle(c)
            ck(rec['D']==d);ck(rec['ambient']==2*d);ck(rec['rank']==2*d);ck(rec['rank_div2']==d);ck(near(t,rec['TwoNN']));ck(near(l,rec['LevinaBickel']))
        for j,A in enumerate((rot,exp,iid)):
            r=rows[3*g+j];ck(r['group']==g and r['mech']==MECH[j] and r['lo']==lo and r['hi']==hi)
            c=np.cos(2*np.pi*A/P)
            lo2=np.cos(2*np.pi*A[:,:lo]/P);hi2=np.cos(2*np.pi*A[:,:hi]/P)
            ck(np.array_equal(lo2[:,0],hi2[:,0]));alias+=1
            low=c[:,:lo].sum(1)/np.sqrt(lo);high=c[:,:hi].sum(1)/np.sqrt(hi)
            xs=[c[:128,0],low[:128],high[:128],high[::2],high[:128][perms[j]],high[:64]]
            ck(np.array_equal(np.sort(xs[2]),np.sort(xs[4])));ck(np.array_equal(xs[2][:64],xs[5]))
            for view,x in zip(VIEWS,xs):
                b=r['views'][view];ck(b['sha']==hash_(x));ck(b['n']==len(x));raw+=1
                f=b['fields'];ck(set(f)==set(reg))
                for k,v in f.items():
                    fields+=1;ck(v['value'] is None or isinstance(v['value'],str) or finite(v['value']))
                    ck(v['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY','NON_ESTIMABLE'))
                    ck(v['temporal_qualification']==('NOT_QUALIFIED_UNORDERED_ROWS' if view=='MIX_HI_PERM' else 'DECLARED_ORDER_NOT_VALIDATED_CLOCK'))
                    if k in ('TwoNN','LevinaBickel'):
                        s=v['known_support'];ck(s['m']==6 and s['tau']==1 and s['vectors']==len(x)-5)
                        if finite(v['value']) and v['value']>s['m']:overshoot[(k,view)]+=1
                vals={k:v['value'] for k,v in f.items()}
                if finite(vals['DFA_Dim']):
                    ck(near(vals['Hurst'],2-vals['DFA_Dim']));deps['Hurst_DFA']+=1
                if finite(vals['SpectralBeta']):
                    ck(near(vals['SpectralDimensionBruteInfo'],(5-vals['SpectralBeta'])/2));deps['Beta_Brute']+=1
                if finite(vals['SpectralDimension']):
                    ck(near(vals['SpectralDimension'],vals['SpectralDimensionBruteInfo']));deps['Spectral_qualified']+=1
            ck(r['angular']['pred']==MECH[j])
    lookup={(r['group'],r['mech']):r for r in rows}
    for q in pair:
        a1,b1={'D':('MIX_LO','MIX_HI'),'PROJECTION':('FIRST','MIX_HI'),'CADENCE':('MIX_HI','MIX_HI_DECIM'),'PERM':('MIX_HI','MIX_HI_PERM'),'N':('MIX_HI','MIX_HI_SHORT'),'EXP_V_ROT':('MIX_HI','MIX_HI'),'IID_V_ROT':('MIX_HI','MIX_HI')}[q['contrast']]
        arow=lookup[q['group'],q['mech']];brow=lookup[q['group'],{'EXP_V_ROT':'EXP','IID_V_ROT':'IID'}.get(q['contrast'],q['mech'])]
        ck(set(q['fields'])==set(reg))
        for k,v in q['fields'].items():
            ck(v['a']==arow['views'][a1]['fields'][k]['value']);ck(v['b']==brow['views'][b1]['fields'][k]['value']);ck(v['sign']==sign(v['a'],v['b']))
    for label,v in out['contrasts'].items():
        for s,ss in v.items():
            for mech,mm in ss.items():
                pp=[p for p in pair if p['contrast']==label and p['split']==s and p['mech']==mech]
                for k,z in mm.items():
                    ck(Counter({j:n for j,n in z.items() if n})==Counter(p['fields'][k]['sign'] for p in pp))
    for k,nul in out['nulls'].items():
        cal=[p['fields'][k] for p in pair if p['contrast']=='PERM' and p['split']=='CAL' and p['mech']=='IID']
        num=[abs(q['b']-q['a']) for q in cal if finite(q['a']) and finite(q['b'])];cat=[(q['a'],q['b']) for q in cal if isinstance(q['a'],str) and isinstance(q['b'],str)]
        ck(nul['ncal_num']==len(num));ck(nul['ncal_cat']==len(cat));ck(nul['limit']==(max(num) if num else None));ck(nul['category_transitions']==[list(z) for z in sorted(set(cat))])
        for name,rec in nul['held'].items():
            ss,mm=name.rsplit('_',1)
            obs=[p['fields'][k] for p in pair if p['contrast']=='PERM' and p['split']==ss and p['mech']==mm]
            v=[abs(q['b']-q['a']) for q in obs if finite(q['a']) and finite(q['b'])];c=[(q['a'],q['b']) for q in obs if isinstance(q['a'],str) and isinstance(q['b'],str)]
            ck(rec['n_num']==len(v));ck(rec['n_cat']==len(c));ck(rec['unavailable']==len(obs)-len(v)-len(c));ck(rec['exceed']==(sum(z>max(num) for z in v) if num else None));ck(rec['cat_exceed']==(sum(z not in cat for z in c) if cat else None))
    y=np.array([MECH.index(r['mech']) for r in rows]);ck(len(models)==96)
    for k,r in models.items():
        pr=np.array(r['p']);ck(pr.shape==(96,3));ck(np.allclose(pr.sum(1),1));ck(np.all(pr>=0))
        loss=np.sum((pr-np.eye(3)[y])**2,axis=1)/3;ck(np.allclose(loss,r['loss'],rtol=0,atol=1e-15))
        for s,score in r['scores'].items():
            ix=[i for i,row in enumerate(rows) if row['split']==s or s=='HELD' and row['split'].startswith('HELD')]
            ck(score['n']==len(ix));ck(near(score['Brier'],np.mean(loss[ix])));ck(near(score['accuracy'],np.mean(pr[ix].argmax(1)==y[ix])))
    boots=np.random.default_rng(12913999).integers(0,12,(4000,12))
    for k,r in out['bootstrap'].items():
        a1=np.array(models[r['ref']]['loss']);b1=np.array(models[k]['loss']);gain=(a1-b1)[60:].reshape(12,3).mean(1)
        ck(np.allclose(gain,r['per_group'],rtol=0,atol=1e-15));ck(near(gain.mean(),r['gain']));ck(np.allclose(np.quantile(gain[boots].mean(1),[.025,.975]),r['CI95'],atol=1e-15))
        if r['selected_on_CAL']:
            ck(k==min([j for j in models if j.startswith(k[:2]+'_FAM_')],key=lambda j:(models[j]['scores']['CAL']['Brier'],j)))
    ck(out['gates']['G1_first_alias_pairs']==alias);ck(out['gates']['G2_rank_correct']==64);ck(out['gates']['G3_angular_correct']==96)
    for k in ('TwoNN','LevinaBickel'):ck(out['gates']['G4_ordered'][k]==sum(geom[2*g+1][k]>geom[2*g][k] for g in range(32)))
    a.out.write_text(json.dumps(dict(assertions=N,fields=fields,raw_reconstructed=raw,first_alias=alias,geometry_oracles=64,dependencies=deps,overshoots={k+'_'+v:n for (k,v),n in overshoot.items()},models_no_refit=len(models),pair_records=len(pair)),sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
