from pathlib import Path
import hashlib, zipfile
p=Path(__file__).parent
names=["PROTOCOL.md","run.py","PRE_EXECUTION.sha256","DEV_CAL.json","HELD.json","REPLAY_DEV_CAL.json","REPLAY_HELD.json","summarize.py","SUMMARY.json","PROTOCOL_R1.md","r1.py","PRE_R1.sha256","R1.json","R1_REPLAY.json","README_S103_B.md","package.py"]
for pair in (("DEV_CAL.json","REPLAY_DEV_CAL.json"),("HELD.json","REPLAY_HELD.json"),("R1.json","R1_REPLAY.json")):assert (p/pair[0]).read_bytes()==(p/pair[1]).read_bytes()
manifest="".join(f"{hashlib.sha256((p/n).read_bytes()).hexdigest()}  {n}\n" for n in names)
(p/"MANIFEST.sha256").write_text(manifest)
with zipfile.ZipFile(p/"S103_B_Multiscale_Acquisition_Public.zip","w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for n in names+["MANIFEST.sha256"]:z.write(p/n,n)
with zipfile.ZipFile(p/"S103_B_Multiscale_Acquisition_Public.zip") as z:
 assert z.testzip() is None
 for line in manifest.splitlines():
  digest,n=line.split("  ",1);assert hashlib.sha256(z.read(n)).hexdigest()==digest
print(len(names),"payloads",hashlib.sha256((p/"S103_B_Multiscale_Acquisition_Public.zip").read_bytes()).hexdigest())
