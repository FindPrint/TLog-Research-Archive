"""Local-only decoder for this exact PhysioNet format; no download, labels or inference."""
import argparse,csv,pathlib
from fetch import head,NAMES
def decode212_reference(b,n):
    if len(b)!=27*n:raise ValueError('invalid length')
    out=[]
    for offset in range(0,len(b),27):
        row=[]
        for j in range(offset,offset+27,3):
            lo,mid,hi=b[j:j+3]
            for u in (lo+256*(mid%16),hi+256*(mid//16)):
                row.append(u-4096 if u>=2048 else u)
        out.append(row)
    return out
def convert(header,raw,out,start,n,input_is_range=False):
    header=pathlib.Path(header);raw=pathlib.Path(raw);out=pathlib.Path(out)
    if not isinstance(start,int) or not isinstance(n,int) or start<0 or n<=0:raise ValueError('invalid bounds')
    rec=header.stem; length,g,base=head(rec,header.read_bytes());assert start+n<=length
    with raw.open('rb') as f:
        if not input_is_range:f.seek(start*27)
        b=f.read(27*n)
        if len(b)!=27*n:raise ValueError('truncated')
    vals=decode212_reference(b,n)
    with out.open('x',newline='') as f:
        w=csv.writer(f);w.writerow(['frame','relative_seconds']+[name+'_decoded_header_units' for name in NAMES])
        for i,row in enumerate(vals):
            w.writerow([start+i,format((start+i)/500,'.3f')]+['' if x==-2048 else format((x-bas)/gain,'.12g') for x,gain,bas in zip(row,g,base)])
def main():
    p=argparse.ArgumentParser();p.add_argument('--header',required=True);p.add_argument('--input',required=True);p.add_argument('--output',required=True);p.add_argument('--start-frame',type=int,required=True);p.add_argument('--frames',type=int,required=True);p.add_argument('--input-is-range',action='store_true');c=p.parse_args();convert(c.header,c.input,c.output,c.start_frame,c.frames,c.input_is_range)
if __name__=='__main__':main()
