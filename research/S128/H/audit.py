"""Independent signatures, exact marginals, support/rank and selected primitive arithmetic."""
import argparse,json,hashlib,zipfile,csv,io,re,math
from pathlib import Path
from collections import defaultdict,Counter
import numpy as np
def main(src,archive,out):
 d=json.loads((src/'results.json').read_text());rr=json.loads((src/'rows.json').read_text());ss=json.loads((src/'sources.json').read_text());sp=json.loads((src/'spatial.json').read_text());inp=json.loads((src/'spatial_inputs.json').read_text())
 c=0
 def ck(x):
    nonlocal c
    assert bool(x);c+=1
 def near(a,b):return math.isclose(a,b,rel_tol=2e-10,abs_tol=1e-11)
 sources={(x['g'],x['n'],x['cadence'],x['name']):x for x in ss};ck(len(sources)==192)
 for k,r in sources.items():
    base=r['name'].replace('_perm','').replace('_iaaft','');a=np.asarray(r['values']);b=np.asarray(sources[(*k[:3],base)]['values'])
    ck(len(a)==r['n']);ck(np.array_equal(np.sort(a),np.sort(b))==r['marginal_exact'])
    err=np.linalg.norm(abs(np.fft.rfft(a))-abs(np.fft.rfft(b)))/np.linalg.norm(abs(np.fft.rfft(b)));ck(near(err,r['spectral_error']))
    if r['name'].endswith(('_perm','_iaaft')):ck(r['marginal_exact'])
 group=defaultdict(list);seen=set()
 for r in rr:
    k=tuple(r[x] for x in ['g','name','n','cadence','m','tau','backend','wtype']);ck(k not in seen);seen.add(k)
    ck(r['nvectors']==r['n']-(r['actual_m']-1)*r['actual_tau'])
    ck(r['actual_m']==r['m'] and r['actual_tau']==r['tau'])
    ck(r['k']==min(10,max(4,r['nvectors']//10)))
    if r['backend']=='f3':
     ck(r['stride']==max(1,math.ceil(r['nvectors']/420)));ck(r['points']==math.ceil(r['nvectors']/r['stride']))
     ck(r['w']==(min(6,r['tau']) if r['wtype']=='base' else (r['m']-1)*r['tau']))
    group[':'.join(str(v) for v in k[1:])].append(r)
 def aggregate(rows,summary):
   for k,v in summary.items():
    x=rows[k]
    for f,row in v.items():
      vals=[r[f] for r in x if r[f] is not None]
      ck(row['available']==len(vals));ck(row['n']==len(x));ck(row['median'] is None if not vals else near(row['median'],np.median(vals)))
      ck(row['above4']==sum(z>4 for z in vals));ck(row['near6_7']==sum(6.2<=z<=7.2 for z in vals));ck(row['above_ambient']==sum(r[f] is not None and r[f]>r.get('actual_m',r.get('ambient')) for r in x))
 aggregate(group,d['summaries'])
 g=defaultdict(list)
 for r in sp:g[f"{r['D']}:{r['n']}:{r['backend']}"].append(r)
 aggregate(g,d['spatial_summary'])
 for r in inp:
    a=np.asarray(r['cloud']);ck(np.linalg.matrix_rank(a)==r['D']);ck(a.shape==(512,8))
 # Independent primitive arithmetic on random matched cloud subset. Reconstruct column standardized metric directly.
 tests=0
 for r in rr:
    if r['g'] not in (0,1) or r['name'] not in ['white','AR'] or r['n']!=512 or r['cadence']!=1 or r['tau']!=1 or r['wtype']!='base':continue
    a=np.asarray(sources[r['g'],r['n'],r['cadence'],r['name']]['values']);z=(a-a.mean())/a.std()
    c0=z[np.arange(r['nvectors'])[:,None]+np.arange(r['actual_m'])[None,:]*r['actual_tau']]
    c0=c0[::r['stride']];c0=(c0-c0.mean(0))/c0.std(0)
    D=np.sqrt(np.sum((c0[:,None,:]-c0[None,:,:])**2,axis=2));ix=np.arange(len(D));D[abs(ix[:,None]-ix[None,:])*r['stride']<=r['w']]=np.inf
    ds=np.sort(D,axis=1);r2=ds[:,:2];ok=np.isfinite(r2).all(1)&(r2[:,0]>0)&(r2[:,1]>r2[:,0]);v=np.sort(np.log(r2[ok,1]/r2[ok,0]));rank=(np.arange(len(v))+.5)/len(v);keep=(rank>=.1)&(rank<=.9)
    est=float(np.dot(v[keep],-np.log1p(-rank[keep]))/np.dot(v[keep],v[keep]));ck(near(est,r['TwoNN']))
    dd=ds[:,:r['k']];ok=np.isfinite(dd).all(1)&(dd[:,0]>0);logs=np.log(dd[ok,-1,None]/dd[ok,:-1]).sum(1);logs=logs[logs>64*np.finfo(float).eps*r['k']]
    ck(near((r['k']-1)/logs.mean(),r['LevinaBickel']));tests+=2
 for b in d['battery']:
    for f,v in b['fields'].items():
       ck(v['m']<= (6 if f=='TwoNN' else 8));ck(v['bound']['physical_qualification']=='NOT_ESTABLISHED');ck(not v['bound']['value_clipped'])
       if v['value'] is not None:ck(v['bound']['numerical_bound_conflict']==(v['value']>v['m']))
       if b['backend']=='f3':ck(v['primitive_match']);ck(v['m']<=b['m_requested'])
 # Historical synthetic archive verify hash, selected raw chain hashes, source and matched controls regenerated.
 h=json.loads((src/'s99_results.json').read_text());hr=json.loads((src/'s99_rows.json').read_text())
 ck(hashlib.sha256(archive.read_bytes()).hexdigest()==h['archive_sha256'])
 with zipfile.ZipFile(archive) as z:
   ck(z.testzip() is None);mf={v.split()[1]:v.split()[0] for v in z.read('MANIFEST.sha256').decode().splitlines()}
   files=sorted(n for n in z.namelist() if n.startswith('raw/') and '_critical_' in n and n.endswith('.csv'));ck(len(files)==64)
   source={}
   for i,name in enumerate(files):
    b=z.read(name);ck(hashlib.sha256(b).hexdigest()==mf[name]);r=list(csv.DictReader(io.StringIO(b.decode())))
    m=np.asarray([float(x['M']) for x in r]);ck(len(m)==1024);rng=np.random.default_rng(12809900+i)
    source[name]={'M':m,'perm':rng.permutation(m),'white':rng.normal(size=len(m))}
   hg=defaultdict(list)
   for r in hr:
    x=source[r['file']][r['type']];m=source[r['file']]['M']
    ck(near(r['mean'],x.mean()));ck(near(r['lag1'],np.corrcoef(x[1:],x[:-1])[0,1]));ck(r['marginal_exact']==np.array_equal(np.sort(x),np.sort(m)))
    if r['type']=='M' and r['target']==8:ck(all(r['negation_agreement_'+f] for f in ('TwoNN','LevinaBickel')))
    hg[f'{r["D"]}:{r["L"]}:{r["type"]}:{r["target"]}:{r["backend"]}'].append(r)
    hg[f'{r["D"]}:all:{r["type"]}:{r["target"]}:{r["backend"]}'].append(r)
   for k,q in h['summaries'].items():
    for f,v in q.items():
       a=[r[f] for r in hg[k] if r[f] is not None];ck(v['available']==len(a));ck(v['n']==len(hg[k]));ck(v['median'] is None if not a else near(v['median'],np.median(a)));ck(v['above4']==sum(x>4 for x in a));ck(v['near6_7']==sum(6.2<=x<=7.2 for x in a))
 ck(len(hr)==768)
 out.write_text(json.dumps(dict(assertions=c,primitive_crosschecks=tests,primary_rows=len(rr),spatial_rows=len(sp),historical_rows=len(hr),scope='independent synthetic source/metric/count audit; no universal physical claim'),sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('src',type=Path);p.add_argument('archive',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.src,a.archive,a.out)
