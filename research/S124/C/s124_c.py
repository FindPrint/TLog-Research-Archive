#!/usr/bin/env python3
"""Synthetic equal acquisition cost; frozen catalogue conditioned on measured cue and acquired packets."""
import argparse,json,math
from pathlib import Path
from itertools import combinations,product
from fractions import Fraction as F
from collections import defaultdict
import numpy as np
from scipy.special import logsumexp

HS=(1,4,16); CONDITIONS=('nominal','transfer','attrition','hidden_orientation')
# The two targets never enter policy selection; their positions are 0,1.
NAMES=('P','S','X0','T1','T2','A1','A2','A_cor','B1','B2','L','F')
IX={n:i for i,n in enumerate(NAMES)}
CAUSAL=tuple(IX[n] for n in NAMES[3:-1])
NONCAUSAL=CAUSAL+(IX['F'],)
POLICIES=('repeat','stationary_ind','stationary_corr','comobile','mixed','fixed_catalogue','adaptive_greedy','adaptive_catalogue','MC12','retrospective_F')
def params(k,h,condition):
    # k=0 intrinsic, k=1 common physical, k=2 instrument
    vs=(2.,.5,.5)[k]*h
    vc=(.003,.12,.008)[k]*h*h
    vi=(.012,.008,.15)[k]*h*h
    vx=(1.,.65,.90)[k]
    va=(1.1,1.2,.75)[k];vb=(1.15,.9,.8)[k]
    lag=.25 if h==1 else (.6 if h==4 else .85);lead=.9
    if condition=='transfer':
        vi*=.20 if k==2 else 4.;vc*=1.5;va*=1.8;vb*=1.8;lag*=-.5;lead=.4
    return vs,vc,vi,vx,va,vb,lag,lead
def sample(rng,k,h,condition,n):
    vs,vc,vi,vx,va,vb,lag,lead=params(k,h,condition)
    z=rng.normal(size=(n,14));s,c,i=z[:,0]*math.sqrt(vs),z[:,1]*math.sqrt(vc),z[:,2]*math.sqrt(vi)
    p=s+c;x=p+i
    v=np.empty((n,len(NAMES)),float);v[:,0]=p;v[:,1]=s
    for j,key in enumerate(('X0','T1','T2'),3):v[:,IX[key]]=x+math.sqrt(vx)*z[:,j]
    # A1/Acorr covariance=.8 va; independent A2.
    v[:,IX['A1']]=i+math.sqrt(va)*z[:,6]
    v[:,IX['A2']]=i+math.sqrt(va)*z[:,7]
    v[:,IX['A_cor']]=i+math.sqrt(va)*(.8*z[:,6]+.6*z[:,8])
    v[:,IX['B1']]=c+i+math.sqrt(vb)*z[:,9]
    v[:,IX['B2']]=c+i+math.sqrt(vb)*z[:,10]
    v[:,IX['L']]=lag*i+math.sqrt(1-lag*lag)*math.sqrt(vi)*z[:,11]+math.sqrt(va)*z[:,12]
    # post-end reference shares instrument only; simulation post-event noise is independent
    v[:,IX['F']]=lead*i+math.sqrt(1-lead*lead)*math.sqrt(vi)*z[:,13]+math.sqrt(va)*rng.normal(size=n)
    if condition=='hidden_orientation':
        for key in ('A1','A2','A_cor','L','F'):v[:,IX[key]]=-v[:,IX[key]]+.7*math.sqrt(h)
        # co-moving references contain wrongly calibrated orientation too but no extra offset
        for key in ('B1','B2'):v[:,IX[key]]=-v[:,IX[key]]
    cue=np.array([rng.choice(3,p=[.7 if j==k else .15 for j in range(3)]) for _ in range(n)],int)
    missing=np.zeros((n,len(NAMES)),bool)
    if condition=='attrition':
        # unanticipated availability, shared dropout (all stationary) plus individual failure
        p_drop={1:.1,4:.35,16:.65}[h]
        shared=rng.random(n)<p_drop*.55
        for key in ('A1','A2','A_cor','L','F'):
            missing[:,IX[key]]=shared|(rng.random(n)<p_drop*(1.2 if k==2 else .8))
        for key in ('B1','B2'):missing[:,IX[key]]=rng.random(n)<p_drop
    return v,cue,missing,i,c
