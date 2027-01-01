"""Synthetic fixture only; tests converter without any real acquisition."""
import tempfile,pathlib,struct,subprocess,csv,numpy as np,sys,json
def run():
    with tempfile.TemporaryDirectory() as tmp:
        root=pathlib.Path(tmp);n=4
        arr=np.array([[100,10,0],[110,-10,5],[-32768,0,10],[120,5,10]],dtype='<i2')
        (root/'1.dat').write_bytes(arr.tobytes())
        info=[]
        for i,(gain,unit,name) in enumerate(((2,'mmHg','ABP'),(10,'mV','ECG'),(5,'degrees','Angle'))):
            check=(int(arr[:,i].sum())+32768)%65536-32768
            info.append(f'1.dat 16 {gain}/{unit} 16 0 {int(arr[0,i])} {check} 0 {name}')
        (root/'1.hea').write_text(f'1 3 250 {n}\n'+'\n'.join(info)+'\n')
        note=b'Stand up';(root/'1.anI').write_bytes(struct.pack('<HH',22*1024+1,63*1024+len(note))+note+struct.pack('<H',0))
        cmd=[sys.executable,str(pathlib.Path(__file__).with_name('convert_local_csv.py')),'--source-dir',tmp,'--record','1','--waveforms',str(root/'data.csv'),'--annotations',str(root/'events.csv')]
        subprocess.run(cmd,check=True)
        rows=list(csv.reader((root/'data.csv').open()));events=list(csv.reader((root/'events.csv').open()))
        assert len(rows)==5
        assert rows[1]==['0','0.000','50','1','0']
        assert rows[3][2]==''
        assert events[1]==['1','0.004','22','Stand up']
        before=(root/'data.csv').read_bytes()
        assert subprocess.run(cmd,capture_output=True).returncode!=0
        assert before==(root/'data.csv').read_bytes()
    print(json.dumps({'checks_passed':6,'scope':'synthetic conversion fixture'},sort_keys=True))
if __name__=='__main__':run()
