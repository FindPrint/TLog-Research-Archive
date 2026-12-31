from pathlib import Path
import hashlib,zipfile,json
p=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x.read_bytes()).hexdigest()
def manifest(root,things,name='MANIFEST.sha256'):
    things=sorted(things,key=str)
    assert len(things)==len(set(things)) and all(x.is_file() for x in things)
    out=root/name;out.write_text(''.join(f'{sha(x)}  {x.relative_to(root).as_posix()}\n' for x in things))
    return out
raw=list(p.glob('raw/*/*.csv')); assert len(raw)==96
assert (p/'COMBINE.log').read_text().count('replay exact ')==4
main=raw+list(p.glob('summary*.csv'))+list(p.glob('aggregate*.csv'))+list(p.glob('replay_*.csv'))+[p/name for name in ['README_S100_A.md','PROTOCOL_A.md','PRE_EXECUTION.sha256','PLAN.csv','ising.cpp','run.py','audit.py','decomp.py','pack.py','report.py','AUDIT.json','SEED_AUDIT.json','ENDPOINT_DECOMPOSITION.json','DEV.log','CAL.log','HELD.log','COMBINE.log','RUNTIME.txt']]
ext=p/'extension_D4_L20'; ext_raw=list(ext.glob('raw/*/*.csv')); assert len(ext_raw)==6
assert (ext/'EXTENSION.log').read_text().count('replay exact ')==1
ext_paths=ext_raw+list(ext.glob('summary*.csv'))+list(ext.glob('aggregate*.csv'))+list(ext.glob('replay_*.csv'))+[ext/name for name in ['PROTOCOL_EXTENSION.md','PRE_EXECUTION.sha256','PLAN.csv','ising.cpp','run.py','AUDIT.json','EXTENSION.log']]
ext_manifest=manifest(ext,ext_paths)
paths=main+ext_paths+[ext_manifest]
mp=manifest(p,paths)
out=p/'S100_A_Larger_Critical_Ising_Public.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
    for x in sorted(paths+[mp]):
        info=zipfile.ZipInfo(x.relative_to(p).as_posix(),(2026,12,31,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16
        z.writestr(info,x.read_bytes())
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    assert set(z.namelist())=={x.relative_to(p).as_posix() for x in paths+[mp]}
    for line in z.read('MANIFEST.sha256').decode().splitlines():
        h,n=line.split('  ',1);assert hashlib.sha256(z.read(n)).hexdigest()==h
print(json.dumps({'file':out.name,'bytes':out.stat().st_size,'sha256':sha(out),'manifest_payloads':len(paths),'crc':'OK'}))
