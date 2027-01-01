#!/usr/bin/env python3
"""Récupération explicite des trois fichiers NIST officiels avec contrôle SHA-256."""
from pathlib import Path
import argparse, hashlib, time, urllib.request
FILES={
'Readme.txt':(4054,'cc098b623ecb91bf813ceb52c74a1c43c06f704995425e7b29fadd9412760744'),
'Fig1_data.csv':(71330,'73f588e6a5f1b5068b00e58d5b0e102268bb2d992f51d01ff51fd3e8e562eac5'),
'Fig2_data.csv':(47412,'570a7a8aa7a868d047fb2e6400c3cedf3d9ff7c4429e0750ea459aeba8dc165a')}
BASE='https://data.nist.gov/od/ds/mds2-4078/'
def check(blob,size,sha):
 return len(blob)==size and hashlib.sha256(blob).hexdigest()==sha
def main(dest):
 dest.mkdir(parents=True,exist_ok=True)
 for name,(size,sha) in FILES.items():
  file=dest/name
  if file.exists():
   if not check(file.read_bytes(),size,sha):raise RuntimeError(f'Fichier présent non conforme: {name}; aucun écrasement')
   print(name,'EXISTANT CONFORME');continue
  errors=[]
  for i in range(3):
   try:
    with urllib.request.urlopen(BASE+name,timeout=45) as response:
     content=response.read(size+1)
    if not check(content,size,sha):raise RuntimeError('Taille ou empreinte incorrecte')
    with file.open('xb') as h:h.write(content)
    print(name,'TÉLÉCHARGÉ CONFORME');break
   except Exception as e:
    errors.append(str(e));time.sleep(1)
  else:raise RuntimeError(f'Accès NIST impossible {name}: {errors}')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--dest',type=Path,default=Path('source'));a=p.parse_args();main(a.dest)
