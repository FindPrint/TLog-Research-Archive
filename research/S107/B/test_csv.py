from pathlib import Path
import csv,json,tempfile,zipfile
from convert_local_csv import convert

def main():
    n=0
    with tempfile.TemporaryDirectory() as td:
        p=Path(td);z=p/'synthetic.zip';x=' '.join(str(i/4) for i in range(6000))+'\n';y=' '.join(str(-i/8) for i in range(6000))+'\n'
        with zipfile.ZipFile(z,'w') as f:f.writestr('PS1.txt',x);f.writestr('PS2.txt',y)
        out=p/'out.csv';convert(z,1,out)
        with out.open() as f:r=list(csv.DictReader(f))
        assert len(r)==6000;n+=1
        for i in (0,1,100,5999):
            assert int(r[i]['sample_index'])==i;n+=1
            assert float(r[i]['nominal_time_seconds'])==i/100;n+=1
            assert float(r[i]['PS1_bar'])==i/4;n+=1
            assert float(r[i]['PS2_bar'])==-i/8;n+=1
        for cyc,dst,etype in [(0,p/'zero.csv',ValueError),(2206,p/'high.csv',ValueError),(2,p/'missing.csv',ValueError),(1,out,FileExistsError)]:
            try:convert(z,cyc,dst)
            except etype:n+=1
            else:raise AssertionError('expected refusal')
        z2=p/'bad.zip'
        with zipfile.ZipFile(z2,'w') as f:f.writestr('PS1.txt',x);f.writestr('PS2.txt','nan\n')
        try:convert(z2,1,p/'bad.csv')
        except ValueError:n+=1
        else:raise AssertionError('expected bad support refusal')
        assert not (p/'bad.csv').exists();n+=1
    print(json.dumps({'checks':n,'pass':True,'source':'synthetic only'},sort_keys=True))
if __name__=='__main__':main()
