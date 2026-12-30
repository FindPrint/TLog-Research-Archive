"""Contrôle mathématique séparé, sans utiliser HELD ni ajuster les modèles."""
import numpy as np, json
import run
M=run.M
r=np.exp(np.arange(5.0));ref=r**4
cases=[np.array([1,-1,2,-2.0]),np.array([-1,1,-2,2.0])]
profiles=[]
for local in cases:
    logratio=np.r_[0,np.cumsum(local)]
    q=np.exp(logratio)*ref
    t=M.scale_tension(r,q,ref)
    assert np.allclose(t["local"],local)
    assert abs(t["cumulative"])<1e-12
    assert not run.c8(r[[0,1,3,4]],q[[0,1,3,4]],ref[[0,1,3,4]],r)
    # local valid separately on intervals wholly observed except [1,3] traversing missing index 2
    s1=M.scale_tension(r[:2],q[:2],ref[:2]);s2=M.scale_tension(r[3:],q[3:],ref[3:])
    assert np.allclose([s1["local"][0],s2["local"][0]],local[[0,3]])
    profiles.append({"complete":t,"partial_local_indices":[0,3],"partial_local":[s1["local"][0],s2["local"][0]],"full_profile_refused":True})
assert np.allclose(sorted(profiles[0]["complete"]["local"]),sorted(profiles[1]["complete"]["local"]))
assert not np.allclose(profiles[0]["complete"]["local"],profiles[1]["complete"]["local"])
# Raw log relative profile and local rates are invertible with scale grid; no added information
for p in profiles:
    t=p["complete"];v=np.asarray(t["local"]);s=np.log(t["scale"])
    reconstructed=np.r_[0,np.cumsum(np.diff(s)*v)]
    assert np.allclose(reconstructed,np.array(t["log_ratio"])-t["log_ratio"][0])
run.dump(run.R/"PARTIAL_SUPPORT.json",{"profiles":profiles,"ordered_differs_but_sorted_and_net_equal":True,"same_data_invertibility":True})
