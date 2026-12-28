"""Independently verify E inventory spans and review recorded CLI assertions."""
import ast,csv,json
from pathlib import Path
from common_audit import sha,write,load
ROOT=Path(__file__).resolve().parents[1];d=ROOT/'E';source=ROOT/'root'/'TLog_V3_2_6_Universel_Candidate.py'
a=ast.parse(source.read_text())
defs={n.name:n for n in a.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
rows=list(csv.DictReader((d/'functions.csv').open()));assert len(rows)==len(defs)
for r in rows:
 n=defs[r['name']];assert int(r['line'])==n.lineno and int(r['end'])==n.end_lineno and int(r['length'])==n.end_lineno-n.lineno+1
edges=list(csv.DictReader((d/'dependency_edges.csv').open()))
for r in edges:
 n=defs[r['caller']]
 assert r['callee'] in defs and any(isinstance(c,ast.Call) and isinstance(c.func,ast.Name) and c.func.id==r['callee'] for c in ast.walk(n))
assert len(edges)==len({(x['caller'],x['callee']) for x in edges})
dyn=load(d/'dynamic.json');assert dyn['source_sha256']==sha(source.read_bytes())
for x in dyn['results']:
 if 'expected_rc' in x: assert x['expected_rc_match']==(x['expected_rc']==x['returncode'])
extra=load(d/'extra_cli.json')
out={'static_span_rows_verified':len(rows),'call_edges_checked':len(edges),'recorded_cli_invocations':len(dyn['results']),'help_invocations':sum('help' in r['label'] for r in dyn['results']),'recorded_nonmatching_rc':[r['label'] for r in dyn['results'] if r.get('expected_rc_match') is False],'extra_cli':{k:{'rc':v['returncode'],'stdout_bytes':v['stdout_bytes'],'json':v['strict_json']} for k,v in extra.items()},'scope':'Independent AST verification and consistency review of E runtime records; candidate independently re-executed elsewhere. Not a full independent rerun of 53 CLI calls.'}
write(ROOT/'review'/'E_AUDIT.json',out);print(json.dumps(out,indent=2))
