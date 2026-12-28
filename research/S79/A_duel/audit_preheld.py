# Frozen DEV fit audit; import runner only to construct declared representation; independent gradient/probabilities.
import s79a as s
import numpy as np,json
from scipy.special import expit
F=s.load('fit.json');dev=s.load('DEV.json');cal=s.load('CAL.json');cp=s.load('CAL_predictions.json');Y=np.array([r['truth'] for r in dev for p in s.POL])
max_gradient=0.;checks=0;max_diff=0.;cal_count=0
for m,ff in F['fits'].items():
    for k,f in ff.items():
        x=np.array([s.make_x(r,p,int(k),m) for r in dev for p in s.POL],float)
        v=np.where(np.isfinite(x),x,f['median']);q=v.std(0)>1e-10*np.maximum(1,np.abs(v.mean(0)))
        assert np.array_equal(q,f['qualified']);checks+=1
        z=np.where(q,(v-np.array(f['mean']))/f['sd'],0)
        prob=expit(z@f['coef']+f['intercept'])
        # optimum of logistic negative likelihood with C=.2 and w=1/5
        residual=(prob-Y)/len(s.POL);grad=z.T@residual+np.array(f['coef'])/.2
        err=max(np.max(np.abs(grad)),abs(residual.sum()));max_gradient=max(max_gradient,float(err));checks+=1
        for i,r in enumerate(cal):
            for p in s.POL:
                x=np.array(s.make_x(r,p,int(k),m),float);x=np.where(np.isfinite(x),x,f['median']);zz=np.where(q,(x-np.array(f['mean']))/f['sd'],0)
                a=float(expit(zz@f['coef']+f['intercept']));b=cp[i][p][m][k];max_diff=max(max_diff,abs(a-b));assert a==b;cal_count+=1
print(json.dumps({'checks':checks,'max_gradient':max_gradient,'CAL_predictions_exact':cal_count,'max_probability_difference':max_diff}))
