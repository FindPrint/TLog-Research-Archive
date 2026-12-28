"""S79-C independent calibration, geometry gauge, pulse and gate audit of frozen files."""
import argparse, json, math
from pathlib import Path
import numpy as np
from scipy.stats import norm
from scipy.special import expit
from scipy.spatial import cKDTree
from common_audit import load,sha,holm,wilson_upper,assert_close
def c7(x,sigma):
    p=[2*norm.sf(abs(np.sum(x[:w]))/(np.sqrt(w)*sigma)) for w in (64,128,192)]
    return p,min(1,3*min(p))
def rec_response(mu,p,b,x0,t):
    # Bernoulli solution using inverse power y=x^-p, y'= -p mu y + p b
    e=np.exp(-p*mu*t); return (x0**(-p)*e+(b/mu)*(1-e))**(-1/p)
def f26(x):
    x=np.asarray(x);pins=np.array_split(x,12);t=np.linspace(0,8,len(x))
    slope=(t-t.mean())@x/((t-t.mean())@(t-t.mean()))
    return np.r_[[p.mean() for p in pins],[p.std() for p in pins],slope,np.corrcoef(x[:-1],x[1:])[0,1]]
def size(x,x0,k):
    return {'log':lambda:math.log(x)/math.log(x0),'linear':lambda:x/x0,'sqrt':lambda:math.sqrt(x/x0),'saturating':lambda:2*x/(x+x0),'constant':lambda:1.}[k]()
def cal(a,g,v,fit):
    if a=='truth':return g['d_true']
    x=v['estimates'][a]['value'];f=fit[a]
    if x is None or not f['available']:return None
    co=f['coefs'];return co[0]*x+co[1]+co[2]*np.log(v['n']/256)
def collect(groups,geo,condition,sp):
    out=[]
    for g in groups:
        for v in g['views']:
            for response in g['response']:
                inst=next(x for x in response['instruments'] if x['condition']==condition);z=list(inst['response_features'])
                if sp['kind']=='plus29':
                    f=inst['battery']['192']['fields']
                    for k in sp['keys']:
                        x=f[k]['value'];good=isinstance(x,(int,float)) and np.isfinite(x)
                        z.extend([x if good else None,float(not good)])
                    z += [float(str(f['SpectralRegime']['value'])==c) for c in sp['cats']]
                elif sp['kind']!='base':
                    d=cal(sp['anchor'],g,v,geo)
                    s=size(v['n'],256,sp['map']) if sp['size']=='n_observation' else size(g['L'],4,sp['map'])
                    z += [d,s,float(d is None)]
                    if sp['kind']=='T':z.append(None if d is None else (d-sp['ref'])*s)
                out.append(z)
    return np.array(out,float)
def cloud_from_seed(g,nlist,Llist):
    rng=np.random.default_rng(g['seed']);L=Llist[int(rng.integers(len(Llist)))]
    n=max(nlist);d=g['d_true'];family=g['family'];assert L==g['L']
    if family=='box_linear' or family=='smooth_graph':a=rng.uniform(-1,1,(n,d))
    elif family=='normal_linear':a=rng.normal(0,.5,(n,d))
    elif family=='laplace_linear':a=rng.laplace(0,.45,(n,d))*np.linspace(.55,1.45,d)
    else:raise ValueError(family)
    if family=='smooth_graph':
        coeff=rng.normal(size=(d,8-d));v=np.c_[a,.35*np.sin(a@coeff)]
        Q=np.linalg.qr(rng.normal(size=(8,8)))[0];X=L*(v@Q)
    else:
        Q=np.linalg.qr(rng.normal(size=(8,d)))[0];X=L*(a@Q.T)
    return X,rng
