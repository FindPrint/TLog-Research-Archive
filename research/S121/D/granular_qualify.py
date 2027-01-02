#!/usr/bin/env python3
"""Granular source structural qualification, DEV-only; no return or motion scores."""
import argparse,collections,hashlib,json,re,zipfile
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('--raw',type=Path,default=HERE.parent/'private');p.add_argument('--out',type=Path,default=HERE/'granular_qualification.json');a=p.parse_args()
 prot=json.loads((HERE/'protocol.json').read_text()); rec=[]; refs=[]; all_hash=set()
 for archive,wanted in prot['archives'].items():
  f=a.raw/archive; b=f.read_bytes(); assert hashlib.sha256(b).hexdigest()==wanted
  with zipfile.ZipFile(f) as z:
   assert z.testzip() is None
   groups=collections.defaultdict(list)
   for zi in z.infolist():
    k=re.search(r'(\d+p\d+)_(\d+)\.txt$',zi.filename); assert k
    groups[k[1]].append((int(k[2]),zi.filename,zi.file_size,zi.CRC))
   for forcing,ls in sorted(groups.items()):
    ls.sort()
    for i,n,size,crc in ls:
     part='HELD' if i==ls[-1][0] else 'DEV'; refs.append({'archive':archive,'file':n,'forcing_G':float(forcing.replace('p','.'))*12,'run':i,'split':part,'size':size,'crc32':'%08x'%crc})
     if part!='DEV':continue
     v=np.loadtxt(z.open(n)); assert v.ndim==2 and v.shape[1]==5 and np.isfinite(v).all()
     assert np.all(v[:,3:5]==np.rint(v[:,3:5]))
     span=np.ptp(v[:,:2],axis=0); tick=np.sort(v[:,3]); gs=np.diff(tick)
     rec.append({'archive':archive,'file':n,'rows':len(v),'track_ids':len(np.unique(v[:,4])),'frame_span':float(tick[-1]-tick[0]),'frame_gap_count':int(np.count_nonzero(gs!=1)),'x_span_file_units':float(span[0]),'y_span_file_units':float(span[1]),'contradicts_diameter_if_mm':bool(np.any(span>132))})
 out={'scope':'DEV structural audit only; initial archive qualification scanned geometric extents of 82 files, no HELD return/transport/classification metrics. This reproducible conservative audit reads only DEV values.', 'source_data_permission':'author free use with citation; no source records republished','archive_sha256':prot['archives'],'all_members':len(refs),'member_metadata':refs,'DEV_rows':rec,'DEV_count':len(rec),'HELD_count':len(refs)-len(rec),'DEV_geometry_violations':sum(r['contradicts_diameter_if_mm'] for r in rec),'decision':'NO_GO_PHYSICAL_UNIT_NOT_CERTIFIED; original return/transport analysis and proposed unitless amendment not executed; no hidden rescaling.'}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('DEV violations',out['DEV_geometry_violations'],'/',len(rec))
if __name__=='__main__':main()
