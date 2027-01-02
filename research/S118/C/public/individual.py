#!/usr/bin/env python3
"""S118-C secondary fixed individual ablation. No new learning decisions."""
import argparse,gzip,json
from pathlib import Path
import numpy as np
import study as s
def main():
    a=argparse.ArgumentParser(); a.add_argument("--input",type=Path,default=s.HERE/"cells.json.gz"); a.add_argument("--out",type=Path,default=s.HERE/"individual_results.json"); a=a.parse_args()
    rows=json.loads(gzip.decompress(a.input.read_bytes())); result={}
    for profile in s.P["profiles"]:
        tr=[r for r in rows if r["profile"]==profile and r["split"]=="DEV"]; te=[r for r in rows if r["profile"]==profile and r["split"]=="HELD"]
        s.train_y=np.array([r["target"] for r in tr]); y=np.array([r["target"] for r in te]); groups=np.array([r["group"] for r in te])
        base_tr=[s.features(r,"A","PHYS") for r in tr]; base_te=[s.features(r,"A","PHYS") for r in te]
        result[profile]={}
        for fit in ("LR","ET"):
            baseline,_=s.pred(base_tr,base_te,fit)
            table={}
            for name in s.NAMES:
                def extend(base,rr):
                    v=rr["views"]["A"]["est"][name]; x=v["value"]
                    output=dict(base); output["A_"+name+"_status="+v["status"]]=1.
                    if isinstance(x,str): output["A_"+name+"="+x]=1.
                    elif s.finite(x): output["A_"+name]=x
                    return output
                X=[extend(b,r) for b,r in zip(base_tr,tr)]; Z=[extend(b,r) for b,r in zip(base_te,te)]
                pred,k=s.pred(X,Z,fit)
                table[name]=s.score(y,pred)|s.contrast(baseline,pred,y,groups)|{"effective_features":k}
            result[profile][fit]={"baseline":s.score(y,baseline),"results":table}
    s.dump(a.out,result)
if __name__=="__main__": main()
