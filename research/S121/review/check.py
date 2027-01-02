"""Independent verification of S121 outputs, without importing campaign generators."""
import collections,json,hashlib,itertools,random
from pathlib import Path
from fractions import Fraction as F
import numpy as np
from scipy.sparse import csr_matrix
ROOT=Path(__file__).resolve().parents[2]
checks=collections.Counter()
def ck(label,cond):
    checks[label]+=1
    assert cond,label
def read(path):return json.loads((ROOT/path).read_text())
def markov():
    counts=collections.Counter();orientation=collections.Counter();ratios=[]
    for n in (4,5,7):
        for kind in ('cycle','path','star','weighted','directed'):
            edges={}
            if kind=='cycle':edges={tuple(sorted((i,(i+1)%n))):2 for i in range(n)}
            elif kind=='path':edges={(i,i+1):1 for i in range(n-1)}
            elif kind=='star':edges={(0,i):1 for i in range(1,n)}
            elif kind=='weighted':edges={(i,i+1):2**i for i in range(n-1)}|{(0,n-1):3}
            if kind=='directed':
                pi=[F(1,n)]*n
                P=[{i:F(1,5),(i+1)%n:F(7,10),(i-1)%n:F(1,10)} for i in range(n)]
            else:
                deg=[sum(v for e,v in edges.items() if i in e) for i in range(n)]
                pi=[F(v,sum(deg)) for v in deg]
                P=[{i:F(1,2)}|{(j if i==k else k):F(v,2*deg[i]) for (j,k),v in edges.items() if i in (j,k)} for i in range(n)]
            rev=[{j:pi[j]*P[j][i]/pi[i] for j in range(n) if i in P[j]} for i in range(n)]
            def rows(x,T):
                hist=[[F(int(i==x)) for i in range(n)]]
                for t in range(16):
                    z=[F(0)]*n
                    for j,v in enumerate(hist[-1]):
                        for k,p in T[j].items():z[k]+=v*p
                    hist.append(z)
                return hist
            for i,j in itertools.product(range(n),repeat=2):
                q=pi[i]*P[i].get(j,0)-pi[j]*P[j].get(i,0)
                qr=pi[i]*rev[i].get(j,0)-pi[j]*rev[j].get(i,0)
                ck('current',q==-qr);orientation['current_sign_reversal']+=1
                orientation['nonzero_signed_current']+=bool(q)
            for x in range(n):
                a,b=rows(x,P),rows(x,rev)
                for t in range(17):
                    ck('diagonal',a[t][x]==b[t][x]);orientation['return_diagonal_equal']+=1
                for s,t in itertools.product(range(9),repeat=2):
                    p=a[s+t][x];z=sum(a[s][j]*b[t][j]*pi[x]/pi[j] for j in range(n))
                    v=sum(a[s][j]*b[t][j]*(pi[x]/pi[j])**2 for j in range(n))-z*z
                    raw=sum(a[s][j]*a[t][j] for j in range(n))
                    weighted=sum(a[s][j]*a[t][j]*pi[x]/pi[j] for j in range(n))
                    ck('return',p==z);counts['return_reverse_exact']+=1
                    counts['raw_mismatch']+=raw!=p
                    counts['variance_checks']+=1
                    if kind!='directed':
                        ck('reversible',weighted==p);counts['reversible_weighted_exact']+=1
                        if len(set(pi))==1:ck('uniform',raw==p);counts['uniform_reversible_raw_exact']+=1
                    else:counts['nonreversible_forward_weighted_mismatch']+=weighted!=p
                    if p in (0,1):counts['variance_ratio_undefined']+=1
                    else:
                        r=v/(p*(1-p));ratios.append(r)
                        counts['paired_variance_'+('larger' if r>1 else 'smaller' if r<1 else 'equal')]+=1
    j=read('root/markov_results.json')
    ck('counts',all(j['counts'][k]==v for k,v in counts.items()))
    ck('orientation_counts',read('root/orientation_results.json')['counts']==dict(orientation))
    ck('extrema',float(min(ratios))==j['min_variance_ratio_float'] and float(max(ratios))==j['max_variance_ratio_float'])
    return {'counts':dict(counts),'orientation':dict(orientation),'ratio_min':float(min(ratios)),'ratio_max':float(max(ratios))}
