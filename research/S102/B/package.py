from pathlib import Path
import hashlib,zipfile
p=Path(__file__).parent
names=["PROTOCOL.md","contract.py","run.py","PRE_EXECUTION.sha256","test_integration.py","INTEGRATION.json","AUDIT.json","AUDIT_REPLAY.json","RESULTS.json","REPLAY.json","PROTOCOL_R1.md","audit_boundary.py","PRE_R1.sha256","BOUNDARY_R1.json","summarize.py","SUMMARY.json","README_S102_B.md","package.py"]
assert (p/"RESULTS.json").read_bytes()==(p/"REPLAY.json").read_bytes()
assert (p/"AUDIT.json").read_bytes()==(p/"AUDIT_REPLAY.json").read_bytes()
manifest="".join(f"{hashlib.sha256((p/n).read_bytes()).hexdigest()}  {n}\n" for n in names)
(p/"MANIFEST.sha256").write_text(manifest)
with zipfile.ZipFile(p/"S102_B_Conditional_Resolution_Public.zip","w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for n in names+["MANIFEST.sha256"]:
        z.write(p/n,n)
with zipfile.ZipFile(p/"S102_B_Conditional_Resolution_Public.zip") as z:
    assert z.testzip() is None
    for line in manifest.splitlines():
        digest, n=line.split("  ",1)
        assert hashlib.sha256(z.read(n)).hexdigest()==digest
print(len(names),"payloads",hashlib.sha256((p/"S102_B_Conditional_Resolution_Public.zip").read_bytes()).hexdigest())
