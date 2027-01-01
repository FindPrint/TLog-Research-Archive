import numpy as np, csv, tempfile,pathlib,json,hashlib
from convert_local_csv import decode212_reference,convert
from study import decode212
from fetch import NAMES
def encode(arr):
    out=bytearray()
    for a,c in arr.reshape(-1,2):
        a=int(a)%4096;c=int(c)%4096
        out.extend([a%256,(a//256)+16*(c//256),c%256])
    return bytes(out)
rng=np.random.default_rng(107)
a=rng.integers(-2048,2048,(1024,18),dtype=np.int16);a[:4,:4]=[[-2048,-2047,-1,0],[1,2047,0,-1],[-2048,2047,1024,-1024],[0,0,0,0]]
b=encode(a)
assert np.array_equal(decode212(b,1024),a)
assert np.array_equal(decode212_reference(b,1024),a)
checks=2*1024*18
with tempfile.TemporaryDirectory() as tmp:
    p=pathlib.Path(tmp);head=p/'fiction_sit.hea';data=p/'fixture.bin';out=p/'result.csv'
    units=['mV','NU','NU','NU','NU','NU','NU','NU','NU','C','C','C','g','g','g','deg/s','deg/s','deg/s']
    head.write_text('fiction_sit 18 500 60000\n'+'\n'.join(f'fiction_sit.dat 212 2(1)/{u} 12 0 0 0 0 {k}' for k,u in zip(NAMES,units))+'\n# <activity>: sit\n')
    data.write_bytes(b[:4*27]);convert(head,data,out,10000,4,True)
    rows=list(csv.reader(out.open()))
    for i,r in enumerate(rows[1:]):
        assert int(r[0])==10000+i; assert float(r[1])==(10000+i)/500
        for j,x in enumerate(a[i]):assert (r[j+2]=='' if x==-2048 else float(r[j+2])==(int(x)-1)/2)
        checks+=20
    # Fixture has artificial values only.
    pathlib.Path('SYNTHETIC_example.csv').write_bytes(out.read_bytes())
    try:convert(head,data,out,10000,4,True);raise AssertionError('overwrite')
    except FileExistsError:checks+=1
    try:decode212_reference(b[:-1],1024);raise AssertionError('truncated')
    except ValueError:checks+=1
print(json.dumps({'assertions':checks,'pass':True,'synthetic_only':True,'fixture_sha256':hashlib.sha256(pathlib.Path('SYNTHETIC_example.csv').read_bytes()).hexdigest()},sort_keys=True))
