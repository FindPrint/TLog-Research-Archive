import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[k]='1'
import argparse, concurrent.futures, hashlib, importlib.util, json, math, sys, csv
from pathlib import Path
import numpy as np
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor
P=Path(__file__).resolve().parent
MON=P.parent.parent/'s95/root/deliver/TLog_V3_4_2_Universel_Candidate.py'
HASH='950df6e54188440b213aac04422df65b5bbff35cf59f1bbec550a01aa42e0b06'
assert hashlib.sha256(MON.read_bytes()).hexdigest()==HASH
sp=importlib.util.spec_from_file_location('tlog_s100c',MON)
m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;sp.loader.exec_module(m)
F=list(m.h8_registry()['fields']); assert len(F)==29
CLS={f'C{k}':[n for n,v in m.h8_registry()['fields'].items() if v['h8_class']==f'C{k}'] for k in [2,3,5,6]}
assert sorted(sum(CLS.values(),[]))==sorted(F)
SIZE={2:[24,32,40,48],3:[14,16,20,24],4:[12,14,16,18],5:[8,9,10,11]}
REG={'critical':1.}
WINDOWS=(128,256,512)
STRIDE={2:8,3:16,4:32,5:32}
TARGETS=['U','xi_over_L','log_g4']
MODES=['META','BASE','META_C1','META_C4','BASE_C1','BASE_C4','BASE_C2','BASE_C3','BASE_C5','BASE_C6','BASE_29','BASE_SIGN','BASE_PAIR_SIGN']+[f'FIELD:{k}' for k in F]
ROOT=P.parent/'A/raw'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def clean(x):
    if isinstance(x,dict):return {str(k):clean(v) for k,v in x.items()}
    if isinstance(x,(tuple,list)):return [clean(v) for v in x]
    if isinstance(x,np.generic):return clean(x.item())
    if isinstance(x,float) and not math.isfinite(x):return None
    if isinstance(x,np.ndarray):return clean(x.tolist())
    return x