def inverse():
    cat=list(itertools.product((-1,0,1),(-1,0,1),(1,2),(0,1)));Q=('system','context','transport','effect')
    cst={'repeat':18,'energy':22,'independent':44,'cadence':30,'intervention':64}
    def pred(i,q):
        a,b,g,c=cat[i];y=16*(a+b)+4*c
        return dict(axis=16*c,target=y,repeat=y,energy=16*(a+b)**2,independent=16*a,cadence=16*g,intervention=y+16*a*(1-c))[q]
    def label(i,q):
        a,b,g,c=cat[i];return str(dict(system=a,context=c,transport=g,effect=a*(1-c))[q])
    result={}
    for cohort,n in [('DEV',25),('HELD',100)]:
        rows=read('C/private/'+cohort+'/rows.json')
        ck('inverse_count',len(rows)==32*n)
        lookup={}
        for r in rows:
            eng=0;prior=0
            groupkey=(r['group'],r['policy'],r['budget'],r['intervention'],r['stop'])
            ck('unique_configuration',groupkey not in lookup);lookup[groupkey]=r
            for t in r['trace']:
                eng+=145*len(t['coords'])+648
                ck('monotone_cost',prior<=t['cost']<=r['budget']);prior=t['cost']
                blocked=t['blocked'];joint=r['scenario']!='unqualified_joint';truth=r['truth']
                exact=set(map(tuple,t['exact']));E=[];L=[];U=[]
                for i in range(36):
                    def compatible(q,rad):
                        lo,hi=t['obs'][q];center=pred(i,q)
                        return lo<=center+rad and hi>=center-rad
                    if all(compatible(q,1) for q in t['coords']):E.append(i)
                    if blocked or all(compatible(q,1 if (i,q) in exact else 3) for q in t['coords']):U.append(i)
                    if not blocked and joint and i in E and all((i,q) in exact for q in t['coords']):L.append(i)
                ck('oracle_LU',L==t['L'] and U==t['U'])
                if not blocked and joint:ck('oracle_sandwich',set(L)<=set(E)<=set(U))
                for q in Q:
                    a=t['cert'][q]['answer']
                    if blocked or not joint:ck('invalid_block',a is None)
                    elif a is not None:
                        ck('unique_sound',bool(L) and {label(i,q) for i in E}=={a} and {label(i,q) for i in U}=={a})
                        if r['scenario']!='hidden_swap':ck('nominal_truth',a==label(truth,q))
            ch=r['charges'];ck('cost_engine',eng==ch['certificate_engine'])
            ck('cost_direct',ch['acquisition']==24+sum(cst.get(q,0) for q in t['coords']) and ch['fast_bounds']==36*len(t['coords']) and ch.get('exact_bounds',0)==4*len(exact))
            ck('cost_total',sum(ch.values())==r['cost']==prior)
            ck('result_truth',r['correct']==(r['answer']==label(r['truth'],r['question'])))
            ck('result_false',r['false']==(r['answer'] is not None and not r['correct']))
        sums=collections.Counter();nom={}
        for k,r in lookup.items():
            if k[-1]!='question':continue
            other=lookup[k[:-1]+('all',)]
            ck('same_prefix',other['trace'][:len(r['trace'])]==r['trace'])
            d=other['cost']-r['cost'];sums['saved']+=d>0;sums['saved_sum']+=d;sums['lost_unique']+=r['answer'] is not None and other['answer'] is None;sums['duels']+=1
            if r['scenario']=='nominal' and r['budget']==10500 and r['intervention']:
                a=nom.setdefault(r['policy'],collections.Counter())
                a['n']+=1;a['correct_question']+=r['correct'];a['correct_all']+=other['correct'];a['cost_question']+=r['cost'];a['cost_all']+=other['cost']
        result[cohort]={'paired':dict(sums),'nominal_high_menu':{k:dict(v) for k,v in nom.items()}}
    return result
def graph():
    root=read('A/public/results.json');g=np.load(ROOT/'A/private/graphs.npz')
    out={}
    for name in ('gasket_m3','gasket_m4','gasket_m6','cycle128'):
        deg=g[name+'_deg'];edges=g[name+'_edges'];V=len(deg)
        # alternate sparse propagation, not eigendecomposition
        i=np.r_[edges[:,0],edges[:,1],np.arange(V)];j=np.r_[edges[:,1],edges[:,0],np.arange(V)]
        w=np.r_[np.full(2*len(edges),.125),1-deg/8]
        P=csr_matrix((w,(i,j)),shape=(V,V));p=np.zeros(V);p[0]=1.;vals={}
        for t in range(8193):
            if t in (16,64,256,1024,4096,8192):vals[t]=p[0]
            if t<8192:p=P@p
        slope=lambda a,b:-2*np.log(vals[b]/vals[a])/np.log(b/a)
        q=vals[8192]*V;d=abs(slope(16,64)-slope(64,256))
        matching=[x for x in root['conditions'].values() if x['graph']==name and x['start_law']=='corner' and x['transition']=='symmetric']
        for x in matching:
            f=x['finite_qualification'];ck('factor_gate',abs(q-f['factor_return_over_plateau_at_8192'])<1e-8 and abs(d-f['factor_DEV_spectral_slope_difference'])<1e-10 and f['qualified']==(q>=5 and d<=.35))
        out[name]={'ratio_to_plateau':q,'slope_difference':d,'qualified':bool(q>=5 and d<=.35)}
    return out
