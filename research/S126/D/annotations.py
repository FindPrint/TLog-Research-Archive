"""Minimal original reader for the documented WFDB MIT annotation format."""
def parse(data):
    i=0;t=0;rows=[]
    while i<len(data):
        if i+2>len(data):raise ValueError('truncated')
        w=int.from_bytes(data[i:i+2],'little');i+=2
        code=w>>10;val=w&1023
        if code==val==0:
            if any(data[i:]):raise ValueError('nonzero trailer')
            return rows
        if code==59:
            if i+4>len(data):raise ValueError('truncated SKIP')
            q=int.from_bytes(data[i:i+2],'little')<<16 | int.from_bytes(data[i+2:i+4],'little');i+=4
            if q>=2**31:q-=2**32
            t+=q
        elif code==63:
            if not rows or i+val+(val%2)>len(data):raise ValueError('AUX unsupported')
            rows[-1][2]=data[i:i+val].decode('latin-1');i+=val+val%2
        elif code in (60,61,62):
            if not rows:raise ValueError('annotation modifier without record')
        elif code==0:
            t+=val # WFDB metadata termination marker at time zero
        elif 0<code<59:
            t+=val;rows.append([t,code,''])
        else:raise ValueError('type')
    raise ValueError('missing EOF')
