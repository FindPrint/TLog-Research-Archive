#!/usr/bin/env python3
"""Independent S83 software validation. Run against exact parent and candidate.
Nothing in this script mutates either original. Derived fixtures are deterministic.
"""
from __future__ import annotations
import argparse, ast, collections, hashlib, importlib.util, json, os, pathlib, shutil, subprocess, sys, tempfile, re


def digest(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def astdefs(tree): return collections.Counter(n.name for n in tree.body if isinstance(n,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)))


def defmap(tree): return {n.name:ast.dump(n,include_attributes=False) for n in tree.body if isinstance(n,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef))}


def constant(tree,name):
    for n in tree.body:
        if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id==name:
            return ast.literal_eval(n.value)
    raise KeyError(name)


def global_assignments(tree):
    out={}
    for n in tree.body:
        if isinstance(n,ast.Assign):
            for t in n.targets:
                if isinstance(t,ast.Name): out.setdefault(t.id,[]).append(ast.dump(n.value,include_attributes=False))
        elif isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name):
            out.setdefault(n.target.id,[]).append(ast.dump(n.value,include_attributes=False))
    return out


def route_mutations(tree):
    result={}
    for n in tree.body:
        if not isinstance(n,(ast.Assign,ast.AnnAssign)): continue
        targets=n.targets if isinstance(n,ast.Assign) else [n.target]
        for t in targets:
            if isinstance(t,ast.Subscript) and isinstance(t.value,ast.Name) and t.value.id in ("V30_ROUTES","V30_EXTENSION_SELFTESTS"):
                result.setdefault((t.value.id,ast.literal_eval(t.slice)),[]).append(ast.dump(n.value,include_attributes=False))
            elif isinstance(t,ast.Name) and t.id in ("V30_ROUTES","V30_EXTENSION_SELFTESTS") and isinstance(n.value,ast.Dict):
                for k,val in zip(n.value.keys,n.value.values):
                    result.setdefault((t.id,ast.literal_eval(k)),[]).append(ast.dump(val,include_attributes=False))
    return result


def route_subscript_assignments(tree):
    return sum(isinstance(n,(ast.Assign,ast.AnnAssign)) and any(isinstance(t,ast.Subscript) and isinstance(t.value,ast.Name) and t.value.id in ("V30_ROUTES","V30_EXTENSION_SELFTESTS") for t in (n.targets if isinstance(n,ast.Assign) else [n.target])) for n in tree.body)


def strict_json(s): return json.loads(s,parse_constant=lambda c:(_ for _ in ()).throw(ValueError(c)),object_pairs_hook=unique_pairs)


def unique_pairs(pairs):
    d={}
    for k,v in pairs:
        if k in d: raise ValueError("duplicate key: "+k)
        d[k]=v
    return d