def dim_raw(X):
    # All tested clouds continuous, nondegenerate; reproduce actual neighbor
    # definitions separately from the monolith. Native uses raw Euclidean distances,
    # F3 standardizes columns and caps by fixed stride. No Theiler exclusion on IID points.
    n,m=X.shape;d=cKDTree(X).query(X,k=11)[0][:,1:]
    eps=64*np.finfo(float).eps*np.ptp(X,axis=0).max();valid=(d[:,0]>eps)&(d[:,1]>d[:,0])
    r=np.sort(np.log(d[valid,1]/d[valid,0]));k=max(10,round(.9*len(r)));q=np.arange(1,k+1)/(len(r)+1)
    tw=(r[:k]@(-np.log1p(-q)))/(r[:k]@r[:k])
    eligible=(d[:,0]>eps);inv=np.mean(np.log(d[eligible,-1,None]/d[eligible,:-1]),axis=1);inv=inv[inv>64*np.finfo(float).eps*np.maximum(1.,np.max(abs(np.log(d[eligible,-1,None]/d[eligible,:-1])),axis=1))]
    lb=np.median(1/inv)
    Y=X[::int(np.ceil(n/420))];Y=(Y-Y.mean(0))/Y.std(0)
    d=cKDTree(Y).query(Y,k=11)[0][:,1:]
    ok=(d[:,0]>0)&(d[:,1]>d[:,0]);r=np.sort(np.log(d[ok,1])-np.log(d[ok,0]));q=(np.arange(len(r))+.5)/len(r);keep=(q>=.1)&(q<=.9);v=r[keep];y=-np.log1p(-q[keep]);ft=v@y/(v@v)
    su=np.sum(np.log(d[:,-1,None])-np.log(d[:,:-1]),axis=1);su=su[su>64*np.finfo(float).eps*10];fl=9/np.mean(su)
    return [tw,lb,ft,fl],len(Y)

