from pathlib import Path
import zipfile,hashlib
p=Path(__file__).resolve().parent
names=['README_FR.md','protocol.json','study.py','GEL.sha256','protocol_R1.json','study_R1.py','GEL_R1.sha256','results.json','results_R1.json','summary.json','audit.py','audit.json','AUDIT_GEL.sha256','replay.json','plot.py','S106_C_identifiabilite.png','S106_C_identifiabilite.svg','environment.txt','run.log','run_R1.log','pack.py']
sha=lambda b:hashlib.sha256(b).hexdigest()
manifest=''.join(sha((p/n).read_bytes())+'  '+n+'\n' for n in sorted(names))
(p/'SHA256SUMS.txt').write_text(manifest)
names.append('SHA256SUMS.txt')
zname=p/'S106_C_Dimensional_Identifiability_Public.zip'
with zipfile.ZipFile(zname,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for n in sorted(names):
        i=zipfile.ZipInfo(n,(2027,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,(p/n).read_bytes(),compresslevel=9)
with zipfile.ZipFile(zname) as z:
    assert z.testzip() is None
    assert set(z.namelist())==set(names)
    assert all(z.read(n)==(p/n).read_bytes() for n in names)
print(zname.name,zname.stat().st_size,sha(zname.read_bytes()),len(names))
