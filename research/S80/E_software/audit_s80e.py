"""Independent S80-E software regression audit; no fitted data, no physics claims."""
import argparse
import hashlib
import importlib.util
import json
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path
import numpy as np

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module

def strict_json(blob):
    return json.loads(blob, parse_constant=lambda z: (_ for _ in ()).throw(ValueError(z)))

def same(a, b):
    if a is None or b is None:
        return a is b
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(same(x,y) for x,y in zip(a,b))
    if isinstance(a, np.ndarray) or isinstance(b, np.ndarray):
        return np.array_equal(a, b, equal_nan=True)
    if isinstance(a, (float,np.floating)) and isinstance(b,(float,np.floating)):
        return (math.isnan(a) and math.isnan(b)) or np.float64(a).tobytes()==np.float64(b).tobytes()
    return a == b

def audit(parent_path, candidate_path):
    old=load(parent_path,"old_s80_e");new=load(candidate_path,"new_s80_e")
    rng=np.random.default_rng(80722)
    checks={}; stats={}
    def check(name, val):
        if not bool(val): raise AssertionError(name)
        checks[name]=True
    def raises(name, f):
        try:f()
        except ValueError:check(name,True)
        else:check(name,False)
    def s80(x,**kw):
        return new.s80_f3_cloud_detail(x,order="unordered",**kw)
    check("theory_original_bytes",old.THEORY_ORIGINAL.encode()==new.THEORY_ORIGINAL.encode())
    check("theory_v24_bytes",old.THEORY_V24.encode()==new.THEORY_V24.encode())
    check("class_registry",old.V25_BATTERY_CLASSES==new.V25_BATTERY_CLASSES)
    check("field_registry",old.V25_BATTERY_NAMES==new.V25_BATTERY_NAMES)
    x=rng.normal(size=(1200,4));x[:,1]*=.1
    x[0,0]=-0.;x[-1,-1]=0.
    # Independent canonicalization: Python tuple ordering, sample indices once,
    # hash only row values as little-endian float64, never insertion order.
    for n in (6,8,10,16,419,420,421,422,768,1200):
        a=x[:n].copy()
        orig=a.copy()
        for budget in (420, min(2048,max(6,n))):
            for seed in (0,19):
                opt=dict(max_points=budget,seed=seed)
                r=s80(a,**opt)
                canonical=np.array(sorted(tuple(0. if k==0 else float(k) for k in v) for v in a))
                if len(canonical)>budget:
                    inds=np.sort(np.random.Generator(np.random.PCG64(seed)).choice(n,budget,replace=False))
                    canonical=canonical[inds]
                tag=f"{n}_{budget}_{seed}"
                digest=hashlib.sha256(np.array(canonical,dtype="<f8").tobytes()).hexdigest()
                check("independent_selected_hash_"+tag,r["selected_multiset_sha256"]==digest)
                check("retained_count_"+tag,r["n_retained"]==len(canonical))
                check("reverse_"+tag,same(r,s80(a[::-1],**opt)))
                check("permutation_"+tag,same(r,s80(a[rng.permutation(n)],**opt)))
                check("no_source_mutation_"+tag,np.array_equal(a,orig))
                check("no_physics_"+tag,r["physical_qualification"]=="NOT_ESTABLISHED" and r["n_effective"] is None and r["physical_size"] is None)
                # Historical F3 on exactly same canonical support where cap not exceeded;
                # this does NOT imply the permutation-invariant method is accurate.
                if len(canonical)<=420:
                    t=old.f3_twonn_dimension(canonical,theiler=0)
                    lb=old.s47_f3_levina_bickel_detail(canonical,theiler=0)
                    expected= None if not np.isfinite(t) or t<=0 else float(t)
                    check("matched_support_twonn_"+tag,same(r["TwoNN"]["value"], expected))
                    check("matched_support_lb_"+tag,same(r["LevinaBickel"],lb))
        # Default F3 API including original-slot Theiler distances untouched.
        for theiler in (0,1,2,6,23):
            tag=f"{n}_{theiler}"
            check("legacy_stride_"+tag,same(old.f3_subsample_cloud(a),new.f3_subsample_cloud(a)))
            check("legacy_distances_"+tag,same(old.f3_pairwise_distances_with_theiler(a,theiler),new.f3_pairwise_distances_with_theiler(a,theiler)))
            check("legacy_twonn_"+tag,same(old.f3_twonn_dimension(a,theiler),new.f3_twonn_dimension(a,theiler)))
            check("legacy_lb_"+tag,same(old.s47_f3_levina_bickel_detail(a,k=10,theiler=theiler),new.s47_f3_levina_bickel_detail(a,k=10,theiler=theiler)))
            check("legacy_lb_scalar_"+tag,same(old.f3_levina_bickel_mle(a,k=10,theiler=theiler),new.f3_levina_bickel_mle(a,k=10,theiler=theiler)))
    counts={}
    for n in (419,420,421,422,768):
        a=x[:n]
        p,stride=old.f3_subsample_cloud(a)
        q,_=old.f3_subsample_cloud(a[::-1])
        r=s80(a)
        lb0=old.s47_f3_levina_bickel_detail(a,theiler=0)["value"]
        lb1=old.s47_f3_levina_bickel_detail(a[::-1],theiler=0)["value"]
        counts[str(n)]={"legacy_n_retained":len(p),"legacy_stride":stride,
                         "legacy_same_membership_reverse":same(np.array(sorted(map(tuple,p))), np.array(sorted(map(tuple,q)))),
                         "legacy_LB_original":lb0,"legacy_LB_reversed":lb1,
                         "s80_LB":r["LevinaBickel"]["value"],
                         "s80_n_retained":r["n_retained"],"s80_reverse_exact":same(r,s80(a[::-1]))}
    # At 768 stride 2 retains opposite parity upon reversal; confirms the defect.
    check("historical_768_membership_defect",counts["768"]["legacy_same_membership_reverse"] is False)
    check("historical_768_actual_estimate_changed",abs(counts["768"]["legacy_LB_original"]-counts["768"]["legacy_LB_reversed"])>1e-8)
    stats["boundary_membership"]=counts
    # Same series, same defaults and raw 29 values; x-only holographic state untouched.
    for n in (64,128,422,768):
        t=np.arange(n)
        signals={"sine":np.sin(t*.11),"ar":np.cumsum(rng.normal(size=n)),
                 "random":rng.normal(size=n),"constant":np.ones(n),
                 "gap":np.r_[rng.normal(size=n-1),np.nan]}
        for lbl,a in signals.items():
            o=old.f3_compute_29_estimators(a)
            c=new.f3_compute_29_estimators(a)
            check(f"historical_29_exact_{lbl}_{n}",same(o,c))
            check(f"historical_holographic_exact_{lbl}_{n}",same(old.f3_compute_holographic_state(a),new.f3_compute_holographic_state(a)))
    z=np.arange(64.)
    cloud_a=rng.normal(size=(96,2));cloud_b=rng.normal(size=(96,6))
    check("historical_cloud_ignored",same(old.f3_compute_holographic_state(z,cloud_a),old.f3_compute_holographic_state(z,cloud_b)))
    raises("candidate_external_cloud_refused",lambda:new.f3_compute_holographic_state(z,cloud_a))
    # Repeats/ties and exact constant columns: preserve multiplicities; decline unsupported geometry.
    dup=np.r_[x[:768],x[:40]]
    r=s80(dup,max_points=1000)
    check("forty_duplicates_preserved",r["retained_duplicate_rows"]==40)
    check("duplicated_permutation_exact",same(r,s80(dup[rng.permutation(len(dup))],max_points=1000)))
    repeated=np.tile([[0.,0.],[1.,1.]],(400,1))
    rr=s80(repeated)
    check("high_duplicate_support_refusal",rr["TwoNN"]["value"] is None and rr["LevinaBickel"]["value"] is None)
    grid=np.array([[i,j] for i in range(21) for j in range(21)],float)
    check("ties_perm_exact",same(s80(grid),s80(grid[::-1])))
    const=np.c_[x[:768],np.full(768,3.)]
    r=s80(const)
    check("constant_column_explicit",r["columns"][-1]["status"]=="EXACT_CONSTANT_COLUMN_EXCLUDED" and r["metric_dimension"]==4)
    check("whole_constant_refused",s80(np.ones((768,2)))["status"]=="NON_ESTIMABLE_CONSTANT_CLOUD")
    check("near_unresolved_column_refused",s80(np.c_[x[:768],1.+np.linspace(0,1e-15,768)])["status"]=="NON_ESTIMABLE_COLUMN_SUPPORT")
    check("nonfinite_no_compaction",s80(np.r_[x[:767], [[np.inf]*4]])["n_retained"]==0)
    check("short_support",s80(x[:5])["status"]=="NON_ESTIMABLE_INSUFFICIENT_ROWS")
    check("lb_k_gt_retained_refusal",s80(x[:8],k=30)["LevinaBickel"]["value"] is None)
    pos=x.copy();neg=x.copy();pos[0,0]=+0.;neg[0,0]=-0.
    check("zero_sign_canonical",same(s80(pos),s80(neg)))
    for kw in ({'order':'ordered_time'},{'order':'undeclared'},
               {'order':'unordered','theiler':1},{'order':'unordered','theiler':True},
               {'order':'unordered','max_points':2049},{'order':'unordered','max_points':5},
               {'order':'unordered','seed':-1},{'order':'unordered','k':2}):
        raises("refused_parameter_"+str(kw),lambda kw=kw:new.s80_f3_cloud_detail(x,**kw))
    raises("refused_1d",lambda:s80(x[:,0]))
    raises("refused_complex",lambda:s80(x+1j))
    exact_int=np.array([[2**54+4*j,j] for j in range(8)],dtype=np.int64)
    check("exact_large_integer_conversion",s80(exact_int)["n_retained"]==8)
    raises("lossy_int64",lambda:s80(np.array([[2**53+1,j] for j in range(8)],dtype=np.int64)))
    raises("lossy_uint64",lambda:s80(np.array([[2**64-1,j] for j in range(8)],dtype=np.uint64)))
    raises("lossy_mixed_list",lambda:s80([[2**53+1,float(j)] for j in range(8)]))
    if np.dtype(np.longdouble).itemsize>8:
        xx=np.array([[np.longdouble(1)+np.finfo(np.longdouble).eps,j] for j in range(8)],dtype=np.longdouble)
        if xx[0,0] != np.longdouble(float(xx[0,0])):
            raises("lossy_longdouble",lambda:s80(xx))
    # CLI: independent input & output paths, strict JSON, no overwrite.
    with tempfile.TemporaryDirectory(prefix="s80e_") as td:
        p=Path(td)/'cloud.npy';np.save(p,x);raw=p.read_bytes()
        opts=[sys.executable,str(candidate_path.resolve()),'--s80-f3-cloud','--input',str(p),'--columns','x1,x2,x3,x4','--order','unordered']
        a=subprocess.run(opts,capture_output=True,check=True)
        cli=strict_json(a.stdout)
        direct=s80(x)
        check("cli_same_direct",all(same(v,cli[k]) for k,v in direct.items()))
        q=Path(td)/'out.json'
        b=subprocess.run(opts+['--output',str(q)],capture_output=True,check=True)
        check("cli_output_strict_exact",strict_json(q.read_bytes())==cli)
        check("cli_input_unchanged",p.read_bytes()==raw)
        for name,target in [('same_path',p),('hardlink',Path(td)/'linked.npy'),('symlink',Path(td)/'sym.npy')]:
            if name=='hardlink':os.link(p,target)
            if name=='symlink':target.symlink_to(p)
            c=subprocess.run(opts+['--output',str(target)],capture_output=True)
            check("cli_collision_"+name,c.returncode!=0 and p.read_bytes()==raw)
        c=subprocess.run(opts+['--theiler','1'],capture_output=True)
        check("cli_temporal_refusal", c.returncode!=0)
        # Drop row gaps? No, preserved as an explicit unavailable strict-JSON result.
        np.save(p,np.r_[x[:-1],[[np.nan]*4]])
        g=subprocess.run(opts,capture_output=True,check=True)
        check("cli_nonfinite_strict_null",strict_json(g.stdout)["n_retained"]==0)
        np.save(p,np.array([[2**53+1,0,1,j] for j in range(8)],dtype=np.int64))
        u=subprocess.run(opts,capture_output=True)
        check("cli_lossy_npy_refused",u.returncode!=0 and b"Lossy integer" in u.stderr)
    # Independent verify both exact text hashes and whole-file/section seals.
    m=new.v25_manifest()
    for k in ("theory_verified","sections_verified","registry_verified"):
        check("manifest_"+k,m[k])
    check("manifest_parent",m["parent_sha256"]==hashlib.sha256(parent_path.read_bytes()).hexdigest())
    check("full_seal",m["full_source_seal"]["verified"])
    return {"all_passed":all(checks.values()),"checks":len(checks),"results":checks,
            "statistical_claim":"NONE; software invariance and compatibility only", **stats}

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("parent",type=Path);p.add_argument("candidate",type=Path)
    a=p.parse_args();print(json.dumps(audit(a.parent,a.candidate),indent=2,sort_keys=True,allow_nan=False))
