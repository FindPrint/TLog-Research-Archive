"""Supplementary mechanistic scalar baseline; post-R0 exploratory."""
import argparse, json
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier
import run

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    rows=json.loads((a.evidence/'measurements.json').read_text());old=json.loads((a.evidence/'predictions.json').read_text())
    x=[];extra=[]
    for g in range(32):
        lo,hi,mat,snap,perms=run.generate(g)
        for mech,v in zip(run.MECH,mat):
            r=rows[len(x)];assert r['group']==g and r['mech']==mech
            raw=run.fluxes(v,lo,hi,perms[mech])[2];z=(raw-np.mean(raw))/np.std(raw)
            def ac(q,r):return float(np.corrcoef(q,r)[0,1])
            vals=[]
            for lag in (1,2,4):
                vals.extend([ac(z[:-lag]**2,z[lag:]),ac(z[:-lag],z[lag:]**2)])
            ps=np.abs(np.fft.rfft(z))[1:]**2
            vals += [float(ps.max()/ps.sum()),float(np.mean(raw[31:]==raw[:-31])),len(np.unique(raw))/len(raw)]
            extra.append(vals);x.append(r['views']['MIX_HI']['base']+vals)
    dev=list(range(36));held=list(range(60,96));y=np.array([run.MECH.index(r['mech']) for r in rows]);xx=run.encode(x,dev)
    boots=np.random.default_rng(12913999).integers(0,12,(4000,12));res={}
    for name,model in [('LR',LogisticRegression(C=1,max_iter=3000,random_state=12903)),('ET',ExtraTreesClassifier(n_estimators=200,min_samples_leaf=2,random_state=12903,n_jobs=1))]:
        model.fit(xx[dev],y[dev]);p=model.predict_proba(xx);loss=((p-np.eye(3)[y])**2).mean(1)
        scores={}
        for s in ('DEV','CAL','HELD_KNOWN','HELD_NEW','HELD'):
            ix=[i for i,r in enumerate(rows) if r['split']==s or s=='HELD' and i in held];scores[s]=dict(Brier=float(loss[ix].mean()),accuracy=float((p[ix].argmax(1)==y[ix]).mean()))
        gain=(loss-np.array(old[name+'_ALL29']['loss']))[60:].reshape(12,3).mean(1)
        res[name]=dict(scores=scores,probabilities=p.tolist(),gain_ALL29_vs_DX=float(gain.mean()),CI95=np.quantile(gain[boots].mean(1),[.025,.975]).tolist())
    med={}
    for s in ('DEV','CAL','HELD_KNOWN','HELD_NEW'):
        for m in run.MECH:med[s+'_'+m]=np.median([extra[i] for i,r in enumerate(rows) if r['split']==s and r['mech']==m],axis=0).tolist()
    run.dump(a.out,dict(models=res,diagnostics=med,raw_extra=extra,names=['sq_to_lag1','lag1_to_sq','sq_to_lag2','lag2_to_sq','sq_to_lag4','lag4_to_sq','spectral_peak_fraction','period31_exact','unique_fraction']))
if __name__=='__main__':main()
