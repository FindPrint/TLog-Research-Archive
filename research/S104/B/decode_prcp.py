"""Minimal strict reader for the specific PRCP format, not general WFDB.
WFDB MIT spec https://www.physionet.org/physiotools/wag/annot-5.htm
WFDB signal format https://physionet.org/physiotools/wag/signal-5.htm
"""
import struct,re,pathlib, numpy as np
def notes(path):
    data=path.read_bytes(); i=t=0; out=[]
    while i+2<=len(data):
        w=int.from_bytes(data[i:i+2],"little"); i+=2; a=w>>10; v=w&1023
        if w==0:
            assert i==len(data), "unread trailing bytes"
            return out
        if a==59:
            assert v==0 and i+4<=len(data)
            hi,lo=struct.unpack_from("<hH", data, i); i+=4; t+=(hi<<16)+lo
        elif a==63:
            assert out and i+v<=len(data)
            out[-1][2]=data[i:i+v].decode("ascii"); i+=(v+1)//2*2
        elif a in (60,61,62): # num, subtype, channel do not adjust time
            pass
        elif a==0 and out and out[-1][2].startswith('## time resolution:') and t+v==0:
            t+=v  # WFDB time-resolution metadata resets clock to zero
        elif 0<a<59:
            t+=v; out.append([t,a,""])
        else: raise ValueError((a,v))
    raise ValueError("missing EOF")
def header(path):
    lines=path.read_text().splitlines(); first=lines[0].split()
    fs=float(first[2].split('/')[0]); n=int(first[3]); nchan=int(first[1]); info=[]
    for row in lines[1:1+nchan]:
        items=row.split(); assert items[1]=='16'
        m=re.fullmatch(r'([\d.]+)(?:\((-?\d+)\))?/(.+)',items[2]); assert m
        gain=float(m[1]); baseline=int(m[2]) if m[2] else int(items[4]); unit=m[3]
        info.append((items[-1],gain,baseline,unit,int(items[5]),int(items[6])))
    return fs,n,info
def read(rec):
    fs,n,info=header(rec.with_suffix('.hea'))
    a=np.fromfile(rec.with_suffix('.dat'),dtype='<i2').reshape(-1,len(info))
    assert len(a)==n
    # WFDB checksum modulo signed 16 bit plus first sample
    for i,f in enumerate(info):
        assert int(a[0,i])==f[-2] and int((int(a[:,i].sum())+32768)%65536-32768)==f[-1]
    vals=(a.astype(float)-np.array([f[2] for f in info]))/np.array([f[1] for f in info])
    vals[a==-32768]=np.nan
    return fs,vals,info
if __name__=='__main__':
    from collections import Counter
    c=Counter()
    for p in sorted(pathlib.Path("prcp").glob("*.anI")):
        out=notes(p); c.update(x[2] for x in out)
        print(p.stem, len(out), [(round(x[0]/250,1),x[2]) for x in out])
    print(c)
