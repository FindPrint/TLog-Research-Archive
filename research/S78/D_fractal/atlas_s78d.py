#!/usr/bin/env python3
"""Descriptive atlas, not a gate or extra fit; uses frozen HELD per-cell losses only."""
import json,argparse
from pathlib import Path
from collections import defaultdict
import numpy as np

def read(p):return json.loads(Path(p).read_text())
def main(p):
    groups=read(p/"groups.json");loss=read(p/"losses.json");S=read(p/"summary.json")
    cells=list({"/".join(k.split("/")[:2]) for k in loss if not k.startswith("pool/")})
    cells=sorted(cells,key=lambda x:tuple(map(int,x.split("/"))))
    fields=groups[0]["rows"][0]["views"]["64"]["battery"]["fields"]
    bytype=defaultdict(list);byshared=defaultdict(list);byorig=defaultdict(list)
    tab={}
    for n,field in fields.items():
        bytype[field["quantity_type"]].append(n)
        byshared[field["typed_contract"]["shared_source"]].append(n)
        byorig[field["class"]].append(n)
        tab[n]=[{"orientation":c,"simple_loss":float(np.mean(loss[c+"/SIMPLE"])),
                  "one_loss":float(np.mean(loss[c+"/ONE_"+n])),
                  "all29_loss":float(np.mean(loss[c+"/RAW29"])),
                  "drop_loss":float(np.mean(loss[c+"/DROP_"+n])),
                  "one_gain":float(np.mean(np.array(loss[c+"/SIMPLE"])-np.array(loss[c+"/ONE_"+n]))),
                  "drop_gain":float(np.mean(np.array(loss[c+"/DROP_"+n])-np.array(loss[c+"/RAW29"])))}
                 for c in cells]
    family={k:[dict(orientation=c,loss=S["cell_mse"][c+"/"+k],simple_loss=S["cell_mse"][c+"/SIMPLE"]) for c in cells]
                for k in sorted({x.split("/",2)[2] for x in loss if "/FAM:" in x or "/NOFAM:" in x})}
    strat={}
    for D in sorted({g["D"] for g in groups}):
        sel=[g for g in groups if g["D"]==D]
        row={}
        for n in ("TwoNN","LevinaBickel"):
            est=[g["direct_estimates"]["256"][n] for g in sel]
            row[n]={"values":est,"n_group":len(sel),"n_available":sum(a is not None for a in est),"sign4": [None if a is None else int(np.sign(a-4)) for a in est]}
        strat[str(D)]=row
    out=dict(scope="Individual prefit add/drop and class/pair models; typed quantities and shared-source groupings are descriptive member-wise maps, not further optimized model fits or averaged dimensions.",
       individual_fields=tab,typed_quantity_families=dict(bytype),shared_source_families=dict(byshared),original_classes=dict(byorig),
       family_models=family,direct_geometric_strata=strat)
    (p/"atlas.json").write_text(json.dumps(out,sort_keys=True,separators=(",",":"))+"\n")
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("held",type=Path);main(ap.parse_args().held)
