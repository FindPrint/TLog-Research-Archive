import hashlib, pathlib, zipfile
P=pathlib.Path(__file__).resolve().parent
names=['SOURCE.md','protocol.json','run_s84c.py','dev/dev_summary.json','dev/frozen.json','PRE_HELD.sha256','held/results.json','audit_s84c.py','audit.json','REPORT.md','REPLAY.md','make_archive.py']
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
(P/'MANIFEST.sha256').write_text(''.join(f'{h(P/n)}  {n}\n' for n in names))
dest=P/'S84_C_Experimental_Scale_Public.zip'
with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for n in names+['MANIFEST.sha256']:
    b=(P/n).read_bytes()
    i=zipfile.ZipInfo(n,date_time=(2026,12,29,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED
    z.writestr(i,b,compresslevel=9)
with zipfile.ZipFile(dest) as z:
 assert z.testzip() is None and len(z.namelist())==len(names)+1
 for l in z.read('MANIFEST.sha256').decode().splitlines():
    s,n=l.split('  ',1);assert hashlib.sha256(z.read(n)).hexdigest()==s
print(dest.name,dest.stat().st_size,h(dest))
