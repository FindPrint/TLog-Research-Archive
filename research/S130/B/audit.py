"""S130-B exported ledger independent re-audit (no monolith import or classifier refit)."""
import argparse,hashlib,json,math
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.signal import lfilter
from scipy.linalg import solve_discrete_lyapunov
N=0;DIRS=['DOWN','SAME','UP'];STATES=['PRE']+DIRS;VIEWS=['RAW','RED','COR'];SCALES=[64,128]
def ck(v):
    global N;assert v;N+=1
def h(x):return hashlib.sha256(x.tobytes()).hexdigest()
def finite(v):return isinstance(v,(int,float)) and math.isfinite(v)
def near(a,b):return math.isclose(float(a),float(b),abs_tol=1e-12,rel_tol=1e-11)
def sg(a,b):
    if isinstance(a,str) and isinstance(b,str):return 'CATEGORY_SAME' if a==b else 'CATEGORY_CHANGED'
    if not finite(a) or not finite(b):return 'UNAVAILABLE'
    t=32*math.ulp(max(abs(a),abs(b)));return 'UP' if b-a>t else 'DOWN' if b-a< -t else 'UNRESOLVED'
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    load=lambda f:json.loads((a.evidence/f).read_text())
    rows=load('measurements.json');led=load('pairs.json');mod=load('predictions.json');res=load('results.json');reg=load('registry.json')
    ck(len(rows)==28);ck(len(led)==700);ck(len(reg)==29);ck(Counter(reg.values())=={'C2':7,'C3':5,'C5':6,'C6':11})
    fields=0;raw=0;cov=0;deps=Counter();overshoot=Counter();refused=Counter();probe=0
    for g,row in enumerate(rows):
        rng=np.random.default_rng(13002000+g);new=g>=23
        r0=(.70 if not g%2 else .86) if new else (.76 if not g%2 else .82);w=(.25 if not g%2 else 1.10) if new else (.47 if not g%2 else .73)
        sd=.95 if new else .55;delta=.05 if new else .025
        ck(row['g']==g and row['r0']==r0 and row['w']==w and row['sd']==sd and row['delta']==delta)
        zz=[rng.normal(size=768),rng.normal(size=768)]
        ue=[(lfilter([sd*np.sqrt(1-.93**2)],[1,-.93],rng.normal(size=768))[512:],rng.uniform(-delta,delta,(3,256))) for _ in range(2)]
        allraw={}
        for st,rr in zip(STATES,[r0,r0-.08,r0,r0+.08]):
            k=0 if st=='PRE' else 1;u,e=ue[k]
            a1=2*rr*np.cos(w);b=-rr*rr;g1=a1/(1-b);g2=a1*g1+b;var=1-a1*g1-b*g2
            sol=solve_discrete_lyapunov(np.array([[a1,b],[1.,0.]]),np.diag([var,0.]))
            ck(near(sol[0,0],1));cov+=1
            roots=np.roots([1,-a1,-b]);ck(near(max(abs(roots)),rr))
            q=lfilter([np.sqrt(var)],[1,-a1,-b],zz[k])[512:]
            # Independent recurrence computation: agreement up to floating error.
            rrseq=[];x0=0.;x1=0.
            for v in zz[k]:
                x=a1*x1+b*x0+np.sqrt(var)*v;rrseq.append(x);x0,x1=x1,x
            ck(np.allclose(q,np.array(rrseq)[512:],atol=1e-12,rtol=1e-12))
            raw1=q+u+e[0];red=q+u+e[1];mark=u+e[2];cor=raw1-mark;allraw[st]=raw1
            r=row['states'][st]
            ck(r['x_sha']==h(q));ck(r['marker_sha']==h(mark));ck(r['r']==rr);ck(near(r['tau'],-1/np.log(rr)));ck(near(r['innovation_var'],var));ck(near(r['cor_bound'],max(abs(cor-q))));ck(max(abs(cor-q))<=2*delta+16*np.finfo(float).eps)
            for view,x in zip(VIEWS,[raw1,red,cor]):
                for n in SCALES:
                    rec=r['views'][view][str(n)];ck(rec['sha']==h(x[:n]));ck(rec['n']==n);raw+=1
            pr=np.zeros(32);pr[0]=1;pr[1]=a1
            for j in range(2,32):pr[j]=a1*pr[j-1]+b*pr[j-2]
            pr+=rng.uniform(-delta,delta,size=32);ck(row['probes'][st]['sha']==h(pr));probe+=1
            X=np.column_stack((pr[1:-1],pr[:-2],np.ones(30)));bb=np.linalg.lstsq(X,pr[2:],rcond=None)[0]
            ck(near(row['probes'][st]['ar'][0],max(abs(np.roots([1,-bb[0],-bb[1]])))))
        rawp=allraw['PRE'];stress={'GAIN':3*rawp[:128],'OFFSET':rawp[:128]+7,'POLARITY':-rawp[:128],'CADENCE':rawp[::2],'PERM':rawp[:128][rng.permutation(128)],'CONSTANT':np.ones(128),'GAP':rawp[:128].copy()};stress['GAP'][64]=np.nan
        ck(np.array_equal(np.sort(stress['PERM']),np.sort(rawp[:128])))
        for k,x in stress.items():ck(row['stress'][k]['sha']==h(x));raw+=1
        batteries=[(st+'_'+v+'_'+str(n),row['states'][st]['views'][v][str(n)]) for st in STATES for v in VIEWS for n in SCALES]+list(row['stress'].items())
        for view,b in batteries:
            ck(set(b['fields'])==set(reg))
            if view in ('CONSTANT','GAP'):ck(b['status']=='REFUSED_PREFLIGHT')
            for k,v in b['fields'].items():
                fields+=1;val=v['value'];ck(val is None or finite(val) or isinstance(val,str))
                ck(v['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY','NON_ESTIMABLE','REFUSED_PREFLIGHT'))
                if view in ('CONSTANT','GAP'):ck(val is None and v['status']=='REFUSED_PREFLIGHT');refused[view]+=1
                if view=='PERM':ck(v['temporal_qualification']=='NOT_QUALIFIED_UNORDERED_ROWS')
                if k in ('TwoNN','LevinaBickel') and finite(val):
                    ck(v['known_support']['m']==6 and v['known_support']['tau']==1 and v['known_support']['vectors']==b['n']-5)
                    if val>6:overshoot[k]+=1
            f={k:v['value'] for k,v in b['fields'].items()}
            if finite(f['DFA_Dim']):ck(near(f['Hurst'],2-f['DFA_Dim']));deps['Hurst_DFA']+=1
            if finite(f['SpectralBeta']):ck(near(f['SpectralDimensionBruteInfo'],(5-f['SpectralBeta'])/2));deps['Beta_Brute']+=1
            if finite(f['SpectralDimension']):ck(near(f['SpectralDimension'],f['SpectralDimensionBruteInfo']));deps['Spectral_qualified']+=1
    for p in led:
        row=rows[p['g']]
        if p['contrast']=='PRE_POST':
            a1=row['states']['PRE']['views'][p['view']][str(p['n'])]['fields'];b1=row['states'][p['state']]['views'][p['view']][str(p['n'])]['fields']
        else:a1=row['states']['PRE']['views']['RAW']['128']['fields'];b1=row['stress'][p['view']]['fields']
        ck(set(p['fields'])==set(reg))
        for k,v in p['fields'].items():ck(v['a']==a1[k]['value']);ck(v['b']==b1[k]['value']);ck(v['sign']==sg(v['a'],v['b']))
    for key,rec in res['responses'].items():
        t,s,st,v,n=key.split('|');pp=[p for p in led if (p['contrast'],p['split'],p['state'],p['view'],p['n'])==(t,s,st,v,int(n))]
        for k,x in rec.items():ck(Counter(x)==Counter(p['fields'][k]['sign'] for p in pp))
        ck(res['opposite_pairs'][key]==sum(sum(v['sign']=='UP' for v in p['fields'].values())*sum(v['sign']=='DOWN' for v in p['fields'].values()) for p in pp))
    for key,r in res['nulls'].items():
        ns,k=key.split('|');n=int(ns);cal=[p['fields'][k] for p in led if p['contrast']=='PRE_POST' and p['split']=='CAL' and p['state']=='SAME' and p['view']=='COR' and p['n']==n]
        num=[abs(v['b']-v['a']) for v in cal if finite(v['a']) and finite(v['b'])];cats=[(v['a'],v['b']) for v in cal if isinstance(v['a'],str) and isinstance(v['b'],str)]
        ck(r['cal_n']==len(num));ck(r['cal_cat']==len(cats));ck(r['limit']==(max(num) if len(num)==8 else None));ck(r['cats']==([list(x) for x in sorted(set(cats))] if len(cats)==8 else []))
        for t,hrec in r['held'].items():
            ss,st=t.rsplit('_',1);q=[p['fields'][k] for p in led if p['contrast']=='PRE_POST' and p['split']==ss and p['state']==st and p['view']=='COR' and p['n']==n]
            v=[abs(x['b']-x['a']) for x in q if finite(x['a']) and finite(x['b'])];c=[(x['a'],x['b']) for x in q if isinstance(x['a'],str) and isinstance(x['b'],str)]
            ck(hrec['num']==len(v));ck(hrec['cat']==len(c));ck(hrec['unavailable']==len(q)-len(v)-len(c));ck(hrec['exceed']==(sum(x>max(num) for x in v) if len(num)==8 else None));ck(hrec['cat_exceed']==(sum(x not in cats for x in c) if len(cats)==8 else None))
    y=np.tile(np.arange(3),28);ck(len(mod)==108)
    for k,m in mod.items():
        p=np.array(m['p']);ck(p.shape==(84,3));ck(np.allclose(p.sum(1),1));ck(np.all(p>=0));br=((p-np.eye(3)[y])**2).mean(1);ck(np.allclose(br,m['loss'],atol=1e-15,rtol=0))
        for s,score in m['scores'].items():
            ix=[i for i in range(84) if rows[i//3]['split']==s or s=='HELD' and rows[i//3]['split'].startswith('HELD')]
            ck(score['n']==len(ix));ck(near(score['Brier'],br[ix].mean()));ck(near(score['accuracy'],(p[ix].argmax(1)==y[ix]).mean()))
    boots=np.random.default_rng(13002999).integers(0,10,(4000,10))
    for k,r in res['bootstrap'].items():
        gain=(np.array(mod[r['ref']]['loss'])-np.array(mod[k]['loss']))[54:].reshape(10,3).mean(1);ck(np.allclose(gain,r['per_group'],rtol=0,atol=1e-15));ck(near(gain.mean(),r['gain']));ck(np.allclose(np.quantile(gain[boots].mean(1),[.025,.975]),r['CI95'],atol=1e-15))
        if r['selected_CAL']:ck(k==min([j for j in mod if j.startswith(k[:2]+'_FAM_')],key=lambda j:(mod[j]['scores']['CAL']['Brier'],j)))
    for p in res['probe']:
        g=rows[p['g']];diff=g['probes'][p['state']]['ar'][0]-g['probes']['PRE']['ar'][0];ck(near(diff,p['diff']));ck(p['pred']==('DOWN' if diff<-.04 else 'UP' if diff>.04 else 'SAME'))
    ck(res['gates']['G6_probe_correct']==sum(p['state']==p['pred'] for p in res['probe'] if p['split'].startswith('HELD')))
    a.out.write_text(json.dumps(dict(assertions=N,batteries_reconstructed=raw,fields=fields,contrasts=len(led),covariance_checks=cov,probe_hashes=probe,models_no_refit=len(mod),dependencies=deps,overshoots=overshoot,refused_fields=refused),sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
