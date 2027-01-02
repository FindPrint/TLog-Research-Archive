"""Synthetic class combinations and exact finite-catalog conditions.
No source data nor physical label inference."""
from itertools import product
from pathlib import Path
import json
C=[f'C{i}' for i in range(1,7)]
def packet(lo,hi,obs=False):
    p=dict(status="declared_bound",provenance="fixture",bounds=[lo,hi])
    if obs:p.update(available_at_exclusive=128,resolution_declared=True,independence_declared=False)
    return p
def build(synchronized=False):
    # Independent or synchronized classes with same marginal frequencies.
    bits=list(product((0,1),repeat=6)) if not synchronized else [(0,)*6,(1,)*6]
    labels={f'H{i:02}':[c for c,b in zip(C,bits_i) if b] for i,bits_i in enumerate(bits)}
    includes=lambda q: dict(id=q,level=q,scale=q,role="target",field=None,backend="external",kind="numeric",quantity_type="fixture",unit="declared",support="fixture")
    req=dict(schema="tlog-finite-inverse-v1",cutoff_exclusive=128,questions=["mechanism"],coordinates=[includes(q) for q in ["micro","meso","macro"]],observations={"micro":packet(0,0,True),"meso":packet(0,0,True),"macro":packet(0,0,True)},views=[{"id":q,"coordinates":[q],"extends":[]} for q in ["micro","meso","macro"]],catalog=dict(id="fixture",provenance="synthetic Boolean catalogue",available_at_exclusive=0,frozen_before_observation_declared=True,hypotheses=[]))
    for i,b in enumerate(bits):
        row={"id":f'H{i:02}',"labels":{"mechanism":"ON" if b[0] else "OFF"},"predictions":{"micro":packet(0,0),"meso":packet(0,0),"macro":packet(0,0)}}
        req['catalog']['hypotheses'].append(row)
    req["class_mc"]=dict(schema="tlog-class-mc-v1",available_at_exclusive=128,draws=4096,seed=125999,sampling="uniform_catalog_rows_with_replacement",catalog_scope_complete_declared=True,provenance="synthetic Boolean fixture",queries=[dict(id=q,view=q,level=q,scale=q,role="target",question="mechanism",mode="noncausal_resampling",classes_by_hypothesis=labels) for q in ["micro","meso","macro"]])
    return req
if __name__=="__main__":
    for name,sync in [("independent",False),("synchronized",True)]:
        Path(__file__).with_name("class_fixture_"+name+".json").write_text(json.dumps(build(sync),sort_keys=True,indent=2)+"\n")
