"""Package evidence only; candidate is delivered separately as a single .py."""
import hashlib,json,pathlib,re,zipfile
P=pathlib.Path(__file__).resolve().parent
x=json.loads((P/'UNIFIED.json').read_text());y=json.loads((P/'SELFTEST_ALL.json').read_text());v=json.loads((P/'VERIFY.json').read_text());r=json.loads((P/'REGRESSION.json').read_text());s=json.loads((P/'legacy_regression/external_tests.json').read_text());q=json.loads((P/'legacy_regression/s94_regression_tests.json').read_text()); assert x['all_passed'] and y['all_passed'] and v['sections_verified'] and v['theory_verified'] and v['registry_verified'] and r['passed']==r['total'] and s['all_passed'] and q['all_passed'];assert (P/'REGRESSION.json').read_bytes()==(P/'REGRESSION_REPLAY.json').read_bytes()
def count(w):return w['fast']['total']+w['f3']['total']+sum(a['result']['total'] for a in w['extensions'].values())+(w['native']['total'] if 'native' in w else 0)
meta={'scope':'software_only_no_physical_validation','candidate_sha256':v['monolith_sha256'],'original_sha256':v['parent_sha256'],'unified':count(x),'all_native_and_unified':count(y),'external_assertions':r['total'],'external_exact_replay':True,'legacy_s95_assertions':s['total'],'legacy_s94_assertions':q['total'],'root_independent_c4_audit_assertions':268,'root_audit_packaged_separately':True,'historical_loupe_scope':'separate unresolved issue, no adoption or change'};print(meta);(P/'SUMMARY.json').write_text(json.dumps(meta,indent=2,sort_keys=True)+'\n')
files=[P/name for name in ['README_S101_D.md','GUIDE_C4_FR.md','QUALIFICATION_DERIVES_FR.md','SUMMARY.json','VERIFY.json','UNIFIED.json','UNIFIED.stderr','SELFTEST_ALL.json','SELFTEST_ALL.stderr','AST_AUDIT.json','REGRESSION.json','REGRESSION_REPLAY.json','REGRESSION.log','REGRESSION_REPLAY.log','HISTORICAL_LOUPE.json','build_candidate.py','audit_ast.py','test_c4_proxy.py','historical_loupe_witness.py','package_public.py']];files.extend(sorted(f for f in (P/'legacy_regression').iterdir() if f.is_file() and f.suffix in {'.py','.json','.log','.txt'})); payload={p.relative_to(P).as_posix():p.read_bytes() for p in files}; payload={name:(re.sub(rb'/workspace/scratch/[^/\\\s:]+/',b'REPLAY_ROOT/',data) if name.endswith(('.log','.stderr')) else data) for name,data in payload.items()};manifest=''.join(f'{hashlib.sha256(data).hexdigest()}  {name}\n' for name,data in payload.items());(P/'MANIFEST.sha256').write_text(manifest);payload['MANIFEST.sha256']=manifest.encode()
out=P/'S101_D_H8_C4_Metrology_Public.zip'
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for name,data in payload.items():
  info=zipfile.ZipInfo(name,(2026,12,31,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,data,compresslevel=9)
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 for line in z.read('MANIFEST.sha256').decode().splitlines():
  sha,name=line.split('  ',1);assert hashlib.sha256(z.read(name)).hexdigest()==sha
print('ARCHIVE',len(payload),out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