def extension():
    report=read('A/public/results_extension.json')
    g=np.load(ROOT/'A/private/graphs_extension.npz');z=np.load(ROOT/'A/private/pairs_extension.npz')
    out={}
    for name in ('gasket_m7','gasket_m8'):
        deg=g[name+'_deg'];edges=g[name+'_edges'];V=len(deg)
        i=np.r_[edges[:,0],edges[:,1]];j=np.r_[edges[:,1],edges[:,0]]
        p=np.zeros(V);p[0]=1.;ret=np.empty(8193);ret[0]=1
        for t in range(1,8193):
            p=p*(1-deg/8)+np.bincount(j,weights=p[i]/8,minlength=V)
            ret[t]=p[0]
        scales=np.array([16,64,256,1024,4096])
        q=ret[-1]*V;sp=-2*np.diff(np.log(ret[scales]))/np.diff(np.log(scales));d=abs(sp[1]-sp[0])
        for k in (1,2,3,4):
            key=f'{name}_k{k}';x=report['conditions'][key];f=x['finite_qualification']
            ck('extension_gate',abs(q-f['factor_return_over_plateau_at_8192'])<1e-10 and abs(d-f['factor_DEV_spectral_slope_difference'])<1e-10 and f['qualified']==(q>=5 and d<=.35))
            expect=[]
            for n in scales:
                r=np.arange(2*n+1)
                expect.append([np.sum(ret[0:2*n+1:2]**k),np.sum(ret[:2*n+1]**k*(n+1-abs(r-n)))])
            ck('extension_expected',np.allclose(expect,x['expected_meeting'],rtol=1e-12,atol=1e-12))
            for cohort in ('DEV','HELD'):
                raw=z[key+'_'+cohort];m=raw.reshape(-1,5,2).mean(axis=0)
                ck('extension_raw_mean',np.array_equal(m,x['counts'][cohort]['mean']))
        out[name]={'ratio_to_plateau':q,'slope_difference':d,'qualified':bool(q>=5 and d<=.35)}
    duel=report['reference_duel']['extension_all']
    for obs,r in [('S_sync','R2'),('O_async','R4')]:
        vals=duel[obs]['DEV_return_spectral'];ck('conditional_ref_duel',min(vals,key=vals.get)==r)
        ck('analytic_baseline',duel[obs]['analytic_kernel']<vals[r])
    return out
def provenance():
    # metadata only: no loading trajectory payload or HELD observations.
    files=read('D/public/droplet_split.json');qual=read('D/public/droplet_qualification.json');r1=read('D/public/droplet_R1_protocol.json')
    dv={f for p in files.values() for f in p['DEV']};hl={f for p in files.values() for f in p['HELD']}
    ck('droplet_split_separate',not dv&hl and len(dv)==11 and len(hl)==8)
    ck('droplet_no_held_in_qualification',{x['file'] for x in qual['rows']}==dv)
    ck('droplet_original_no_go',not qual['all_geometry_pass'] and qual['held_not_downloaded']==8)
    ck('droplet_R1_frozen_subsets',set(r1['dev'])<=dv and set(r1['held'])<=hl and not set(r1['dev'])&set(r1['held']))
    ck('droplet_selected_dev_pass',all(x['geometry_pass'] for x in qual['rows'] if x['file'] in r1['dev']))
    return {'initial_dev_files':len(dv),'initial_held_files':len(hl),'failed_geometry':[x['file'] for x in qual['rows'] if not x['geometry_pass']], 'R1_DEV':len(r1['dev']),'R1_HELD':len(r1['held']),'scope':'metadata only; no HELD trajectory payload consumed'}
def atlas():
    r=read('B/public/result.json');d=read('B/private/derived.json');rows=d['rows'];raw=np.load(ROOT/'B/private/raw_synthetic.npz')['raw']
    groups={g:[i for i,x in enumerate(rows) if x['group']==g] for g in range(20)}
    ck('groups',all(len(ix)==11 for ix in groups.values()) and len(rows)==220)
    ck('split',set(range(7)).isdisjoint(range(7,10)) and set(range(10)).isdisjoint(range(10,20)))
    alias_count=0
    for g,ix in groups.items():
        dct={rows[i]['mode']:i for i in ix}
        for a,b in [('N','C3'),('I4','C4'),('I6','C6')]:
            ck('atlas_alias',np.array_equal(raw[dct[a],:,:4],raw[dct[b],:,:4]))
            alias_count+=1
    return {'groups':len(groups),'worlds':len(rows),'held_groups':10,'aliases':alias_count}
if __name__=='__main__':
    out={'markov':markov(),'inverse':inverse(),'graph':graph(),'extension':extension(),'atlas':atlas(),'provenance':provenance()}
    out['checks']=dict(checks);out['assertions']=sum(checks.values())
    print(json.dumps(out,indent=2,sort_keys=True))
