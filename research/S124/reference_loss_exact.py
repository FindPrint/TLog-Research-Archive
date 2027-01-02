"""Exact finite counterexamples for reference-frame compensation (S124)."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json

def mean(seq):
    seq=list(seq)
    return sum(seq,F(0))/len(seq)

def main():
    checks=0
    worlds=[]
    lam=[F(i,4) for i in range(5)]
    cand=list(map(F,["-1","-1/2","0","1/4","1/2","3/4","1","2"]))
    for rho,sig,amp in product(map(F,["-1/2","0","1/2","1","2"]),map(F,["1/4","1","2"]),map(F,["1/2","1","2"])):
        obs=[(rho*r+sig*e,r) for r,e in product([-amp,amp],[-1,1])]
        var_r=mean(r*r for x,r in obs)
        cov=mean(x*r for x,r in obs)
        assert cov/var_r==rho;checks+=1
        obs_res=mean((x-rho*r)**2 for x,r in obs)
        all_risks={}
        for a in cand:
            res=mean((x-a*r)**2 for x,r in obs)
            assert res-obs_res==(a-rho)**2*var_r;checks+=1
            risks=[]
            for l in lam:
                latent=[(x-l*r,l*r,r) for x,r in obs]
                assert [(s+n,r) for s,n,r in latent]==obs;checks+=1
                loss=mean((x-a*r-s)**2 for (x,_),(s,_,r) in zip(obs,latent))
                assert loss==(a-l)**2*var_r;checks+=1
                risks.append(loss)
            all_risks[a]=risks
        for l in lam:
            assert all_risks[l][lam.index(l)]==0;checks+=1
        assert min(map(max,all_risks.values()))==var_r/4
        assert max(all_risks[F(1,2)])==var_r/4;checks+=2
        for lo,hi in product(lam,repeat=2):
            if lo>hi:continue
            mid=(lo+hi)/2
            for a in cand+[mid]:
                risk=max((a-lo)**2,(a-hi)**2)*var_r
                assert risk >= ((hi-lo)/2)**2*var_r;checks+=1
            assert max((mid-lo)**2,(mid-hi)**2)*var_r==((hi-lo)/2)**2*var_r;checks+=1
        # A wrong external calibration gives a false zero certificate.
        declared=F(0)
        true=F(1)
        assert (declared-true)**2*var_r==var_r;checks+=1
        worlds.append(dict(rho=str(rho),sigma=str(sig),amplitude=str(amp),residual_opt=str(rho),residual_variance=str(obs_res),minimax_opt="1/2",minimax_risk=str(var_r/4),residual_opt_max_physical_loss=str(max((rho-l)**2*var_r for l in lam)),always_subtract_max_physical_loss=str(var_r),wrong_cert_loss=str(var_r)))
    return dict(scope="exact conditional counterexample; not empirical",groups=len(worlds),worlds=len(worlds)*len(lam),checks=checks,groups_residual_opt_not_minimax=sum(w["residual_opt"]!="1/2" for w in worlds),examples=worlds)
if __name__=="__main__":
    print(json.dumps(main(),indent=2,sort_keys=True))
