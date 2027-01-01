"""Export one locally held UCI hydraulic cycle. No target/virtual columns or labels."""
import argparse,csv,math,os,zipfile
from pathlib import Path

def convert(source,cycle,output):
    if isinstance(cycle,bool) or not isinstance(cycle,int) or not 1<=cycle<=2205:raise ValueError('cycle must be 1..2205, one-based')
    if Path(output).exists():raise FileExistsError(output)
    values=[]
    with zipfile.ZipFile(source) as z:
        for name in ('PS1.txt','PS2.txt'):
            names=[p for p in z.namelist() if Path(p).name==name]
            if len(names)!=1:raise ValueError('missing/ambiguous member')
            with z.open(names[0]) as f:
                row=None
                for i,line in enumerate(f,1):
                    if i==cycle:row=line;break
            if row is None: raise ValueError('cycle unavailable')
            v=[float(x) for x in row.split()]
            if len(v)!=6000 or any(not math.isfinite(x) for x in v):raise ValueError('bad sample support')
            values.append(v)
    with Path(output).open('x',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(('sample_index','nominal_time_seconds','PS1_bar','PS2_bar'))
        for i,(x,y) in enumerate(zip(*values)):w.writerow((i,f'{i/100:.2f}',repr(x),repr(y)))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('zip');p.add_argument('cycle',type=int);p.add_argument('output');a=p.parse_args();convert(a.zip,a.cycle,a.output)