def calibration():
    rng=np.random.default_rng(1240326);cal={};counts=np.zeros((3,3),int)
    for h in HS:
        means=[];covs=[]
        for k in range(3):
            v,cue,_,_,_=sample(rng,k,h,'nominal',480)
            for c in cue:counts[c,k]+=1
            means.append(v.mean(axis=0));covs.append(np.cov(v,rowvar=False,ddof=1))
        cal[h]=(np.array(means),np.array(covs))
    assert np.all(counts>0)
    return cal,counts/counts.sum(axis=1,keepdims=True),counts

class Case:
    """Policy engine only knows declared scale, cue, calibration and oracle callback for actual purchase."""
    def __init__(self,model,prior,observe):
        self.means,self.covs=model;self.prior=prior;self.observe=observe;self.cache={}
    def cond(self,obs):
        keys=tuple(sorted(obs))
        if keys in self.cache:return self.cache[keys]
        mu=self.means.copy();cov=self.covs.copy();lw=np.log(self.prior)
        if keys:
            yy=np.array([obs[j] for j in keys])
            for k in range(3):
                q=cov[k][np.ix_(keys,keys)]
                sign,ld=np.linalg.slogdet(q)
                if sign<=0:raise RuntimeError('invalid covariance in qualified observed support')
                b=yy-mu[k,list(keys)];c=cov[k][:,list(keys)]
                sol=np.linalg.solve(q,b)
                mu[k]+=c@sol
                rem=cov[k]-c@np.linalg.solve(q,c.T)
                cov[k]=(rem+rem.T)/2
                lw[k]+=-.5*(ld+b@sol)
        w=np.exp(lw-logsumexp(lw));out=(w,mu,cov);self.cache[keys]=out;return out
    def moment(self,obs,mc=None):
        w,mu,cov=self.cond(obs)
        if mc is not None:w=mc.multinomial(12,w)/12
        mean=w@mu;diff=mu-mean
        V=np.tensordot(w,cov+diff[:,:,None]*diff[:,None,:],axes=1)
        return mean,(V+V.T)/2
    @staticmethod
    def risks(V,t,candidates):
        # Enumerated plans of length 1 or 2. Vectorized exact Schur complement.
        a=np.array(candidates,int)
        if a.shape[1]==1:
            j=a[:,0];out=V[t,t]-V[t,j]**2/V[j,j]
        else:
            i,j=a[:,0],a[:,1];u,v,c=V[i,i],V[j,j],V[i,j];x,y=V[t,i],V[t,j]
            determinant=u*v-c*c
            if np.any(determinant<=0):raise RuntimeError('nonpositive candidate covariance')
            out=V[t,t]-(v*x*x+u*y*y-2*c*x*y)/determinant
        if np.any(~np.isfinite(out)) or np.min(out)<-1e-8:raise RuntimeError('invalid risks')
        return out
    def choose(self,t,obs,used,rem,policy,mc):
        cand=NONCAUSAL if policy=='retrospective_F' else CAUSAL
        avail=tuple(j for j in cand if j not in used)
        length=1 if policy=='adaptive_greedy' else rem
        candplans=list(combinations(avail,length))
        _,V=self.moment(obs,mc if policy=='MC12' else None)
        if policy=='fixed_catalogue':
            # Static continuation evaluated before seeing X0, but X0 is part of the
            # compulsory budget and contributes its full linear information.
            j0=IX['X0'];V=V-np.outer(V[:,j0],V[j0,:])/V[j0,j0]
        risk=self.risks(V,t,candplans)
        return candplans[int(np.argmin(risk))],len(candplans)
    def run(self,t,policy,rng):
        fixed={
            'repeat':('T1','T2'),'stationary_ind':('A1','A2'),
            'stationary_corr':('A1','A_cor'),'comobile':('B1','B2'),
            'mixed':('T1','A1' if t==0 else 'B1')}
        obs={};used=[IX['X0']];fail=0;evaluations=0
        if policy=='fixed_catalogue':plan,evaluations=self.choose(t,obs,used,2,policy,rng)
        elif policy in fixed:plan=tuple(IX[n] for n in fixed[policy])
        else:plan=None
        x=self.observe(IX['X0']);assert x is not None;obs[IX['X0']]=x
        for step in range(2):
            if plan is None:
                p,c=self.choose(t,obs,used,2-step,policy,rng);j=p[0];evaluations+=c
            else:j=plan[step]
            assert j not in used and j>=2
            if policy!='retrospective_F':assert j!=IX['F']
            used.append(j);o=self.observe(j)
            if o is None:fail+=1
            else:obs[j]=o
        mean,cov=self.moment(obs)
        var=float(cov[t,t]);assert var>0
        prediction=float(mean[t]);w=1.96*math.sqrt(var)
        sign=1 if prediction-w>0 else (-1 if prediction+w<0 else 0)
        return {'pred':prediction,'var':var,'lo':prediction-w,'hi':prediction+w,'sign':sign,'used':[NAMES[j] for j in used],'valid':[NAMES[j] for j in obs],'fails':fail,'evaluations':evaluations}
