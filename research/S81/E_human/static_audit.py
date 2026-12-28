"""Inventory and conservative AST indicators of a standalone TLog candidate."""
import ast, collections, csv, hashlib, json, pathlib, re, sys
source = pathlib.Path(sys.argv[1])
dest = pathlib.Path(sys.argv[2])
dest.mkdir(parents=True, exist_ok=True)
raw = source.read_bytes()
code = raw.decode('utf-8')
lines = code.splitlines()
tree = ast.parse(code)
sections = []
for i,line in enumerate(lines,1):
    match = re.match(r'# === BEGIN TLOG (.+) ===$',line)
    if match:
        sections.append(dict(section=match.group(1),start=i,end=None))
    match = re.match(r'# === END TLOG (.+) ===$',line)
    if match:
        assert sections[-1]['section']==match.group(1)
        sections[-1]['end']=i
assert len(sections)==21 and all(s['end'] for s in sections)
def section_at(i):
    return next((s['section'] for s in sections if s['start']<=i<=s['end']),'HEADER/FOOTER')
defs=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]
names=collections.Counter(n.name for n in defs)
all_names=set(names)
loads=collections.Counter(n.id for n in ast.walk(tree) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load))
functions=[]
edges=[]
for n in defs:
    body=list(ast.walk(n))
    called=sorted({x.func.id for x in body if isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id in all_names})
    for callee in called: edges.append([n.name,callee,section_at(n.lineno),section_at(next(d.lineno for d in defs if d.name==callee))])
    params=[]
    if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
        params=[x.arg for x in n.args.posonlyargs+n.args.args+n.args.kwonlyargs]
    # conservative lexical candidates, excludes dynamic use and aliases
    local_loads={x.id for x in body if isinstance(x,ast.Name) and isinstance(x.ctx,ast.Load)}
    functions.append(dict(section=section_at(n.lineno),name=n.name,kind=type(n).__name__,line=n.lineno,end=n.end_lineno,length=n.end_lineno-n.lineno+1,has_docstring=bool(ast.get_docstring(n)),internal_load_count=loads[n.name],unused_parameter_candidates=';'.join(x for x in params if x not in local_loads),direct_calls=';'.join(called)))
for s in sections:
    f=[v for v in functions if v['section']==s['section']]
    text=lines[s['start']-1:s['end']]
    s.update(lines=len(text),top_level_defs=len(f),docstrings=sum(v['has_docstring'] for v in f),long_lines=sum(len(x)>100 for x in text),semicolon_lines=sum(';' in x and not x.strip().startswith('#') for x in text),longest_line=max(map(len,text)),outgoing_sections=sorted({e[3] for e in edges if e[2]==s['section'] and e[3]!=e[2]}))
imports=sorted({a.name.split('.')[0] for n in ast.walk(tree) if isinstance(n,ast.Import) for a in n.names}|{(n.module or '').split('.')[0] for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)})
def output_csv(file, rows):
    with (dest/file).open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)
output_csv('functions.csv',functions)
output_csv('dependency_edges.csv',[dict(zip(('caller','callee','caller_section','callee_section'),e)) for e in edges])
report=dict(source=source.name,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),line_count=len(lines),sections=sections,imports=imports,top_level_defs=len(defs),duplicate_defs={k:v for k,v in names.items() if v>1},no_internal_load=[v['name'] for v in functions if v['internal_load_count']==0],unused_parameter_candidates=[dict(name=v['name'],line=v['line'],parameters=v['unused_parameter_candidates']) for v in functions if v['unused_parameter_candidates']],direct_call_edges=len(edges),limitations='AST names only, not runtime reachability; no-load can be public API; lexical semicolons and long lines can include strings/docstrings; parameter candidates are not verified bugs.')
(dest/'static.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(json.dumps({k:report[k] for k in ('sha256','line_count','top_level_defs','duplicate_defs','imports','direct_call_edges')},indent=2))
