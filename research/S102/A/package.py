import pathlib,hashlib,zipfile
P=pathlib.Path(__file__).resolve().parent
items=['README_S102_A.md','AUDIT_FR.md','PROTOCOL.md','PRE_EXECUTION.sha256','build_candidate.py','TLog_V3_4_4_Universel_Candidate.py','VERIFY.json','UNIFIED.json','UNIFIED.log','SELFTEST.json','SELFTEST.log','test_regression.py','REGRESSION.json','REGRESSION_ALLFIELDS_FIRST.json','REGRESSION_ORIGINAL.json','REGRESSION.log','WITNESS_V343.json','fixture.csv','CLI_RESULT.json','CLI_PARENT_RESULT.json','CLI_AUDIT.json','audit_cli.py','CLI_AUDIT.log','CLI_PARENT.log','CLI.log','package.py']
manifest=''.join(f'{hashlib.sha256((P/f).read_bytes()).hexdigest()}  {f}\n' for f in items)
(P/'MANIFEST.sha256').write_text(manifest)
out=P/'S102_A_Loupe_Reference_Resolution_Public.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for f in items+['MANIFEST.sha256']:
  info=zipfile.ZipInfo(f,date_time=(2026,12,31,0,0,0))
  info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,(P/f).read_bytes())
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 for line in manifest.splitlines():
  sha,f=line.split('  ');assert hashlib.sha256(z.read(f)).hexdigest()==sha
print(out, len(items),out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
