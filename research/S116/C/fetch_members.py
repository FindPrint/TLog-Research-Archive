"""Get selected publicly accessible Borealis ZIP members using standard HTTP range.
No credentials required. Downloaded source files are deliberately excluded from publication.
"""
import argparse, csv, io, json, pathlib, re, struct, urllib.request, zipfile, zlib, hashlib
from concurrent.futures import ThreadPoolExecutor
URL='https://borealisdata.ca/api/access/datafile/1047336'
SIZE=1486482912
CENTRAL_OFFSET=1485102671
ETAG='"2c59b9d8725bccff063317cdc551fead"'
def read_range(url,start,end):
    req=urllib.request.Request(url,headers={'Range':f'bytes={start}-{end}'})
    with urllib.request.urlopen(req,timeout=70) as r:
        assert r.status==206 and r.headers.get('Content-Range')==f'bytes {start}-{end}/{SIZE}'
        assert r.headers.get('ETag')==ETAG
        b=r.read(end-start+1); assert len(b)==end-start+1
        return b,r.url
def selected(z,mode):
    if mode=='tables':
        return [i for i in z.infolist() if 'Data for Graphpad/' in i.filename and i.filename.endswith('.csv') and 'Analysis_Errors' in i.filename]
    if mode=='pilot':
        return [i for i in z.infolist() if '/AMB-1 mNG-01_MacroGeneratedData/' in i.filename and i.filename.endswith('.csv')]
    if mode=='reserve':
        czi={}
        for i in z.infolist():
            if i.filename.endswith('.czi'): czi.setdefault(i.filename.split('/')[1],[]).append(i.filename)
        picked=[]
        for group,ls in sorted(czi.items()):
            for f in sorted(ls)[1:5] if group.startswith('FRAP1 ') else sorted(ls)[:4]:
                picked.append(f[:-4]+'_MacroGeneratedData/')
        return [i for i in z.infolist() if i.filename.endswith('.csv') and any(i.filename.startswith(p) for p in picked) and any(x in i.filename for x in ('_ExperimentData','_ProcessedBleachRegionData','_ProfileMacroData','_BleachRegionMacroData','_Non-BleachRegionMacroData','_ProcessedIntensityAmplitudeData'))]
    raise ValueError(mode)
def main():
    p=argparse.ArgumentParser();p.add_argument('out',type=pathlib.Path);p.add_argument('--mode',choices=['pilot','tables','reserve'],required=True)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    cd,url=read_range(URL,CENTRAL_OFFSET,SIZE-1)
    (a.out/'central.zip').write_bytes(cd)
    z=zipfile.ZipFile(io.BytesIO(cd)); assert len(z.infolist())==5459
    infos=selected(z,a.mode)
    # Direct zipfile offsets are adjusted for truncated input: restore true source offsets.
    groups=[]
    for i in sorted(infos,key=lambda i:i.header_offset):
        start=i.header_offset+CENTRAL_OFFSET
        end=start+30+len(i.filename.encode('utf-8'))+65535+i.compress_size
        end=min(end,CENTRAL_OFFSET-1); assert 0<=start<end<CENTRAL_OFFSET
        if groups and start<=groups[-1][1]:
            groups[-1][1]=max(end,groups[-1][1]);groups[-1][2].append(i)
        else:groups.append([start,end,[i]])
    def job(g):
        start,end,ls=g
        b,_=read_range(url,start,end)
        output=[]
        for i in ls:
            off=i.header_offset+CENTRAL_OFFSET-start
            v=struct.unpack_from('<4s5H3I2H',b,off)
            assert v[0]==b'PK\x03\x04'
            assert b[off+30:off+30+v[-2]].decode('utf-8')==i.filename
            pos=off+30+v[-1]+v[-2]
            compressed=b[pos:pos+i.compress_size]
            data=zlib.decompress(compressed,-15) if i.compress_type==8 else compressed
            assert len(data)==i.file_size and zlib.crc32(data)==i.CRC
            f=a.out/'members'/i.filename; f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(data)
            output.append({'name':i.filename,'crc32':f'{i.CRC:08x}','bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
        return output
    with ThreadPoolExecutor(max_workers=5) as ex: result=[y for x in ex.map(job,groups) for y in x]
    (a.out/f'{a.mode}_receipt.json').write_text(json.dumps({'central_sha256':hashlib.sha256(cd).hexdigest(),'central_entries':len(z.infolist()),'remote_size':SIZE,'etag':ETAG,'members':result},indent=2,sort_keys=True)+'\n')
    print('verified',len(result),'ranges',len(groups))
if __name__=='__main__':main()
