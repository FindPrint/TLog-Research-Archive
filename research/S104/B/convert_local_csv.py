"""Optional LOCAL conversion of an officially downloaded PRCP acquisition.
Never include outputs in the public research archive or private backup.
"""
from pathlib import Path
import argparse,csv
from decode_prcp import read,notes
import numpy as np
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source-dir',default='prcp');p.add_argument('--record',required=True)
    p.add_argument('--waveforms',required=True,help='new local CSV filename')
    p.add_argument('--annotations',required=True,help='new local CSV filename')
    a=p.parse_args()
    if not a.record.isdigit():p.error('record must be a source numeric record ID')
    base=Path(a.source_dir)/a.record
    dst,mark=Path(a.waveforms),Path(a.annotations)
    if dst.resolve()==mark.resolve() or dst.exists() or mark.exists():p.error('outputs must be distinct new files')
    fs,data,info=read(base)
    assert fs==250 and [x[0] for x in info]==['ABP','ECG','Angle']
    with dst.open('x',newline='') as f:
        w=csv.writer(f);w.writerow(['sample_index','elapsed_seconds','ABP_mmHg','ECG_mV','Angle_degrees'])
        for i,row in enumerate(data):
            w.writerow([i,format(i/fs,'.3f'),*[format(float(x),'.17g') if np.isfinite(x) else '' for x in row]])
    with mark.open('x',newline='') as f:
        w=csv.writer(f);w.writerow(['sample_index','elapsed_seconds','annotation_code','source_note'])
        for t,c,n in notes(base.with_suffix('.anI')):
            w.writerow([t,format(t/fs,'.3f'),c,n])
if __name__=='__main__':main()
