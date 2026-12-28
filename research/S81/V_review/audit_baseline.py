"""Independent static baseline and design audit; run from s81 directory."""
import ast, hashlib, json
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
def sha(x):return hashlib.sha256(x).hexdigest()
def parse(p):
 t=p.read_text(); a=ast.parse(t)
 assigns={}
 for n in a.body:
  if isinstance(n,ast.Assign) and isinstance(n.value,ast.Constant):
   for v in n.targets:
    if isinstance(v,ast.Name):assigns[v.id]=n.value.value
 f=[x for x in ast.walk(a) if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))]
 return t,a,assigns,f
pa=ROOT/'root'/'TLog_V3_2_5_Universel_Candidate.py'
pb=ROOT/'root'/'TLog_V3_2_6_Universel_Candidate.py'
a,b=[parse(p) for p in (pa,pb)]
assert sha(pa.read_bytes())=='e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc'
assert sha(pb.read_bytes())=='0165f55e785885c918767c5fb1de9d397d46f2832e40a0f13d13eb947437b636'
theory={}
for k,f in [('THEORY_ORIGINAL','TLog_Theorie_Originale.txt'),('THEORY_V24','TLog_Theorie_V24.txt')]:
 raw=(ROOT/'root'/'stage'/'theory'/f).read_bytes()
 aa,bb=a[2][k].encode(),b[2][k].encode()
 assert aa==bb==raw,(k,sha(aa),sha(bb),sha(raw))
 theory[k]=sha(raw)
funct=lambda f:{x.name:ast.dump(x,include_attributes=False) for x in f if x.col_offset==0}
old,new=map(lambda q:funct(q[3]),(a,b))
changes=[k for k in sorted(set(old)&set(new)) if old[k]!=new[k]]
added=sorted(set(new)-set(old)); removed=sorted(set(old)-set(new))
# AST number of positional arguments, function source span and duplicate top-level name.
ranked=sorted([(f.end_lineno-f.lineno+1,f.name,f.lineno,len(f.args.args)+len(f.args.kwonlyargs)) for f in b[3] if f.col_offset==0],reverse=True)
dups={k:v for k,v in Counter(f.name for f in b[3] if f.col_offset==0).items() if v>1}
out={
 'baseline_sha':sha(pb.read_bytes()),'theories':theory,'v325_to_v326':{'added':added,'changed':changes,'removed':removed},
 'static':{'lines':len(b[0].splitlines()),'total_functions':len(b[3]),'top_level_functions':len(new),'duplicates_top_level':dups,'largest_functions':ranked[:20],'source_lines_over_120':sum(len(s)>120 for s in b[0].splitlines())},
 'limitations':'AST comparisons do not prove behavior or scientific validity; no reserved data consulted.'
}
dest=ROOT/'review'/'BASELINE_AUDIT.json'
dest.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(out,ensure_ascii=False,indent=2))
