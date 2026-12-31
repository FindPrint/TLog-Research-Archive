import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1';os.environ['MKL_NUM_THREADS']='1'
import csv,io,hashlib,json,urllib.request as ur,sys,re,concurrent.futures
import numpy as np
from pathlib import Path
from scipy.signal import resample_poly
H=Path(__file__).resolve().parent; P=H/'private'
TREE='436ddfecaac6def951412f8155c84511e5b143c1'
G='https://raw.githubusercontent.com/OpenNeuroDatasets/ds006979/1.0.1/'
S='https://s3.amazonaws.com/openneuro.org/ds006979/'
CHANGE={11,12,13,14,17,18,27,28,29,30,33,34}; NO={19,20,21,22,25,26,35,36,37,38,41,42}
def sha(b):return hashlib.sha256(b).hexdigest()
def gitsha(b):return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def read(url,maxlen=2_000_000,headers={}):
 with ur.urlopen(ur.Request(url,headers=headers),timeout=35) as r:
  b=r.read(maxlen+1);assert len(b)<=maxlen
  return b,r.status,dict((k.lower(),v) for k,v in r.headers.items())
def tree():
 j=json.loads((P/'tree101.json').read_text());assert j['sha']==TREE and not j['truncated'];return {x['path']:x for x in j['tree'] if x['type']=='blob'}
def split(t):
 groups={x.split('/')[0] for x in t if x.startswith('sub-') and x.endswith('visualworkingmemorytask_events.tsv')}-{'sub-10','sub-49'}
 groups=sorted(groups,key=lambda g:sha(('S97-D-20261230:'+g).encode()))[:12]
 return {'DEV':groups[:6],'CAL':groups[6:8],'HELD':groups[8:]}
def raw(path,t):
 b,s,_=read(G+path);assert s==200 and gitsha(b)==t[path]['sha'];return b
def annex(b):
 m=re.search(rb'SHA256E-s(\d+)--([a-f0-9]{64})\.',b);assert m;return int(m[1]),m[2].decode()
def download(g,t):
 prefix=f'{g}/eeg/{g}_task-visualworkingmemorytask_'; es=prefix+'events.tsv';chs=prefix+'channels.tsv'; hp=prefix+'eeg.vhdr'; ep=prefix+'eeg.eeg'
 ev=raw(es,t);ch=raw(chs,t);he=raw(hp,t);ee=raw(ep,t)
 hsize,hsha=annex(he);esize,esha=annex(ee)
 hdr,status,hmeta=read(S+hp,maxlen=hsize);assert status==200 and len(hdr)==hsize and sha(hdr)==hsha
 hs=hdr.decode('utf8'); assert all(x in hs for x in ('DataOrientation=MULTIPLEXED','BinaryFormat=IEEE_FLOAT_32','NumberOfChannels=69','SamplingInterval=1953.125000'))
 hchannels=[(int(i)-1,n) for i,n in re.findall(r'^Ch(\d+)=([^,]+),,1\s*$',hs,re.M)]
 idx={n:i for i,n in hchannels}; assert len(idx)==69 and all(x in idx for x in ('O1','F3'))
 cm={r['name']:r for r in csv.DictReader(io.StringIO(ch.decode()),delimiter='\t')}; assert all(cm[n]['units']=='uV' and float(cm[n]['sampling_frequency'])==512 for n in ('O1','F3'))
 chosen=[];count=[0,0]
 for row in csv.DictReader(io.StringIO(ev.decode()),delimiter='\t'):
  try:k=int(row['value'])
  except ValueError:continue
  if k not in CHANGE|NO:continue
  y=int(k in NO)
  if count[y]>=4:continue
  st=int(row['sample'])-1
  assert abs(st/512-float(row['onset']))<1/512 and st>=0 and (st+512)*276<=esize
  chosen.append((st,y)); count[y]+=1
  if min(count)==4:break
 assert min(count)==4
 start=min(st for st,_ in chosen);end=max(st+512 for st,_ in chosen); a=start*276;b=end*276-1
 assert b-a+1<=15_000_000
 chunk,status,meta=read(S+ep,maxlen=b-a+1,headers={'Range':f'bytes={a}-{b}'})
 assert status==206 and meta['content-range']==f'bytes {a}-{b}/{esize}' and len(chunk)==b-a+1
 assert meta.get('x-amz-version-id')
 arr=np.frombuffer(chunk,dtype='<f4').reshape(-1,69); X=[];Y=[]
 for st,y in chosen:
  xx=arr[st-start:st-start+512,[idx['O1'],idx['F3']]].astype(np.float64)
  assert np.isfinite(xx).all() and np.max(np.abs(xx))<1e7
  yy=np.concatenate([resample_poly(xx[:256],1,2,axis=0),resample_poly(xx[256:],1,2,axis=0)],axis=0)
  assert yy.shape==(256,2);X.append(yy);Y.append(y)
 np.savez(P/(g+'.npz'),X=np.array(X),y=np.array(Y))
 (P/(g+'.private.json')).write_text(json.dumps({'range':[a,b],'bytes':len(chunk),'range_sha256':sha(chunk),'source_expected_size':esize,'source_expected_full_sha256':esha,'source_version_id':meta['x-amz-version-id'],'source_etag':meta.get('etag'),'header_sha256':hsha,'event_git_blob':t[es]['sha'],'channels_git_blob':t[chs]['sha'],'local_npz_sha256':sha((P/(g+'.npz')).read_bytes())}))
def main():
 t=tree();spl=split(t);part=sys.argv[1];gs=spl[part] if part in spl else spl['DEV']+spl['CAL']
 def worker(g):
  try:download(g,t);return True
  except Exception as e:
   (P/(g+'.failure.txt')).write_text(type(e).__name__+': '+str(e));return False
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
  vals=list(pool.map(worker,gs))
 print('qualified',sum(vals),'planned',len(vals),flush=True)
if __name__=='__main__':main()
