from pathlib import Path
import zipfile,hashlib
R=Path(__file__).resolve().parent
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files=sorted(p for p in R.rglob('*') if p.is_file() and p.name not in {'ising','MANIFEST.sha256'} and '__pycache__' not in p.parts and p.suffix not in {'.zip','.tmp'})
manifest=R/'MANIFEST.sha256'
manifest.write_text(''.join(f'{digest(p)}  {p.relative_to(R).as_posix()}\n' for p in files))
out=R/'S101_B_State_Matched_Ising_Public.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
    for p in files+[manifest]:
        zi=zipfile.ZipInfo(p.relative_to(R).as_posix(),date_time=(1980,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED
        z.writestr(zi,p.read_bytes(),compresslevel=7)
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    for p in files+[manifest]:assert hashlib.sha256(z.read(p.relative_to(R).as_posix())).hexdigest()==digest(p)
print(len(files),'payloads',out.stat().st_size,digest(out))