def analytical():
    count=0;wins=defaultdict(int);examples=[]
    for vi,vx,va,vc,rho in product(map(F,(0,1,2,4)),map(F,(1,2)),map(F,(1,2,4)),map(F,(0,1,3)),[F(0),F(1,2),F(1)]):
        rr=vi+vx/2;ref=vx+va;cond=vi>vx/2+va
        assert (ref<rr)==cond;count+=1
        two_ind=vx+va/2;two_cor=vx+va*(1+rho)/2;assert two_cor>=two_ind;count+=1
        three_rep=vi+vx/3
        assert (two_cor<three_rep)==(vi>2*vx/3+va*(1+rho)/2);count+=1
        assert (vx+va+vc)>=ref;count+=1
        wins['reference_beats_repeat_cost2']+=int(cond)
        wins['independent_reference2_beats_correlated']+=int(two_ind<two_cor)
        wins['correlated_reference2_beats_repeat_cost3']+=int(two_cor<three_rep)
        if vi==4 and vx==1 and va==1 and vc==3 and rho in (0,1):examples.append({'vi':str(vi),'vc':str(vc),'rho':str(rho),'cost2_repeating':str(rr),'cost2_stationary_ref':str(ref),'cost2_comobile_if_P':str(ref+vc),'cost3_repeating':str(three_rep),'cost3_two_references':str(two_cor)})
    return {'assertions':count,'grids':count//4,'wins':dict(wins),'examples':examples}
def run(out,private):
    cal,priors,counts=calibration()
    rng=np.random.default_rng(1240929);mc=np.random.default_rng(1240678)
    rows=[];do=defaultdict(list)
    for cond in CONDITIONS:
      for group in range(60):
        k=group//20
        for h in HS:
          vv,cc,miss,iii,ccc=sample(rng,k,h,cond,1);v=vv[0];cue=int(cc[0]);missing=miss[0]
          # Only values from an acquired packet are exposed to the policy.
          observe=lambda j:None if missing[j] else float(v[j])
          case=Case(cal[h],priors[cue],observe)
          # Intervention on I known in generator, independent of observation policy.
          # Compare subtraction against the would-be raw measurement with I removed,
          # and against the physical estimand P: distinct targets.
          dox=float(v[IX['X0']]-iii[0]);a=float(v[IX['X0']]-v[IX['A1']]);b=float(v[IX['X0']]-v[IX['B1']])
          do[(cond,h)].append((dox-v[0],a-v[0],b-v[0],a-dox,b-dox,float(ccc[0]),float(iii[0])))
          for t in (0,1):
            for pol in POLICIES:
                z=case.run(t,pol,mc)
                z.update({'condition':cond,'group':group,'h':h,'target':NAMES[t],'policy':pol,'truth':float(v[t]),'cue':cue})
                rows.append(z)
    # summaries; no pooled pseudo independence.
    agg=defaultdict(list)
    for r in rows:
      for h in (r['h'],'all'):agg[(r['condition'],r['target'],h,r['policy'])].append(r)
    sums=[]
    for (c,t,h,p),rr in sorted(agg.items(),key=lambda x:str(x[0])):
        err=np.array([z['pred']-z['truth'] for z in rr]);keep=[z for z in rr if z['sign']!=0];wrong=int(sum(z['sign']!=np.sign(z['truth']) for z in keep))
        sums.append({'condition':c,'target':t,'h':h,'policy':p,'n':len(rr),'mse':float(np.mean(err**2)),'mae':float(np.mean(np.abs(err))),'bias':float(np.mean(err)),'nominal_interval_coverage':float(np.mean([z['lo']<=z['truth']<=z['hi'] for z in rr])),'sign_coverage':len(keep)/len(rr),'false_signs':wrong,'failed_attempts':sum(z['fails'] for z in rr),'any_failure':sum(z['fails']>0 for z in rr),'mean_plan_evaluations':float(np.mean([z['evaluations'] for z in rr])),'future_used':sum('F'in z['used'] for z in rr),'plan_counts':dict(sorted(__import__('collections').Counter('+'.join(z['used'][1:]) for z in rr).items()))})
    # Bootstrap group-wise paired error differences: average across 3 h per group before sampling.
    B=np.random.default_rng(1240731);contrasts=[]
    group_loss=defaultdict(list)
    for z in rows:group_loss[z['policy'],z['target'],z['condition'],z['group']].append((z['pred']-z['truth'])**2)
    def loss(pol,t,c):
      return np.array([np.mean(group_loss[pol,t,c,g]) for g in range(60)])
    for c,t in product(CONDITIONS,('P','S')):
      for better,base in [('adaptive_catalogue','fixed_catalogue'),('MC12','adaptive_catalogue'),('adaptive_catalogue','repeat'),('adaptive_catalogue','mixed'),('adaptive_greedy','adaptive_catalogue'),('retrospective_F','adaptive_catalogue')]:
        a,b=loss(better,t,c),loss(base,t,c);diff=b-a
        boot=diff[B.integers(0,60,(2500,60))].mean(axis=1);ci=np.quantile(boot,[.025,.975]);mean=float(np.mean(diff));ratio=mean/float(np.mean(b))
        contrasts.append({'condition':c,'target':t,'candidate':better,'base':base,'gain':mean,'relative_gain':ratio,'ci95_group_bootstrap':[float(x) for x in ci],'positive_and_5pct':bool(ci[0]>0 and ratio>=.05)})
    interventions=[]
    for (c,h),v in sorted(do.items()):
      a=np.array(v);interventions.append({'condition':c,'h':h,'n':len(a),'MSE_do_I0_to_P':float(np.mean(a[:,0]**2)),'MSE_subtract_stationary_to_P':float(np.mean(a[:,1]**2)),'MSE_subtract_comobile_to_P':float(np.mean(a[:,2]**2)),'MSE_stationary_to_do':float(np.mean(a[:,3]**2)),'MSE_comobile_to_do':float(np.mean(a[:,4]**2)),'var_or_second_moment_collective':float(np.mean(a[:,5]**2)),'note':'paired generative intervention witness; subtraction diagnostic assumes candidate observed even under attrition, not scored as available policy'})
    primary=[z for z in contrasts if z['condition']=='nominal' and z['candidate']=='adaptive_catalogue' and z['base']=='fixed_catalogue']
    mc_gate=[z for z in contrasts if z['condition']=='nominal' and z['candidate']=='MC12' and z['base']=='adaptive_catalogue']
    art={'scope':'new synthetic, selection from DEV calibration and purchased values only, equal 3 attempted packets','n_rows':len(rows),'groups':240,'scales':list(HS),'condition_groups':60,'policies':list(POLICIES),'calibration_samples_per_h_regime':480,'cue_counts':counts.tolist(),'analytical':analytical(),'summaries':sums,'paired_contrasts':contrasts,'intervention_diagnostics':interventions,'gates':{'G1_adaptive_both':all(z['positive_and_5pct'] for z in primary),'G2_MC_both':all(z['positive_and_5pct'] for z in mc_gate) and all(next(z['mean_plan_evaluations'] for z in sums if z['condition']=='nominal' and z['target']==t and z['h']=='all' and z['policy']=='MC12')<=next(z['mean_plan_evaluations'] for z in sums if z['condition']=='nominal' and z['target']==t and z['h']=='all' and z['policy']=='adaptive_catalogue') for t in ('P','S'))}}
    out.write_text(json.dumps(art,sort_keys=True,indent=2)+'\n')
    private.write_text(json.dumps(rows,sort_keys=True,separators=(',',':'))+'\n')
    print(json.dumps({'n_rows':len(rows),'analytical':art['analytical'],'gates':art['gates']}))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('result',type=Path);a.add_argument('private',type=Path);p=a.parse_args();run(p.result,p.private)
