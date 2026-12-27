"""Independent archived D check; no engine, no experiment execution."""
from pathlib import Path
import zipfile,io,csv,json,hashlib,math,collections,itertools
D=Path(__file__).resolve().parents[1]/'D'
ZIP=D/'S73_D_Turbine_Pilot_Public.zip'
sha=lambda b:hashlib.sha256(b).hexdigest()
cnt=0
def ck(x):
 global cnt
 assert x
 cnt+=1
def near(a,b):return math.isclose(a,b,rel_tol=1e-11,abs_tol=1e-9)
with zipfile.ZipFile(ZIP) as z:
 ck(z.testzip() is None)
 m={line.split()[1]:line.split()[0] for line in z.read('MANIFEST.sha256').decode().splitlines()}
 ck(set(z.namelist())==set(m)|{'MANIFEST.sha256'});ck(len(z.namelist())==len(set(z.namelist())))
 for k,v in m.items():ck(sha(z.read(k))==v);ck(sha((D/k).read_bytes())==v)
 raw=z.read('input/turbine.zip');ck(sha(raw)=='9a5b3fa76e24076c914b73378467539a550641e280015f5e2e88510b493f530f')
 nested={};allrows={};counts={};cad={};widths=collections.defaultdict(list);horiz=collections.defaultdict(list)
 with zipfile.ZipFile(io.BytesIO(raw)) as rz:
  ck(rz.testzip() is None)
  for split,ids in [('DEV',[1,9,20,21,23,24]),('HELD',[4,22])]:
   name='train' if split=='DEV' else 'test'
   rows=json.loads(z.read(split+'/EXTRACTION.json'));ck(sorted(r['i']for r in rows)==sorted(ids))
   ns=collections.Counter();st=collections.Counter();rf=collections.Counter();nativecad=[]
   with zipfile.ZipFile(io.BytesIO(rz.read(name+'.zip'))) as nz:
    ck(nz.testzip() is None)
    for g in rows:
     i=g['i'];blob=nz.read(f'{name}/ex_{i}.csv');ck(sha(blob)==g['raw_SHA'])
     r=list(csv.DictReader(io.StringIO(blob.decode())));t=[float(x['time'])for x in r];p=[float(x['el_power'])for x in r];nativecad.extend(y-x for x,y in zip(t,t[1:]));ck(len(r)==g['length'])
     ck(len(g['rows'])==36);seen=set()
     for a in g['rows']:
      c,w,arm=a['c'],a['w'],a['arm'];key=(i,c,w,arm);ck(key not in seen);seen.add(key)
      n=256 if arm=='P256' else 128;ix=a['indices'];expected=[round((c-w)+k*(w-1)/(n-1))for k in range(n)]
      ck(ix==expected);ck(len(set(ix))==n and ix[0]==c-w and ix[-1]==c-1)
      ck(near(a['start'],t[ix[0]])and near(a['end'],t[ix[-1]]));ck(near(a['persistence'],math.fsum(p[j]for j in ix[-16:])/16))
      q=a['qualified'];ck(set(q)==({'P'}if arm=='P256'else{'P','V'}));ck(n*len(q)==256)
      for ch,b in q.items():
       ns['batteries']+=1;ck(len(b['fields'])==29);st.update(f['status']for f in b['fields'].values());rf[ch]+=b['status']=='REFUSED_PREFLIGHT'
      for h in (16,64,128):
       ck(near(a['targets'][str(h)],math.fsum(p[c:c+h])/h));ck(near(a['horizon_seconds'][str(h)],t[c+h-1]-t[c-1]))
       if split=='HELD':horiz[h].append(a['horizon_seconds'][str(h)])
      if split=='HELD':widths[w].append(a['end']-a['start']);allrows[key]=a
      ns['views']+=1
   counts[split]=dict(groups=len(ids),views=ns['views'],batteries=ns['batteries'],statuses=dict(st),refused_by_channel=dict(rf));cad[split]=[min(nativecad),max(nativecad)]
 pred=json.loads(z.read('HELD/PREDICTIONS.json'));score=json.loads(z.read('HELD/SCORES.json'));summary=json.loads(z.read('SUMMARY.json'));fit=json.loads(z.read('DEV/FIT.json'))
 ck(len(fit)==144);ck(len(pred)==1944);errs=collections.defaultdict(list);seen=set()
 for a in pred:
  w,arm,h,kind,mod=a['key'].split('/');i,c=a['i'],a['c'];k=(a['key'],i,c);ck(k not in seen);seen.add(k);r=allrows[i,c,int(w),arm];ck(near(a['target'],r['targets'][h]))
  if mod=='Persistence':ck(near(a['pred'],r['persistence']))
  errs[a['key'],str(i)].append(a['pred']-a['target'])
 recomputed={}
 for (k,i),e in errs.items():
  ck(len(e)==6);r=dict(mae=math.fsum(map(abs,e))/6,rmse=math.sqrt(math.fsum(x*x for x in e)/6));recomputed.setdefault(k,{})[i]=r
  ck(all(near(v,score[k][i][m])for m,v in r.items()))
 for k,v in recomputed.items():
  ck(set(v)=={'4','22'});v['mean_mae']=(v['4']['mae']+v['22']['mae'])/2;ck(near(v['mean_mae'],score[k]['mean_mae']))
 ck(set(recomputed)==set(score));ck(len(score)==162)
 g={};wins=[]
 def cmp(a,b):return (a['mean_mae']<b['mean_mae'],all(a[i]['mae']<b[i]['mae']for i in ('4','22')))
 for mod in ('Ridge','ET'):
  g[mod]={}
  for kind in ('ALL','C123','C4','acquisition'):
   rr=[]
   for w,h in itertools.product((256,512,768),(16,64,128)):
    if kind=='acquisition':rr.append(cmp(score[f'{w}/PV128/{h}/S/{mod}'],score[f'{w}/P256/{h}/S/{mod}']))
    else:
     for arm in ('P256','PV128'):rr.append(cmp(score[f'{w}/{arm}/{h}/{kind}/{mod}'],score[f'{w}/{arm}/{h}/S/{mod}']))
   g[mod][kind]=dict(mean_win=sum(a for a,b in rr),both_group_win=sum(b for a,b in rr),denom=len(rr))
 for k,s in score.items():
  w,arm,h,kind,mod=k.split('/')
  if mod!='Persistence' and s['mean_mae']<score[f'{w}/{arm}/{h}/S/Persistence']['mean_mae']:wins.append(k)
 ck(g==summary['gains']);ck(sorted(wins)==sorted(summary['matched_comparisons']))
 ex={k:v for k,v in recomputed.items() if k.startswith('256/P256/128/')}
 gain=1-ex['256/P256/128/ALL/Ridge']['mean_mae']/ex['256/P256/128/S/Persistence']['mean_mae']
 acq={m:{a:math.fsum(score[f'{w}/{a}/{h}/S/{m}']['mean_mae'] for w,h in itertools.product((256,512,768),(16,64,128)))/9 for a in ('P256','PV128')}for m in ('Ridge','ET')}
 print('verified assertions',cnt)
 out=dict(archive_sha256=sha(ZIP.read_bytes()),manifest_items=len(m),crc_ok=True,source_sha256=sha(raw),assertions=cnt,counts=counts,group_scores=len(errs),models=len(fit),predictions=len(pred),gains=g,persistence_wins=144-len(wins),exceptions=wins,local_exception=ex,local_relative_gain=gain,acquisition_mae=acq,native_cadence=cad,width_seconds={str(k):[min(v),max(v)]for k,v in widths.items()},horizon_seconds={str(k):[min(v),max(v)]for k,v in horiz.items()},report_discrepancies=[],scope='Independent reaggregation and raw index/target/budget verification; not independent data generation or model fitting; two HELD trials from one machine, descriptive only.')
 (Path(__file__).parent/'D_AUDIT.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