def canonical(x):
    """Normalize only version/distribution/path/time metadata; not scientific values."""
    if isinstance(x,dict):
        return {k:canonical(v) for k,v in x.items() if k not in {"version","distribution","monolith_sha256","full_source_seal","duree_s","time_s","path","input_path","source_path"}}
    if isinstance(x,list): return list(map(canonical,x))
    return x


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--parent",required=True,type=pathlib.Path)
    p.add_argument("--candidate",required=True,type=pathlib.Path)
    p.add_argument("--output",required=True,type=pathlib.Path)
    args=p.parse_args()
    parent=args.parent.resolve(); candidate=args.candidate.resolve()
    report={"parent_sha256":digest(parent),"candidate_sha256":digest(candidate),"checks":{},"details":{}}
    checks=report["checks"]; details=report["details"]
    def check(k,v): checks[k]=bool(v)
    pa=ast.parse(parent.read_text()); ca=ast.parse(candidate.read_text())
    pm,cm=defmap(pa),defmap(ca)
    pd,cd=astdefs(pa),astdefs(ca)
    changed=[k for k in sorted(pm.keys()&cm.keys()) if pm[k]!=cm[k]]
    removed=sorted(pm.keys()-cm.keys()); added=sorted(cm.keys()-pm.keys())
    details["architecture"]={"parent_unique_definitions":len(pm),"candidate_unique_definitions":len(cm),"changed":changed,"removed":removed,"added":added,"duplicate_candidate":{k:v for k,v in cd.items() if v>1}}
    check("no_duplicate_new_definition",all(v<=pd.get(k,1) for k,v in cd.items()))
    check("no_old_function_removed",not removed)
    approved_interface={"main","v30_capabilities","v30_doctor","v25_manifest","v30_selftest","v30_native_main","v25_main_core"}
    check("old_science_ast_unchanged",not set(changed)-approved_interface)
    candidate_nodes={n.name:n for n in ca.body if isinstance(n,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef))}
    forbidden_dynamic_calls=[]
    for name in added:
        for node in ast.walk(candidate_nodes[name]):
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id in {"exec","eval","compile","__import__"}:
                forbidden_dynamic_calls.append((name,node.func.id,node.lineno))
    details["new_code_review"]={"dynamic_eval_or_import_calls":forbidden_dynamic_calls,"new_definitions_lines":{name:candidate_nodes[name].end_lineno-candidate_nodes[name].lineno+1 for name in added}}
    check("new_code_no_dynamic_eval_or_import",not forbidden_dynamic_calls)
    check("original_theory_exact",constant(pa,"THEORY_ORIGINAL")==constant(ca,"THEORY_ORIGINAL"))
    check("v24_theory_exact",constant(pa,"THEORY_V24")==constant(ca,"THEORY_V24"))
    check("estimator_registry_seal_exact",constant(pa,"_TLOG_REGISTRY_SHA256")==constant(ca,"_TLOG_REGISTRY_SHA256"))
    ga,gb=global_assignments(pa),global_assignments(ca)
    changed_globals=sorted(k for k in ga if ga[k]!=gb.get(k))
    details["changed_global_assignments"]=changed_globals
    check("no_scientific_global_assignment_change",not (set(changed_globals)-{"VERSION","_TLOG_SOURCE_SEAL_SHA256","_TLOG_SECTION_SHA256","V30_ROUTES","V30_EXTENSION_SELFTESTS"}))
    base_routes,new_routes=route_mutations(pa),route_mutations(ca)
    details["route_table_mutations"]={"old_registrations_preserved":all(new_routes.get(k)==v for k,v in base_routes.items()),"repeated":{str(k):len(v) for k,v in new_routes.items() if len(v)>1},"new":list(map(str,new_routes.keys()-base_routes.keys()))}
    check("old_route_registrations_exact",details["route_table_mutations"]["old_registrations_preserved"])
    check("no_multiple_assignments_same_route",not details["route_table_mutations"]["repeated"])
    details["route_subscript_assignments"]={"parent":route_subscript_assignments(pa),"candidate":route_subscript_assignments(ca)}
    check("no_route_table_mutation_after_definition",route_subscript_assignments(ca)==0)
    check("only_main_guard",sum(isinstance(n,ast.If) and ast.dump(n.test)==ast.dump(ast.parse("__name__ == '__main__'",mode="eval").body) for n in ca.body)==1)
    b=candidate.read_bytes(); matches=list(re.finditer(rb"(?m)^_TLOG_SOURCE_SEAL_SHA256 = '([0-9a-f]{64})'\n",b))
    seal_ok=False
    if len(matches)==1:
        a,z=matches[0].span(1)
        seal_ok=hashlib.sha256(b[:a]+b"0"*64+b[z:]).hexdigest()==matches[0][1].decode()
    check("source_seal_independently_verified",seal_ok)
    marked=list(re.finditer(rb"(?m)^# === BEGIN TLOG (.+?) ===\n",b))
    declared=constant(ca,"_TLOG_SECTION_SHA256")
    actual={}
    for m in marked:
        label=m.group(1).decode()
        end_marker=("# === END TLOG "+label+" ===").encode()
        end=b.index(end_marker,m.end())
        actual[label]=hashlib.sha256(b[m.end():end]).hexdigest()
    details['section_hash_diagnostic']={'expected':len(declared),'markers':len(marked),'ends':len(actual),'raw_section_hashes_match':sum(actual[k]==declared.get(k) for k in actual)}
    check("section_inventory_complete",set(actual)==set(declared))
    check("independent_section_hashes",actual==declared)
    with tempfile.TemporaryDirectory(prefix="s83_independent_") as td:
        t=pathlib.Path(td)
        cdir=t/"cand"; pdir=t/"parent"; cdir.mkdir(); pdir.mkdir()
        cp=cdir/candidate.name; pp=pdir/parent.name
        shutil.copyfile(candidate,cp); shutil.copyfile(parent,pp)
        # Same paths available, but each source directory isolated; no data in source.
        csv=t/"signal.csv"
        csv.write_text("i,x,y\n"+"".join(f"{i},{0.01*i+__import__('math').sin(i*0.2):.17g},{__import__('math').cos(i*0.17):.17g}\n" for i in range(256)),encoding="utf-8")
        bad=t/"bad.csv"; bad.write_text("i,x\n0,a\n1,3\n",encoding="utf-8")
        prospect=t/"prefix.json"; prospect.write_text(json.dumps({"values":[__import__('math').sin(i*0.14)+i/100 for i in range(96)],"cutoff":64,"route":"battery","backend":"f3","order":"ordered_time"}))
        def run(src,*params):
            env={**os.environ,"PYTHONNOUSERSITE":"1","OPENBLAS_NUM_THREADS":"1","OMP_NUM_THREADS":"1","PYTHONDONTWRITEBYTECODE":"1"}
            return subprocess.run([sys.executable,str(src),*map(str,params)],cwd=src.parent,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=120)
        def jsonout(src,params):
            r=run(src,*params); assert r.returncode==0,r.stderr[-400:]; return strict_json(r.stdout)
        tlogreport=jsonout(cp,["--verify"])
        details["verify"]=tlogreport
        check("verify_exit0_standalone",tlogreport.get("full_source_seal",{}).get("verified") is True and tlogreport.get("monolith_sha256")==digest(cp))
        check("verify_sections_theory_registry",all(tlogreport.get(k) is True for k in ("sections_verified","theory_verified","registry_verified","f3_registry_shared")))
        caps=jsonout(cp,["--capabilities"]); oldcaps=jsonout(pp,["--capabilities"])
        newroute=sorted(set(caps["registered_routes"])-set(oldcaps["registered_routes"]))
        details["registered_routes"]={"parent":oldcaps["registered_routes"],"candidate":caps["registered_routes"],"new":newroute}
        check("all_parent_routes_retained",set(oldcaps["registered_routes"])<=set(caps["registered_routes"]))
        helpall=run(cp,"--help-all")
        check("help_all_routes_listed",helpall.returncode==0 and all(x in helpall.stdout for x in caps["registered_routes"]))
        check("help_all_new_routes_listed",all(x in helpall.stdout for x in newroute))
        for route in newroute:
            r=run(cp,route,"--help")
            details["help "+route]=r.stdout
            check("new_route_help "+route,r.returncode==0 and bool(r.stdout.strip()))
        for name,par in [
            ("native_qualify",["--input",csv,"--column","x","--axis-kind","index","--qualify"]),
            ("native_battery",["--qualified-battery","--input",csv,"--column","x","--order","ordered_time"]),
            ("f3_battery",["--qualified-battery","--input",csv,"--column","x","--order","unordered","--backend","f3"]),
            ("f3_cloud",["--s80-f3-cloud","--input",csv,"--columns","x,y","--order","unordered"]),
            ("prospective",["--prospective","--input",prospect]),
        ]:
            try:
                old=jsonout(pp,par); new=jsonout(cp,par)
                check("parity_"+name,canonical(old)==canonical(new))
            except Exception as e:
                check("parity_"+name,False); details["parity_error_"+name]=str(e)
        for name,par in [
            ("native",["--input",t/"missing.csv","--column","x","--axis-kind","index","--qualify"]),
            ("cloud",["--s80-f3-cloud","--input",t/"missing.csv","--columns","x,y","--order","unordered"]),
            ("f3",["--f3",t/"missing.csv","--control","x","--targets","y"]),
            ("malformed",["--s80-f3-cloud","--input",bad,"--columns","i,x","--order","unordered"]),
        ]:
            r=run(cp,*par)
            check("invalid_"+name,r.returncode!=0 and "Traceback" not in r.stderr)
        source_sha=digest(cp); csv_sha=digest(csv)
        hard=t/"hard.csv"; os.link(csv,hard)
        sym=t/"sym.csv"; sym.symlink_to(csv)
        for name,target in [("identity",csv),("hardlink",hard),("symlink",sym),("source",cp)]:
            r=run(cp,"--s80-f3-cloud","--input",csv,"--columns","x,y","--order","unordered","--output",target)
            check("alias_"+name,r.returncode!=0 and "Traceback" not in r.stderr and digest(csv)==csv_sha and digest(cp)==source_sha)
        # Confirm no external source copied into isolated candidate folder.
        check("source_standalone_only",sorted(x.name for x in cdir.iterdir())==[cp.name])
    report["passed"]=sum(checks.values()); report["total"]=len(checks)
    report["all_passed"]=all(checks.values())
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:report[k] for k in ["passed","total","all_passed"]}))
    return 0 if report["all_passed"] else 1

if __name__=="__main__": raise SystemExit(main())
