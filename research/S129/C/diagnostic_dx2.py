"""Explicit post-R1 exploration: acquisition vs sign features and analytic oracle.
No new confirmatory gate. Model-specific recurrence, not generic causal inference.
"""
import argparse,json
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
import run

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    rows=json.loads((a.evidence/'measurements.json').read_text());old=json.loads((a.evidence/'predictions.json').read_text());names=list(json.loads((a.evidence/'registry.json').read_text()))
    x=[];rec=[];oracle=[]
    for g in range(32):
        lo,hi,mat,snap,perms=run.generate(g)
        for mech,v in zip(run.MECH,mat):
            r=rows[len(x)];assert r['group']==g and r['mech']==mech
            raw,_,mix,*_=run.fluxes(v,lo,hi,perms[mech]);b=r['views']['FIRST'];h=r['views']['MIX_HI']
            # Two-source raw fields, same measurements as SIGN, all 29 values retained.
            x.append(h['base']+b['base']+[q for k in names for q in (h['fields'][k]['value'],b['fields'][k]['value'])])
            # Fit unknown ROT coefficient only first 64 and test later; no label/other coords.
            y=raw[2:64]+raw[:62];z=raw[1:63];coef=float(z@y/(z@z))
            rot=float(np.max(abs(raw[66:]+raw[64:-2]-coef*raw[65:-1])))
            exp=float(np.max(abs(raw[65:]-(2*raw[64:-1]**2-1))))
            truth=run.MECH.index(mech);pred=0 if rot<1e-10 else (1 if exp<1e-10 else 2)
            oracle.append(dict(group=g,split=r['split'],truth=truth,pred=pred,rot_residual=rot,exp_residual=exp,fit_coef=coef))
    dev=list(range(36));held=list(range(60,96));y=np.array([run.MECH.index(r['mech']) for r in rows]);xx=run.encode(x,dev)
    boots=np.random.default_rng(12913999).integers(0,12,(4000,12));res={}
    for name,model in [('LR',LogisticRegression(C=1,max_iter=3000,random_state=12903)),('ET',ExtraTreesClassifier(n_estimators=200,min_samples_leaf=2,random_state=12903,n_jobs=1))]:
        model.fit(xx[dev],y[dev]);p=model.predict_proba(xx);loss=((p-np.eye(3)[y])**2).mean(1)
        scores={}
        for s in ('DEV','CAL','HELD_KNOWN','HELD_NEW','HELD'):
            ix=[i for i,r in enumerate(rows) if r['split']==s or s=='HELD' and i in held];scores[s]=dict(Brier=float(loss[ix].mean()),accuracy=float((p[ix].argmax(1)==y[ix]).mean()))
        gain=(loss-np.array(old[name+'_SIGN']['loss']))[60:].reshape(12,3).mean(1)
        res[name]=dict(scores=scores,probabilities=p.tolist(),gain_SIGN_vs_RAW_BOTH=float(gain.mean()),CI95=np.quantile(gain[boots].mean(1),[.025,.975]).tolist())
    run.dump(a.out,dict(models=res,oracle=oracle,correct=sum(q['truth']==q['pred'] for q in oracle),held_correct=sum(q['truth']==q['pred'] for q in oracle if q['split'].startswith('HELD'))))
if __name__=='__main__':main()