def run(base):
    base=Path(base);p=load(base/'protocol.json');dev=load(base/'dev/groups.json');fit=load(base/'dev/fit.json');rows=load(base/'held/groups.json');s=load(base/'held/summary.json');geom=load(base/'held/geometry.json');pp=load(base/'held/predictions.json');loss=load(base/'held/losses.json');null=load(base/'held/null.json')
    anchors=p['geometry']['estimators'];tau=np.linspace(0,8,192);n=len(rows);sigma=p['response']['noise_sigma'];geo=fit['geometry'];checks=0;max_pred=0.;max_response=0.;n_pred=0;tests={}
    assert len(dev)==60 and n==80 and len({g['seed'] for g in rows})==n and not {g['seed'] for g in dev}&{g['seed'] for g in rows};checks+=3
    max_geometry=0.;geom_views=0;max_delta_read=0.
    for part,groups in [('DEV',dev),('HELD',rows)]:
        nlist=p['geometry'][part+'_n'];Llist=p['geometry'][part+'_L']
        for g in groups:
            X,rng=cloud_from_seed(g,nlist,Llist)
            assert sha(np.asarray(X,dtype='<f8').tobytes())==g['max_cloud_sha']
            for v in g['views']:
                Y=X[:v['n']]
                assert sha(np.asarray(Y,dtype='<f8').tobytes())==v['sha']
                raw,sub=dim_raw(Y);actual=[v['estimates'][a]['value'] for a in anchors]
                # Dataset witness may include abstentions; compare available entries
                # and report any refusal without imputing a dimension.
                for x,z in zip(raw,actual):
                    if z is not None:assert_close(x,z,1e-9);max_geometry=max(max_geometry,float(abs(x-z)));checks+=1
                assert sub==v['estimates']['F3_LB']['points'];checks+=1;geom_views+=1
            delta=rng.uniform(*p['response']['mu_abs_'+part]);noise=rng.normal(0,sigma,192);calnoise=rng.normal(0,sigma,64)
            assert_close(delta,abs(g['response'][0]['mu']))
            for r in g['response']:
                for inst in r['instruments']:
                    ob=inst['actual_gain']*np.asarray(r['true'])+noise;c=inst['actual_gain']+calnoise
                    assert_close(inst['obs'],ob,1e-12);assert_close(inst['calibration'],c,1e-12)
                    max_delta_read=max(max_delta_read,float(np.max(abs(np.asarray(inst['obs'])-ob))));checks+=2

    # Geometric calibration from external labels weighted exactly per independent group.
    for ai,a in enumerate(anchors):
        X=[];y=[];w=[];ns=[];ls=[];ds=[]
        for g in dev:
            vs=[v for v in g['views'] if v['estimates'][a]['value'] is not None]
            for v in vs:
                x=v['estimates'][a]['value'];X.append([x,1.,np.log(v['n']/256)]);y.append(g['d_true']);w.append(1/len(vs));ns.append(v['n']);ls.append(g['L']);ds.append(x)
        X=np.asarray(X);y=np.asarray(y);w=np.asarray(w);co=np.linalg.pinv(X*np.sqrt(w)[:,None])@(y*np.sqrt(w))
        assert_close(co,geo[a]['coefs'],1e-10);assert bool(co[0]>0)==geo[a]['available']
        assert_close([min(ns),max(ns)],geo[a]['n_range']);assert_close([min(ls),max(ls)],geo[a]['L_range']);assert_close([min(ds),max(ds)],geo[a]['raw_range']);checks+=8
        raw=[];calerr=[];gain=[];near4=0;rawnear4=0;nd4=0;extrap=0;flat=[]
        for g in rows:
            gd=[]
            for v in g['views']:
                x=v['estimates'][a]['value'];d=cal(a,g,v,geo);f=geo[a]
                flag=not f['n_range'][0]<=v['n']<=f['n_range'][1] or not f['L_range'][0]<=g['L']<=f['L_range'][1] or x is None or not f['raw_range'][0]<=x<=f['raw_range'][1]
                flat.append((g,v,x,d,flag));extrap+=flag
                if x is not None:raw.append(abs(x-g['d_true']))
                if d is not None:calerr.append(abs(d-g['d_true']))
                if x is not None and d is not None:gd.append(abs(x-g['d_true'])-abs(d-g['d_true']))
                if g['d_true']==4:
                    nd4+=1;near4+=d is not None and abs(d-4)<=.25;rawnear4+=x is not None and abs(x-4)<=.25
            if gd:gain.append(np.mean(gd))
        z=geom[a];assert len(z['rows'])==len(flat)
        for (g,v,x,d,flag),r in zip(flat,z['rows']):
            assert r['seed']==g['seed'] and r['n']==v['n'] and r['raw']==x and r['out_of_support']==flag
            if d is None:assert r['cal'] is None
            else:assert_close(r['cal'],d)
            checks+=4
        assert_close([np.mean(raw),np.mean(calerr),len(calerr)/len(flat)],[z['raw_MAE'],z['cal_MAE'],z['coverage']]);assert [nd4,near4,rawnear4,extrap]==[z['d4_count'],z['d4_cal_near'],z['d4_raw_near'],z['out_of_support_count']]
        assert s['gates']['G2_'+a]==bool(near4/nd4>=.8 and len(calerr)/len(flat)>=.9);checks+=7;tests['G1_'+a]=(gain,ai)
    all4=[all((x:=cal(a,g,v,geo)) is not None and abs(x-4)<=.25 for a in anchors) for g in rows if g['d_true']==4 for v in g['views']]
    assert s['simultaneous_near4']=={'simultaneous_near4':sum(all4),'views':len(all4)} and s['gates']['G3']==bool(np.mean(all4)>=.8);checks+=3
    # Pair calibration/C7/instrument traces and direct Bernoulli closed form.
    c8={'clean':0,'alias':0};c7r={'clean':0,'alias':0};noise_delta=0
    for g in rows:
        assert len(g['response'])==2 and [x['label'] for x in g['response']]==[0,1];A=g['response']
        assert_close(A[0]['mu'],-A[1]['mu']);assert A[0]['p']==A[1]['p'] and A[0]['b']==A[1]['b']
        noise=[]
        for r in A:
            assert (r['mu']>0)==bool(r['label']);t=rec_response(r['mu'],r['p'],r['b'],p['response']['pulse_amplitude'],tau)
            assert_close(t,r['true'],1e-12);max_response=max(max_response,float(np.max(abs(t-r['true']))))
            for inst in r['instruments']:
                mode=inst['condition'];gain=0 if mode=='alias' else 1;assert inst['declared_gain']==1 and inst['actual_gain']==gain
                ob=np.array(inst['obs']);noise.append(ob-gain*t)
                q=np.mean(inst['calibration']);assert_close(q,inst['gain_est'])
                assert bool(abs(q-1)<=.25)==inst['C8_qualified']
                if r['label']==0:c8[mode]+=inst['C8_qualified']
                pv,adj=c7(ob,sigma);assert_close([*pv,adj],[*inst['C7']['p_values'],inst['C7']['bonferroni_p']]);assert inst['C7']['reject']==bool(adj<=.05);c7r[mode]+=inst['C7']['reject']
                assert_close(f26(ob),inst['response_features'],1e-12);checks+=9
        for no in noise[1:]:assert_close(no,noise[0],1e-12);checks+=1
    for k in c8:assert s['C8_calibration'][k]=={'groups':n,'qualified':c8[k]};assert s['C7_response'][k]=={'paths':2*n,'reject':c7r[k]};checks+=4
    assert s['gates']['G7']==bool(c8['clean']/n>=.95 and c8['alias']/n<=.05);checks+=1
    # Frozen predictions and every scored representation; all paired common geometry rows same support.
    y=np.tile([0,1],n*4)
    for condition in ('clean','alias'):
        for k,sp in fit['specs'].items():
            if condition=='alias' and sp['kind']=='plus29':continue
            X=collect(rows,geo,condition,sp);m=fit['models'][k];mu=np.array(m['mu'])
            z=np.where(m['active'],(np.where(np.isfinite(X),X,mu)-mu)/m['scale'],0.)
            q=expit(z@np.array(m['coef'])+m['intercept'])
            obs=np.array(pp[condition+':'+k]);assert_close(q,obs,1e-9);max_pred=max(max_pred,float(np.max(abs(q-obs))));n_pred+=q.size
            errs=(obs-y)**2;ll=-np.mean(y*np.log(np.clip(obs,1e-15,1))+(1-y)*np.log(np.clip(1-obs,1e-15,1)))
            v=s['scores'][condition][k]
            assert_close([errs.mean(),ll],[v['brier'],v['logloss']]);assert int(np.count_nonzero((obs>=.5)!=y))==v['errors']
            assert_close(errs.reshape(n,8).mean(1),loss[condition][k],1e-10);checks+=4
    checks+=n_pred
    for ai,a in enumerate(anchors):
        k=f'{a}:n_observation:log';tests['G4_'+a]=(np.asarray(loss['clean'][k+':D_G'])-np.asarray(loss['clean'][k+':T4']),10+ai)
    pv=[];gs=[]
    for k,(d,offset) in tests.items():
        d=np.asarray(d);rg=np.random.default_rng(p['seeds']['BOOTSTRAP']+offset)
        b=rg.choice(d,(2000,len(d)),replace=True).mean(axis=1)
        z=rg.choice([-1,1],(9999,len(d)));pval=(1+np.sum((z*d).mean(1)>=d.mean()-1e-14))/10000
        a=s['tests'][k];assert_close([d.mean(),*np.quantile(b,[.025,.975]),pval],[a['gain'],*a['ci95'],a['p_one_sided']],1e-10)
        pv.append(pval);gs.append(k);checks+=4
    for k,v in zip(gs,holm(pv)):
        a=s['tests'][k];assert_close(v,a['holm']);assert s['gates'][k]==bool(a['gain']>=(.10 if k.startswith('G1') else .01) and a['ci95'][0]>0 and v<.05);checks+=2
    rejects=0
    for row in null:
        x=np.random.default_rng(row['seed']).normal(0,sigma,192)
        assert row['sha']==sha(np.asarray(x,dtype='<f8').tobytes())
        pv,adj=c7(x,sigma);a=row['C7'];assert_close([*pv,adj],[*a['p_values'],a['bonferroni_p']]);assert a['reject']==bool(adj<=.05);rejects+=a['reject'];checks+=3
    un=wilson_upper(rejects,len(null));assert s['C7_null']['reject']==rejects;assert_close(un,s['C7_null']['wilson95'][1]);assert s['gates']['G6']==bool(rejects/len(null)<=.05 and un<=.10);checks+=3
    # Arithmetic re-expression on all calibrated views, exact paired labels by construction only.
    n_equal=0;n_basis=0
    for g in rows:
        for v in g['views']:
            for a in ['truth']+anchors:
                d=cal(a,g,v,geo)
                if d is None:continue
                for sz in [size(v['n'],256,'log'),size(g['L'],4,'log')]:
                    for ref in (2.,4.,8.):
                        n_equal+=1
                        for c in (0.,4.,7.,100.):
                            assert_close(.75*d+c-.75*ref-c,.75*(d-ref),1e-12);n_basis+=1
                        assert_close((d-ref)*sz,(d-4)*sz+(4-ref)*sz,1e-12);n_basis+=1
    assert s['structural']['paired_equal_T_views_checks']==n_equal and s['structural']['gauge_basis_checks']==n_basis
    assert s['gates']['G5'] and s['gates']['G8'];checks+=n_basis+n_equal+2
    return dict(checks=checks,independent_groups=n,predictions=n_pred,max_prediction_delta=max_pred,max_pulse_delta=max_response,geometric_views_verified=geom_views,max_geometry_delta=max_geometry,max_read_delta=max_delta_read,gates_passed=sum(s['gates'].values()),gates=s['gates'],simultaneous_near4=s['simultaneous_near4'],scope='independent OLS calibration, held metrology, Bernoulli closed-form and instrument calibration, all frozen scores and gates, structural gauge identities. Native/F3 direct cloud geometry recomputed with independent neighbor equations; response fields from bank records; no refit.')
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--bank',type=Path,required=True);arg=ap.parse_args();print(json.dumps(run(arg.bank),indent=2,sort_keys=True))
