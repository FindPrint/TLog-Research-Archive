#!/usr/bin/env python3
"""S84-D exploratory numeric diagnostic, *never* a replacement for the S45 strict hashes."""
from __future__ import annotations
import argparse, hashlib, json, math, pathlib
P=pathlib.Path
# Deliberately typed allowlist from historical bench_s45.py helper definitions.
HELPERS={"_sevcik_fd","_box_counting_fd","_hurst_rs_raw","_multifractal_mdfa"}
VALUE_NAMES={"old","new","old_base","new_base"}
NULLS={"adaptive","iaaft","permutation"}
CONTINUOUS_FIELDS={
    "BoxCounting","CorrelationD2","DFA_Dim","FisherInfo","GraphDimension","Higuchi",
    "Hurst","HurstRS_Raw","InformationD1","Katz","LevinaBickel","LocalPCA","MFA_Dim",
    "MaxLyapunov","MultifractalDeltaAlpha","PermutationEntropy","Petrosian","SampleEn",
    "Sevcik","SingularityFmax","SpectralBeta","SpectralDimension",
    "SpectralDimensionBruteInfo","SpectralR2","TwoNN","VisibilityGraph",
    # Historical PCAIntrinsic95 is a *continuous proxy* in this F3 JSON schema,
    # not an integer component count. Native PCA95 is not this statistic.
    "PCAIntrinsic95",
}
# LZ76 witness not allowed as continuous; category/flags stay exact.
GATE_FLOATS={"rho1","tau_int","n_eff","dominant_fraction"}
S45_HASH={
    "helpers.json":"a4c2d03a6f13a8ca0d10d2fe959cfeb3d42f6c01ccad6bf7d333de8bbb7c913a",
    "ranks.json":"b46d478dd5262e445f5bd4a75df8d712a1aee639fa2485523dfcefb3e2981773",
    "white_00.json":"1b9e769dd37b88efadfd44af74bdffb1bda6c72de0763fc16425e15fc36eaafc"
}
def sha(p):return hashlib.sha256(P(p).read_bytes()).hexdigest()
def load(p):
    def no_const(t):raise ValueError("non-JSON constant: "+t)
    def pairs(seq):
        obj={}
        for k,v in seq:
            if k in obj:raise ValueError("duplicate key: "+k)
            obj[k]=v
        return obj
    return json.loads(P(p).read_text(),parse_constant=no_const,object_pairs_hook=pairs)
def tolerable_path(name, path, archived):
    if name=="helpers.json":
        if len(path) not in (3,4) or path[0]!="rows" or path[2] not in VALUE_NAMES or type(path[1])!=int:
            return False
        row=archived["rows"][path[1]]
        return row["field"] in HELPERS and ((row["field"]=="_multifractal_mdfa" and len(path)==4) or (row["field"]!="_multifractal_mdfa" and len(path)==3))
    if name=="white_00.json":
        if len(path)==2 and path[0]=="gate":return path[1] in GATE_FLOATS
        if len(path)==3 and path[0]=="models" and path[1] in NULLS:
            return path[2]=="spectral_error_max"
        if len(path)!=4 or path[0]!="all_rows" or path[1] not in NULLS or type(path[2])!=int:
            return False
        key=path[3]
        parts=key.split(":")
        if len(parts)==2 and parts[0]=="field":return parts[1] in CONTINUOUS_FIELDS
        if len(parts)==2 and parts[0]=="scan":return parts[1] in {"anchor_shear","dynamic","level","variance"}
        if len(parts)==3 and parts[0]=="card":return parts[1] in {"48","80","128"} and parts[2] in {"Higuchi","LevinaBickel","SampleEn","TwoNN"}
    return False
def crossing(x,y,threshold):
    return (x>threshold)!=(y>threshold) or (x<threshold)!=(y<threshold)
