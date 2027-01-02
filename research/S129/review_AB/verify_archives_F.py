import argparse,json,hashlib,zipfile,csv,decimal
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--root',default='../..');p.add_argument('--output',default='archives_F.json');a=p.parse_args()
P=Path(a.root);out={};C=0
def sha(x):return hashlib.sha256(x).hexdigest()
for v in ('A','B'):
 for z in (P/v).glob('*.zip'):
  with zipfile.ZipFile(z) as f:
   assert f.testzip() is None;C+=1
   n=f.namelist();assert len(n)==len(set(n)) and all(not x.startswith('/') and '..' not in Path(x).parts for x in n);C+=1
   mans=[x for x in n if x.endswith(('SHA256SUMS.txt','SHA256SUMS'))]
   for m in mans:
    base=Path(m).parent
    for l in f.read(m).decode().splitlines():
     h,name=l.split(maxsplit=1);name=name.strip().lstrip('*')
     assert sha(f.read(str(base/name)))==h;C+=1
   out[z.name]={'members':len(n),'manifest_count':len(mans),'sha256':sha(z.read_bytes()),'bytes':z.stat().st_size}
for n in ('results','audit'):
 x=(P/'B/public'/f'{n}.json').read_bytes();y=(P/'B/private'/f'{n}_replay.json').read_bytes();assert x==y;C+=1
# Table 2 primary editor indexed PDF page 5, independent transcription of numeric pairs.
source={
8:['0.0022510(6)','0.004922(3)','0.00725(1)','0.00939(4)'],
12:['0.0006470(2)','0.0014040(6)','0.002061(3)','0.00266(2)'],
16:['0.00026758(8)','0.0005782(3)','0.000845(2)','0.00109(1)'],
24:['0.00007753(4)','0.00016672(8)','0.0002441(9)','0.000313(2)'],
32:['0.000032214(9)','0.00006891(9)','0.0001010(3)','0.000130(1)'],
48:['0.000009363(5)','0.00001996(2)','0.0000290(1)','0.0000374(4)'],
64:['0.000003902(2)','0.00000828(1)','0.00001218(7)','0.0000153(2)']}
D=decimal.Decimal
rows=list(csv.DictReader((P/'root/F/table2.csv').open()));assert len(rows)==28;C+=1
for r in rows:
 val,err=source[int(r['L'])][int(r['j'])-1].rstrip(')').split('(')
 assert D(val)==D(r['h']);C+=1
 assert D(err).scaleb(D(val).as_tuple().exponent)==D(r['sigma_reported']);C+=1
Path(a.output).write_text(json.dumps({'assertions':C,'archives':out,'B_replay':True,'F_primary_pairs':28,'F_primary_url':'https://cmpj2.icmp.lviv.ua/index.php/cmpj/article/download/83/76/167#page=5'},indent=2,sort_keys=True)+'\n')
print(C,out)
