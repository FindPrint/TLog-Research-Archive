"""Before HELD: preserve R0 protocol and DEV/CAL freeze; enlarge holdout only."""
from pathlib import Path
import hashlib,shutil,zipfile
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not (P/'HELD.json').exists()
for line in (P/'FREEZE.sha256').read_text().splitlines():
 h,n=line.split('  ');assert sha(P/n)==h
with zipfile.ZipFile(P/'S97_A_R0_PREHELD.zip','w',zipfile.ZIP_DEFLATED) as z:
 for n in ('run.py','PROTOCOL.md','FREEZE.sha256','DEV.json','CAL.json','CALIBRATION.json','preheld.log'):z.write(P/n,n)
assert sha(P/'DEV.json') and sha(P/'CAL.json')
s=(P/'run.py').read_text()
assert "'HELD':(36,970103)" in s
s=s.replace("'HELD':(36,970103)","'HELD':(64,970103)")
# Only independent worlds are processed in parallel; map preserves world order.
s=s.replace('import argparse, hashlib, importlib.util, sys, json, math','import argparse, hashlib, importlib.util, sys, json, math, concurrent.futures, functools')
s=s.replace("    for i in range(PART[part][0]):\n        rows+=world(part,i);print(part,i,flush=True)","    if part=='HELD':\n        workers=min(2,int(os.environ.get('S97_WORKERS','2')))\n        with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as pool:\n            for i,result in enumerate(pool.map(functools.partial(world,part),range(PART[part][0]))):\n                rows+=result;print(part,i,flush=True)\n    else:\n        for i in range(PART[part][0]):\n            rows+=world(part,i);print(part,i,flush=True)")
(P/'run.py').write_text(s)
p=(P/'PROTOCOL.md').read_text().replace('36 HELD','64 HELD').replace('HE LD','HELD').replace('HELD de 36 ne peut certifier <= .05 même avec 0 FP ; ce critère prudent est conservé, aucune conclusion d\'adoption.','Amendement R1 avant HELD : 36→64 groupes indépendants ; borne CP95 pour 0/36 = 7,99 %, impossible de satisfaire 5 %. Pour 0/64 = 4,57 %. Les 36 mondes prévus sont le sous-ensemble initial des 64 ; seeds, DEV/CAL, critères, calcul et seuils inchangés. R0 conservée intégralement. HELD calculé avec deux workers maximum, rejeu avec un worker; ordre des mondes déterministe.')
(P/'PROTOCOL.md').write_text(p)
(P/'AMENDMENT_PREHELD.md').write_text('R0 preserved: '+sha(P/'S97_A_R0_PREHELD.zip')+'\nNo HELD file existed; original DEV/CAL/results and thresholds reused without change. R1 expands held sample only and allows 1–2 workers for independent worlds. No thresholds or seeds changed.\n')
(P/'FREEZE.sha256').write_text(''.join(sha(P/n)+'  '+n+'\n' for n in ['run.py','PROTOCOL.md','DEV.json','CAL.json','CALIBRATION.json','AMENDMENT_PREHELD.md','S97_A_R0_PREHELD.zip','amend.py','audit.py']))
print((P/'FREEZE.sha256').read_text())
