import pathlib,hashlib,zipfile
p=pathlib.Path(__file__).resolve().parent
names='README_FR.md protocol.json fetch.py study.py GEL.sha256 train_seal.json TRAIN_SEAL.sha256 sources.json results.json audit.py AUDIT_GEL.sha256 audit.json replay.json environment.txt requirements.txt train.log test.log convert_local_csv.py test_csv.py csv_test.json pack.py'.split()
files={n:(p/n).read_bytes() for n in names}
files['SHA256SUMS.txt']=''.join(f'{hashlib.sha256(b).hexdigest()}  {n}\n' for n,b in sorted(files.items())).encode()
(p/'SHA256SUMS.txt').write_bytes(files['SHA256SUMS.txt'])
out=p/'S107_C_OptDigits_Static_Geometry_Public.zip'
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for n,b in sorted(files.items()):
  i=zipfile.ZipInfo(n,(2027,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,b)
with zipfile.ZipFile(out) as z:assert z.testzip() is None and set(z.namelist())==set(files) and all(z.read(n)==b for n,b in files.items())
print(out.name,out.stat().st_size,len(files),hashlib.sha256(out.read_bytes()).hexdigest())
