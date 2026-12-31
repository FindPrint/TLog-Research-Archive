from contract import t_of,compare,MARGIN,number
from decimal import Decimal as D,localcontext
from pathlib import Path
import random,json

def guarded(scales,intervals):
    with localcontext() as ctx:
        ctx.prec=180
        a,b,c=map(number,scales)
        if not a<b<c or (c/a).ln()<D("1e-20"):
            return {"status":"REFUSED_ILL_CONDITIONED_SCALE_SPAN"}
    return compare(scales,intervals)

def main():
    with localcontext() as ctx:
        ctx.prec=180
        base=D("1.234567890123456789")
        scales=[str(base+k*D("1e-60")) for k in (0,1,3)]
        true=t_of(scales)
        with localcontext() as cc:
            cc.prec=90
            observed=t_of(scales)
        error=abs(observed-true)
        assert error>MARGIN
        iv=[("1","2")]*3
        assert guarded(scales,iv)["status"].startswith("REFUSED")
        rng=random.Random(102913);checks=0;maxerror=D(0)
        for k in range(250):
            base=D(str(rng.uniform(1,9)))
            delta=D(10)**(-rng.randint(0,23))
            scales=[str(base+j*delta) for j in (0,1,3)]
            a,b,c=map(number,scales)
            expected=t_of(scales)
            output=guarded(scales,iv)
            if (c/a).ln()<D("1e-20"):
                assert output["status"].startswith("REFUSED")
            else:
                assert output["status"]==compare(scales,iv,precision=180)["status"]
                err=abs(D(output["t"])-expected)
                maxerror=max(maxerror,err)
                assert err<MARGIN
            checks+=1
        Path("BOUNDARY_R1.json").write_text(json.dumps({"checks":checks+2,"counterexample_error":str(error),"margin":str(MARGIN),"max_guarded_t_error":str(maxerror),"policy":"EXPERIMENTAL_GUARD_NOT_PHYSICAL_RESOLUTION"},indent=2)+"\n")
if __name__=="__main__": main()
