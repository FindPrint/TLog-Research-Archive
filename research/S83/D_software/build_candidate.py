"""Build exactly one standalone V3.3 source from sealed V3.2.7 + two source sections.

This is a build-time script, not a runtime wrapper. Numerical/predictive
legacy functions stay in their original static sections. The only dispatcher
and selftest registration tables are constructed once at end-of-module.
"""
from pathlib import Path
import hashlib
import ast
import re

ROOT = Path(__file__).resolve().parent
SRC = ROOT.parent / "shared" / "TLog_V3_2_7_Universel_Candidate.py"
DST = ROOT / "TLog_V3_3_0_Universel_Candidate.py"
WANT = "c4e57f77765be01bc916511a8594363372b2fee77524cb815d8f1f5c23a5bdd7"
PARENT = SRC.read_bytes()
assert hashlib.sha256(PARENT).hexdigest() == WANT
text = PARENT.decode("utf-8")
tree = ast.parse(text)
lines = text.splitlines(keepends=True)
routes, tests, removed = {}, {}, []
for n in tree.body:
    if isinstance(n, ast.Assign):
        assert len(n.targets) == 1 or not any(
            isinstance(t,ast.Name) and t.id in ("V30_ROUTES","V30_EXTENSION_SELFTESTS")
            for t in n.targets
        )
        target = n.targets[0]
        if isinstance(target,ast.Name) and target.id == "V30_ROUTES":
            assert isinstance(n.value,ast.Dict)
            for k,v in zip(n.value.keys,n.value.values):
                routes[ast.literal_eval(k)] = ast.unparse(v)
            removed.append((n.lineno,n.end_lineno))
        elif isinstance(target,ast.Subscript) and isinstance(target.value,ast.Name):
            name = target.value.id
            if name in ("V30_ROUTES","V30_EXTENSION_SELFTESTS"):
                d = routes if name == "V30_ROUTES" else tests
                key = ast.literal_eval(target.slice)
                assert key not in d, key
                d[key] = ast.unparse(n.value)
                removed.append((n.lineno,n.end_lineno))
    elif isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name) and n.target.id == "V30_EXTENSION_SELFTESTS":
        assert isinstance(n.value,ast.Dict) and not n.value.keys
        removed.append((n.lineno,n.end_lineno))
assert len(removed)==23, removed
for a,b in reversed(removed):
    del lines[a-1:b]
text = "".join(lines)
def replace(old,new):
    global text
    assert text.count(old)==1, old[:100]
    text=text.replace(old,new,1)
# Version, lineage, user-facing docs/inventory only.
replace('TLog V3.2.7-candidate-s81 — outil universel moderne, statique et autonome.',
        'TLog V3.3.0-candidate-s83 — outil universel moderne, statique et autonome.')
replace('S81 : ergonomie CLI, erreurs de lecture explicites, guide intégré ; paramètres scientifiques inchangés.',
        'S81 : ergonomie CLI, erreurs de lecture explicites, guide intégré.\nS83 : prétraitement affine qualifié et calibration scalaire conditionnelle, tous deux optionnels.\nLeur utilisation n’est ni une décision physique ni une modification automatique de T_log.')
replace('  20 géométrie F3 non ordonnée, opt-in. Les valeurs F1/F2/F3 ne sont pas',
        '  20 géométrie F3 non ordonnée, opt-in ; 21 prétraitement qualifié ;\n  22 calibration conditionnelle du flot ; 23 table d’interfaces unique.\n  Les deux nouvelles fonctions publiques sont detrend_series et calibrate_scalar_flow.\n  --detrend --help ; --calibrate-flow --help. Aucun chaînage automatique :\n  la calibration exige le couplage brut positif, jamais un résidu ou T_log.\n  Les valeurs F1/F2/F3 ne sont pas')
replace('VERSION = "3.2.7-candidate-s81"',
        f'VERSION = "3.3.0-candidate-s83"\nS83_PARENT_SHA256 = "{WANT}"')
replace('"distribution": "universal_modern_S81_candidate"',
        '"distribution": "universal_modern_S83_candidate"')
replace('"parent_sha256": S81_PARENT_SHA256,',
        '"parent_sha256": S83_PARENT_SHA256,\n        "s81_previous_parent_sha256": S81_PARENT_SHA256,')
replace('# Routes extension convention: callable(list[str]) -> int. Extensions register\n# themselves before the final __main__ guard, and may register a self-test callable.',
        '# Routes use callable(list[str]) -> int. The complete, static registration\n# table is defined once after all function definitions, in section 23.')
replace('        "registered_routes": sorted(V30_ROUTES),',
        '''        "controlled_preprocessing": {
            "entrypoints": ["--detrend"],
            "functions": ["detrend_series", "detrend_request"],
            "meaning": "explicit optional affine trend/residual with original slots, past-only or retrospective; no physical diagnosis",
            "nulls": "user-supplied transforms only; no calibrated p-value",
        },
        "conditional_flow_calibration": {
            "entrypoints": ["--calibrate-flow"],
            "functions": ["calibrate_scalar_flow"],
            "meaning": "positive measured coupling and independently declared D anchors; train-only fit plus held-out declared criteria; not a universal law",
            "physical_qualification": "NOT_ESTABLISHED",
            "automatic_chaining": False,
        },
        "registered_routes": sorted(V30_ROUTES),''')