def write(p,x):
    p.write_text(json.dumps(clean(x),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def load(p):return json.loads(p.read_text())
def rows(part,pair=0):
    cells=[(D,L,reg,part,pair) for D,ls in SIZE.items() for L in (ls[:2] if part=='DEV' else [ls[2 if part=='CAL' else 3]]) for reg in REG]
    return cells
def filename(D,L,reg,part,c):
    return ROOT/part/f'D{D}_L{L}_{reg}_C{c}.csv'
def trajectory(D,L,reg,part,c):
    p=filename(D,L,reg,part,c)
    x=np.genfromtxt(p,delimiter=',',names=True)
    assert set(x.dtype.names)=={'t','E','M','S_kmin','cluster_size'},p
    assert len(x)==1536 and np.all(np.isfinite(np.column_stack([x[n] for n in x.dtype.names]))),p
    d=np.diff(x['t']); assert len(d) and np.all(d==d[0]) and d[0]>0
    assert np.all(abs(x['M'])<=1) and np.all(x['S_kmin']>=-1e-9),p
    return x,sha(p)
def coupling(x,D,L):
    M=x['M']; S=x['S_kmin']; m2=float(np.mean(M**2)); m4=float(np.mean(M**4)); ss=float(np.mean(S))
    chi=L**D*m2
    U= (1.-m4/(3*m2*m2)) if m2>0 else None
    xi=(math.sqrt(chi/ss-1)/(2*math.sin(math.pi/L))) if ss>0 and chi>ss else None
    g4=3*(L/xi)**D*U if xi and U and U>0 else None
    ll=math.log(g4) if g4 is not None and g4>0 and math.isfinite(g4) else None
    return {'M2':m2,'M4':m4,'S_mean':ss,'chi':chi,'U':U,'xi':xi,'xi_over_L':xi/L if xi else None,'g4':g4,'log_g4':ll,'status':'AVAILABLE' if ll is not None else 'NON_ESTIMABLE'}
def corr(x,y):
    if np.std(x)<=1e-12 or np.std(y)<=1e-12:return None
    return float(np.corrcoef(x,y)[0,1])
def direct(x):
    return {'mean':float(np.mean(x)),'sd':float(np.std(x)),'q10':float(np.quantile(x,.1)),'q50':float(np.median(x)),'q90':float(np.quantile(x,.9)),'span':float(np.ptp(x)),'diff2':float(np.mean(np.diff(x)**2)),'acf1':corr(x[:-1],x[1:])}
def battery(x,backend='f3',dt=4.,resolution=None,ordered=True):
    r=m.s57_qualified_battery(x,backend=backend,order='ordered_time' if ordered else 'unordered',dt=dt if ordered else None,clock_provenance='synthetic Wolff cluster update count; NOT_PHYSICAL_TIME' if ordered else None,resolution=resolution)
    out={k:{a:v[a] for a in ('value','status','kind','unit','quantity_type','temporal_qualification')} for k,v in r['fields'].items()};assert set(out)==set(F);return clean(out)
def chain_meta(D,L,reg,part,c,h):
    with (ROOT.parent/f'summary_{part}.csv').open() as f:
        rr=[r for r in csv.DictReader(f) if int(r['D'])==D and int(r['L'])==L and r['regime']==reg and int(r['chain'])==c]
    assert len(rr)==1 and rr[0]['sha256']==h
    r=rr[0]
    return {'sha256':h,'qualified':bool(int(r['qualified'])),'ess':[float(r[k]) for k in ['ess_E','ess_m2','ess_S']],'g4':float(r['g4']) if r['g4'] else None,'beta':float(r['beta']),'beta_c':float(r['beta_c']),'stride':int(r['stride'])}
def cell_meta(D,L,reg,part):
    with (ROOT.parent/f'aggregate_{part}.csv').open() as f:
        rr=[r for r in csv.DictReader(f) if int(r['D'])==D and int(r['L'])==L and r['regime']==reg]
    assert len(rr)==1
    r=rr[0]
    return {'qualified':bool(int(r['qualified'])),'g4':float(r['g4']) if r['g4'] else None,'boot_g4_valid':int(r['boot_g4_valid'])}
def measure(args):
    D,L,reg,part,pair=args
    x,h=trajectory(D,L,reg,part,pair); y,hy=trajectory(D,L,reg,part,pair+3)
    mx=chain_meta(D,L,reg,part,pair,h);my=chain_meta(D,L,reg,part,pair+3,hy)
    assert mx['stride']==my['stride']==STRIDE[D]
    c=coupling(y,D,L)
    if c['g4'] is not None and my['g4'] is not None:
        assert math.isclose(c['g4'],my['g4'],rel_tol=1e-10,abs_tol=1e-10),(D,L,reg,c,my)
    c['formula_status']=c['status']; c['status']='AVAILABLE' if c['status']=='AVAILABLE' and my['qualified'] else 'REFUSED_NUMERIC_OR_ESS'
    c['target_status']={k:'AVAILABLE' if c[k] is not None and math.isfinite(c[k]) and min(my['ess'])>=30 else 'REFUSED_NUMERIC_OR_ESS' for k in TARGETS}
    res={'D':D,'L':L,'reg':reg,'part':part,'pair':pair,'source_sha':h,'target_sha':hy,'source_meta':mx,'target_meta':my,'cell_meta':cell_meta(D,L,reg,part),'target':c,'windows':[]}
    for w in WINDOWS:
        vx=[x[k][:w] for k in ['E','M','S_kmin']]
        sw={'w':w,'raw':[direct(a) for a in vx],'coupling':coupling(x[:w],D,L),'cross':[corr(vx[0],vx[1]),corr(vx[0],vx[2]),corr(vx[1],vx[2])],'fields':[battery(a,dt=STRIDE[D]) for a in vx]}
        res['windows'].append(sw)
    return res
def arr(v):return [float(x) if x is not None else np.nan for x in v]
def typed(row,k):
    v=row[k];value=v['value']
    if k=='SpectralRegime':
        return [float(value==a) for a in ('powerlaw_fbm','powerlaw_fgn','nonqualified_spectrum')]+[float(value is None)]
    return [float(value) if value is not None and v['status'] in ('AVAILABLE_ZERO','AVAILABLE_POINT') else np.nan,float(v['status'] in ('AVAILABLE_ZERO','AVAILABLE_POINT'))]
def vector(row,mode):
    f=[row['D'],row['L'],math.log(row['L']),REG[row['reg']]]
    if mode=='META':return f
    if mode in ('META_C1','META_C4'):
        for w in row['windows']:
            for a in w['raw']:
                keys=['span','mean','diff2'] if mode=='META_C1' else ['sd','acf1']
                f+=arr([a[k] for k in keys])
            if mode=='META_C4':f+=arr([w['coupling']['chi']])
        return f
    for w in row['windows']:
        for a in w['raw']:f+=arr([a[k] for k in ['mean','sd','q10','q50','q90','span','diff2','acf1']])
        f+=arr(w['cross'])
        # independent physical simple comparator, all computed on feature chain
        f+=arr([w['coupling'][k] for k in ['M2','M4','chi','U','xi','xi_over_L','log_g4']])+[float(w['coupling']['status']=='AVAILABLE')]
    # raw BASE explicitly already contains all declared C1 and C4 proxy features
    if mode in ('BASE','BASE_C1','BASE_C4'):
        return f
    use=F if mode in ('BASE_29','BASE_SIGN','BASE_PAIR_SIGN') else [mode.split(':',1)[1]] if mode.startswith('FIELD:') else CLS[mode.split('_')[-1]]
    for i,w in enumerate(row['windows']):
        for j,a in enumerate(w['fields']):
            for k in use:
                t=typed(a,k);f+=t
                if mode in ('BASE_SIGN','BASE_PAIR_SIGN') and i>0 and k!='SpectralRegime':
                    pr=typed(row['windows'][i-1]['fields'][j],k)
                    d=t[0]-pr[0];f += [d,np.sign(d),float(np.isfinite(d))]
    if mode=='BASE_PAIR_SIGN':
        import itertools
        signs=[]
        for j in range(3):
            a=row['windows'][0]['fields'][j];b=row['windows'][-1]['fields'][j]
            v={k:np.sign(typed(b,k)[0]-typed(a,k)[0]) for k in F if k!='SpectralRegime'}
            signs.append(v)
            for k,l in itertools.combinations(v,2):
                prod=v[k]*v[l];f += [prod,float(np.isfinite(prod))]
        for j,k in itertools.combinations(range(3),2):
            for nm in signs[j]:
                prod=signs[j][nm]*signs[k][nm]; f += [prod,float(np.isfinite(prod))]
    return f
def model(kind):
    e=Ridge(alpha=10.) if kind=='RIDGE' else ExtraTreesRegressor(n_estimators=64,max_depth=5,min_samples_leaf=3,max_features='sqrt',random_state=100019,n_jobs=1)
    return make_pipeline(SimpleImputer(strategy='median',keep_empty_features=True),StandardScaler(),e)
def target(row,k):
    t=row['target']
    return t[k] if t['target_status'][k]=='AVAILABLE' else None
def physical_simple(row,k):
    return row['windows'][-1]['coupling'][k]
def cellID(row):
    return f"D{row['D']}_L{row['L']}_{row['reg']}"
def grouped_loss(rows,err):
    cells={}
    for r,e in zip(rows,err):
        cells.setdefault(cellID(r),[]).append(float(e))
    return {k:float(np.mean(v)) for k,v in sorted(cells.items())}
def summary_loss(rows,err):
    return float(np.mean(list(grouped_loss(rows,err).values()))) if len(err) else None
def eval_models(dev,sets):
    rs={};pred={}
    for tar in TARGETS:
        train=[r for r in dev if target(r,tar) is not None]
        rs[tar]={'n_dev':len(train),'n_dev_cells':len({cellID(r) for r in train}),'sets':{}}
        pred[tar]={}
        if len(train)<6 or len({cellID(r) for r in train})<4:
            rs[tar]['status']='INSUFFICIENT_DEV'
            continue
        # Freeze fits once on DEV, apply to every pair/condition in CAL/HELD.
        fitted={}
        for mod in MODES:
            a=np.array([vector(r,mod) for r in train])
            for kind in ('RIDGE','ET'):
                fitted[mod+'|'+kind]=model(kind).fit(a,[target(r,tar) for r in train])
        for label,s in sets.items():
            val=[r for r in s if target(r,tar) is not None]
            ids=[f'{cellID(r)}_P{r["pair"]}' for r in val]
            yy=np.array([target(r,tar) for r in val],float)
            rec={'n_total':len(s),'n_available':len(val),'n_cells':len({cellID(r) for r in val}),'ids':ids,
                 'targets':yy.tolist(),'scores':{},'duels':{},'simple':{}}
            rs[tar]['sets'][label]=rec;ps={};pred[tar][label]=ps
            if not len(val):continue
            for mod in MODES:
                b=np.array([vector(r,mod) for r in val])
                for kind in ('RIDGE','ET'):
                    nm=mod+'|'+kind;p=fitted[nm].predict(b);ps[nm]=p.tolist()
                    rec['scores'][nm]=summary_loss(val,abs(p-yy))
            for kind in ['RIDGE','ET']:
                base=np.array(ps['BASE|'+kind]);berr=abs(base-yy)
                assert np.array_equal(base,ps['BASE_C1|'+kind]) and np.array_equal(base,ps['BASE_C4|'+kind])
                # A simple physical estimator must use the same macro support; comparison only where available.
                sx=[physical_simple(r,tar) for r in val]
                ok=np.array([v is not None and math.isfinite(v) for v in sx])
                subset=[v for v,o in zip(val,ok) if o]
                vals=np.array([v for v,o in zip(sx,ok) if o],float);sy=yy[ok]
                rec['simple'][kind]={'n':len(vals),'n_cells':len({cellID(r) for r in subset}),'direct_MAE':summary_loss(subset,abs(vals-sy)),'BASE_MAE_on_simple_support':summary_loss(subset,berr[ok]),'BASE_29_MAE_on_simple_support':summary_loss(subset,abs(np.array(ps['BASE_29|'+kind])[ok]-sy)),'ids':[j for j,o in zip(ids,ok) if o],'direct_values':vals.tolist()}
                for mod in MODES:
                    if mod in ('BASE','BASE_C1','BASE_C4'):continue
                    d=berr-abs(np.array(ps[mod+'|'+kind])-yy)
                    gain=summary_loss(val,d);rel=gain/summary_loss(val,berr) if summary_loss(val,berr)>0 else None
                    pg={}
                    for pair in range(3):
                        sel=np.array([r['pair']==pair for r in val])
                        subset=[r for r,o in zip(val,sel) if o]
                        pg[str(pair)]={'n_cells':len(subset),'gain':summary_loss(subset,d[sel])}
                    gate=bool(label=='HELD' and len(val)>=9 and rec['n_cells']>=3 and rel is not None and rel>=.1 and all(v['n_cells']>=3 and v['gain'] is not None and v['gain']>0 for v in pg.values()))
                    rec['duels'][mod+'|'+kind]={'gain':gain,'relative_gain':rel,'per_pair':pg,'cell_gains':grouped_loss(val,d),'descriptive_gate':gate}
        modes=['BASE_C2','BASE_C3','BASE_C5','BASE_C6','BASE_29','BASE_SIGN','BASE_PAIR_SIGN']+[f'FIELD:{f}' for f in F]
        rs[tar]['gates']={mod:all(rs[tar]['sets'].get('HELD',{}).get('duels',{}).get(mod+'|'+k,{}).get('descriptive_gate',False) for k in ['RIDGE','ET']) for mod in modes}
        rs[tar]['status']='EXPLORATORY_OUTSIDE_TRAIN_LENGTH_SUPPORT'
    return rs,pred
def scale_atlas(data):
    # D/reg/part matched changes in estimator values across sample windows.
    out=[]
    for r in data:
        for j,flux in enumerate(['E','M','S_kmin']):
            for k in F:
                vals=[w['fields'][j][k] for w in r['windows']]
                ts=[typed(w['fields'][j],k) for w in r['windows']]
                delta=[(ts[i+1][0]-ts[i][0]) if k!='SpectralRegime' and all(np.isfinite([ts[i+1][0],ts[i][0]])) else None for i in [0,1]]
                out.append({'D':r['D'],'L':r['L'],'reg':r['reg'],'part':r['part'],'pair':r['pair'],'flux':flux,'field':k,'values':[v['value'] for v in vals],'status':[v['status'] for v in vals],'delta':delta,'delta_signed':[int(np.sign(v)) if v is not None else None for v in delta]})
    return out
def physical_scale_atlas(data):
    index={(r['D'],r['L'],r['reg'],r['pair']):r for r in data}
    out=[]
    for D,ls in SIZE.items():
        for l0,l1 in zip(ls,ls[1:]):
            for reg in REG:
                for pair in range(3):
                    a=index[D,l0,reg,pair]; b=index[D,l1,reg,pair]
                    td={k:target(b,k)-target(a,k) if target(b,k) is not None and target(a,k) is not None else None for k in TARGETS}
                    for j,flux in enumerate(['E','M','S_kmin']):
                        for w,va,vb in zip(WINDOWS,a['windows'],b['windows']):
                            for k in F:
                                fa=va['fields'][j][k];fb=vb['fields'][j][k]
                                tx,ty=typed(va['fields'][j],k),typed(vb['fields'][j],k)
                                delta=ty[0]-tx[0] if k!='SpectralRegime' and all(np.isfinite([tx[0],ty[0]])) else None
                                out.append({'D':D,'L0':l0,'L1':l1,'reg':reg,'pair':pair,'part0':a['part'],'part1':b['part'],'flux':flux,'window':w,'field':k,'value0':fa['value'],'value1':fb['value'],'status0':fa['status'],'status1':fb['status'],'delta':delta,'sign':int(np.sign(delta)) if delta is not None else None,'target_deltas':td,'target_signs':{k:int(np.sign(v)) if v is not None else None for k,v in td.items()}})
    return out
def holdspecial(args):
    D,L,reg,part,pair=args;assert part=='HELD' and reg=='critical' and pair==0
    x,_=trajectory(D,L,reg,part,pair);a=x['M'][:512]
    r={'D':D,'L':L,'qualifications':'MC algorithm clock only','native':{},'acquisition':{},'iaaft':[]}
    for w in WINDOWS:r['native'][str(w)]=battery(a[:w],backend='native',dt=STRIDE[D])
    rng=np.random.default_rng(np.random.SeedSequence([100019,D]))
    gap=a.copy();gap[100]=np.nan
    for label,arrv,d,resol,ordered in [('observed',a,STRIDE[D],None,True),('decimated',a[::2],2*STRIDE[D],None,True),('permuted',rng.permutation(a),None,None,False),('sign_reversed',-a,STRIDE[D],None,True),('quantized',np.round(a/.05)*.05,STRIDE[D],.05,True),('gap',gap,STRIDE[D],None,True)]:
        r['acquisition'][label]={'n':len(arrv),'dt':d,'fields':battery(arrv,dt=d,resolution=resol,ordered=ordered)}
    assert all(f['status']=='REFUSED_PREFLIGHT' for f in r['acquisition']['gap']['fields'].values())
    target_amp=np.abs(np.fft.rfft(a))[1:];den=np.linalg.norm(target_amp)
    for i in range(19):
        b=m.f3_iaaft_surrogate(a,rng,max_iter=25)
        e=float(np.linalg.norm(np.abs(np.fft.rfft(b))[1:]-target_amp)/den) if den>0 else None
        ok=np.array_equal(np.sort(a),np.sort(b)) and e is not None and e<=.1
        r['iaaft'].append({'id':i,'cdf_exact':bool(np.array_equal(np.sort(a),np.sort(b))),'relative_spectral_error':e,'status':'QUALIFIED_NUMERIC_SURROGATE_ONLY' if ok else 'REFUSED_SUPPORT','fields':battery(b,dt=STRIDE[D]) if ok else None})
    return clean(r)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=['preheld','dev','cal','held','replay']);ap.add_argument('--workers',type=int,default=2);ns=ap.parse_args();phase=ns.phase
    def parallel(fn,args):
        with concurrent.futures.ProcessPoolExecutor(max_workers=ns.workers) as e:
            result=[]
            for val in e.map(fn,args):
                result.append(val)
                print(phase,fn.__name__,len(result),flush=True)
        return result
    if phase in ('preheld','dev','cal'):
        for part in (['DEV','CAL'] if phase=='preheld' else [phase.upper()]):
            write(P/(part+'.json'),parallel(measure,sum((rows(part,pair) for pair in range(3)),[])))
        return
    replay='_REPLAY' if phase=='replay' else ''
    held=parallel(measure,sum((rows('HELD',pair) for pair in range(3)),[]));write(P/('HELD'+replay+'.json'),held)
    spc=parallel(holdspecial,[v for v in rows('HELD',0) if v[2]=='critical'])
    write(P/('SPECIAL'+replay+'.json'),spc)
    dev=load(P/'DEV.json');cal=load(P/'CAL.json')
    rs,pred=eval_models(dev,{'CAL':cal,'HELD':held})
    write(P/('RESULTS'+replay+'.json'),rs)
    write(P/('PRED'+replay+'.json'),pred)
    write(P/('ATLAS'+replay+'.json'),scale_atlas(dev+cal+held))
    write(P/('PHYSICAL_SCALE_ATLAS'+replay+'.json'),physical_scale_atlas(dev+cal+held))
if __name__=='__main__':main()
