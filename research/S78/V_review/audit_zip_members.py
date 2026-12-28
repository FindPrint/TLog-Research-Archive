#!/usr/bin/env python3
"""Verify archive integrity, manifest exact membership and A raw-source exclusion."""
import argparse,hashlib,json,zipfile
from pathlib import Path,PurePosixPath
def audit(path):
    h=lambda b:hashlib.sha256(b).hexdigest()
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        nn=[i.filename for i in z.infolist() if not i.is_dir()]
        assert len(nn)==len(set(nn))
        assert all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and '\\' not in n for n in nn)
        mf=[n for n in nn if PurePosixPath(n).name=='MANIFEST.sha256']
        assert len(mf)==1,(path,mf)
        root=str(PurePosixPath(mf[0]).parent);root='' if root=='.' else root+'/'
        rows={}
        for l in z.read(mf[0]).decode().splitlines():
            if not l.strip():continue
            v,n=l.split(maxsplit=1)
            n=root+n.removeprefix('*').removeprefix('./')
            assert n not in rows and h(z.read(n))==v,(path,n)
            rows[n]=v
        assert set(nn)==set(rows)|set(mf)
        if path.name.startswith('S78_A_'):
            assert not any(PurePosixPath(n).suffix.lower() in ('.7z','.pdf','.html','.npy','.npz','.mat','.wav','.csv','.pkl','.pickle') or 'raw' in PurePosixPath(n).parts or PurePosixPath(n).name.startswith('modified_M') for n in nn)
            # Derived data archive may include record identities, force/time hashes,
            # field metadata and selected index arrays but no original signal vectors.
            for n in nn:
                if PurePosixPath(n).name in ('DEV.json','HELD.json','DEV_R0_REFUSED.json'):
                    v=json.loads(z.read(n))
                    assert isinstance(v,list)
                    for r in v:
                        assert not set(r)&{'time','force','acceleration','displacement','samples','signal','trace'}
        return {'filename':path.name,'sha256':h(path.read_bytes()),'bytes':path.stat().st_size,'entries':len(nn),'payload_hashes':len(rows),'CRC':'PASS','exact_manifest':True}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archives',nargs='+',type=Path)
    a=p.parse_args();print(json.dumps([audit(z) for z in a.archives],indent=2,sort_keys=True))