replace('                "Les sorties ne certifient ni régime, ni causalité. Les scores F1/F2/F3 ne sont pas interchangeables.\\n"',
        '''                "7. --detrend --help : option brute/tendance/résidu (affine, support commun explicite).\\n"
                "   --detrend --input request.json (schéma tlog-detrend-v1).\\n"
                "8. --calibrate-flow --input calibration.json (schéma tlog-flow-calibration-v1).\\n"
                "   Requires raw positive scalar coupling and external D anchors; no automatic chaining.\\n"
                "Les sorties ne certifient ni régime, ni causalité. Les scores F1/F2/F3 ne sont pas interchangeables.\\n"''')
replace('# Les extensions lisibles de V3.0 sont ajoutées ici, avant le garde final.',
        '# Sections de calcul statiques : toutes les interfaces sont enregistrées en section 23.')
guard = '\nif __name__ == "__main__":\n    raise SystemExit(main())\n'
assert text.endswith(guard)
text=text[:-len(guard)]
routes.update({"--detrend":"_v33_detrend_cli","--calibrate-flow":"_v33_flow_cli"})
tests.update({"V33_controlled_preprocessing":"_v33_detrend_selftest",
              "V33_conditional_flow_calibration":"_v33_flow_selftest"})
table = '''
# === BEGIN TLOG 23 TABLE_UNIQUE_DES_INTERFACES ===
# Extending the toolkit requires one explicit entry here. No runtime wrapping,
# replacement or source loading: every callable is defined statically above.
V30_ROUTES: Dict[str, Callable[[List[str]], int]] = {
'''
table += "".join(f"    {k!r}: {v},\n" for k,v in routes.items())+"}\n\n"
table += "V30_EXTENSION_SELFTESTS: Dict[str, Callable[[], Any]] = {\n"
table += "".join(f"    {k!r}: {v},\n" for k,v in tests.items())+"}\n"
table += "# === END TLOG 23 TABLE_UNIQUE_DES_INTERFACES ===\n"
text += "\n"+(ROOT/"section21.pyfrag").read_text()+"\n"+(ROOT/"section22.pyfrag").read_text()+"\n"+table+guard
# Seal all sections plus the entire source (only self-reference zeroed).
b = text.encode("utf-8")
labels = re.findall(rb"(?m)^# === BEGIN TLOG ([^\r\n]+) ===\n",b)
ends = re.findall(rb"(?m)^# === END TLOG ([^\r\n]+) ===\n",b)
assert labels==ends and len(labels)==24
entries={}
for label in labels:
    start=b"# === BEGIN TLOG "+label+b" ===\n"
    end=b"# === END TLOG "+label+b" ===\n"
    assert b.count(start)==b.count(end)==1
    a=b.index(start)+len(start); e=b.index(end)
    entries[label.decode()]=hashlib.sha256(b[a:e]).hexdigest()
map_before=re.search(r"_TLOG_SECTION_SHA256 = \{\n.*?\n\}",text,flags=re.S)
assert map_before
digest_dict="_TLOG_SECTION_SHA256 = {\n"+"".join(f"    {k!r}: {v!r},\n" for k,v in entries.items())+"}"
text=text[:map_before.start()]+digest_dict+text[map_before.end():]
b=text.encode("utf-8")
m=list(re.finditer(rb"(?m)^_TLOG_SOURCE_SEAL_SHA256 = '([0-9a-f]{64})'\n",b));assert len(m)==1
a,e=m[0].span(1)
digest=hashlib.sha256(b[:a]+b"0"*64+b[e:]).hexdigest().encode("ascii")
b=b[:a]+digest+b[e:]
ast.parse(b.decode("utf-8"))
DST.write_bytes(b)
# Audit all existing top-level function ASTs; expected changes only in manifest,
# capabilities, and main help. No numerical functions modified.
old={n.name:ast.dump(n,include_attributes=False) for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
newtree=ast.parse(b.decode("utf-8"))
new={n.name:ast.dump(n,include_attributes=False) for n in newtree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
assert not(set(old)-set(new))
changed=sorted(k for k in old if old[k]!=new[k])
assert changed==["main","v25_manifest","v30_capabilities"],changed
import json
report={
    "parent_sha256":WANT,"output_sha256":hashlib.sha256(b).hexdigest(),
    "candidate_bytes":len(b),"candidate_lines":len(text.splitlines()),
    "sections":len(entries),"full_source_seal":digest.decode(),
    "old_top_level_functions":len(old),"old_functions_unchanged":len(old)-len(changed),
    "old_functions_changed":changed,"new_top_level_functions":sorted(set(new)-set(old)),
    "registration_assignments_removed":len(removed),"central_routes":list(routes),"central_tests":list(tests),
}
(ROOT/"build_audit.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
print(json.dumps(report,indent=2))