def compare_obj(name, x, y):
    differences=[]; count=0
    def compare(a,b,path=()):
        nonlocal count
        count+=1
        if type(a)!=type(b):
            differences.append((path,"type",a,b,None));return
        if type(a)==dict:
            if a.keys()!=b.keys():
                differences.append((path,"keys",sorted(a),sorted(b),None));return
            for k in sorted(a):compare(a[k],b[k],path+(k,))
        elif type(a)==list:
            if len(a)!=len(b):
                differences.append((path,"length",len(a),len(b),None));return
            for i,(u,v) in enumerate(zip(a,b)):compare(u,v,path+(i,))
        elif type(a)==float and (not math.isfinite(a) or not math.isfinite(b)):
            differences.append((path,"nonfinite",str(a),str(b),None))
        elif a!=b:
            allowed=(type(a)==float and tolerable_path(name,path,x))
            diff=abs(a-b) if allowed else None
            reason=("numeric-diagnostic-within-bound" if allowed and diff<=1e-12*max(1.,abs(a),abs(b)) and not any(crossing(a,b,t) for t in (0.,4.)) else "not-qualified")
            differences.append((path,reason,a,b,diff))
    compare(x,y)
    failures=[d for d in differences if d[1]!="numeric-diagnostic-within-bound"]
    maxdelta=max((d[4] for d in differences if d[4] is not None),default=0.)
    grouped={}
    for path,why,a,b,delta in differences:
        if name=="helpers.json" and len(path)>=3 and path[0]=="rows":
            k=x["rows"][path[1]]["field"]+":"+path[2]
        elif isinstance(path,tuple) and len(path)>0:k=str(path[0])+":"+str(path[-1])
        else:k="root"
        g=grouped.setdefault(k,{"count":0,"max_absolute_difference":0.,"failures":0});g["count"]+=1
        if delta is not None:g["max_absolute_difference"]=max(g["max_absolute_difference"],delta)
        if why!="numeric-diagnostic-within-bound":g["failures"]+=1
    return dict(visited_nodes=count,changed_leaves_or_structures=len(differences),max_absolute_continuous_difference=maxdelta,
      diagnostic_numeric_qualified=not failures,unqualified_differences=len(failures),diff_groups=grouped,
      unqualified_examples=[{"path":list(d[0]),"reason":d[1],"archived":d[2],"replayed":d[3]} for d in failures[:12]])
def compare_file(name, expected, actual):
    x,y=load(expected),load(actual)
    if sha(expected)!=S45_HASH[name]:raise ValueError("immutable reference hash mismatch")
    obj=compare_obj(name,x,y)
    obj.update(name=name,reference_sha256=sha(expected),replayed_sha256=sha(actual),strict_byte_exact=(P(expected).read_bytes()==P(actual).read_bytes()),scope="posthoc typed numeric diagnostic only; historical exact replay status separate")
    return obj
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--reference",required=True,type=P,help="directory with helpers/ranks, and optional white_00 copied from original trace")
    a.add_argument("--replayed",required=True,type=P)
    a.add_argument("--out",required=True,type=P)
    a.add_argument("--mode",choices=("strict","diagnostic"),default="strict")
    args=a.parse_args()
    if args.out.exists():raise ValueError("output already exists")
    files=[]
    for n in S45_HASH:
        f=args.replayed/n
        if not f.is_file():files.append({"name":n,"status":"NOT_PRODUCED","strict_byte_exact":False,"diagnostic_numeric_qualified":False});continue
        files.append(compare_file(n,args.reference/n,f))
    strict_pass=all(r["strict_byte_exact"] for r in files)
    # A partial bank is not a qualified full diagnostic.
    numeric_pass=all(r["diagnostic_numeric_qualified"] for r in files)
    out=dict(strict_all_three_exact=strict_pass,diagnostic_all_three_qualified=numeric_pass,files=files,
       warning="Only the strict flag is S45 replay success. No change to historical manifest/check. Diagnostic is restricted to typed continuous outputs; all discrete values and p-values exact.")
    args.out.write_text(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:v for k,v in out.items() if k!="files"}))
    return 0 if (strict_pass if args.mode=="strict" else numeric_pass) else 1
if __name__=="__main__":raise SystemExit(main())
