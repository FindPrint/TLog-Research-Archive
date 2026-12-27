"""Independent support/target/prediction audit; no change to protocol."""
import json,pathlib,zipfile,io,csv,hashlib,math,statistics
P=pathlib.Path(__file__).resolve().parent
raw=(P/'input/turbine.zip').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='9a5b3fa76e24076c914b73378467539a550641e280015f5e2e88510b493f530f'
checks=0;counts={}
def ck(v):
 global checks
 assert v;checks+=1
for stage,ids in [('DEV',[1,9,20,21,23,24]),('HELD',[4,22])]:
 d=json.loads((P/stage/'EXTRACTION.json').read_text())
 ck(sorted(x['i'] for x in d)==ids)
 status={};classes={};views=0;cells=0
 for group in d:
  i=group['i'];part='train' if i in [1,9,20,21,23,24] else 'test'
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   with zipfile.ZipFile(io.BytesIO(z.read(part+'.zip'))) as w:
    b=w.read(f'{part}/ex_{i}.csv')
  ck(hashlib.sha256(b).hexdigest()==group['raw_SHA']);rr=list(csv.DictReader(io.StringIO(b.decode())))
  t=[float(r['time']) for r in rr];p=[float(r['el_power']) for r in rr]
  ck(len(rr)==group['length']);ck(all(y>x for x,y in zip(t,t[1:])))
  for r in group['rows']:
   c=r['c'];w=r['w'];idx=r['indices'];n=256 if r['arm']=='P256' else 128
   ck(len(idx)==n);ck(len(set(idx))==n);ck(min(idx)==c-w);ck(max(idx)==c-1);ck(all(y>x for x,y in zip(idx,idx[1:])))
   ck(len(r['qualified'])*n==256);ck(r['start']==t[idx[0]]);ck(r['end']==t[idx[-1]])
   ck(abs(r['persistence']-statistics.mean([p[j] for j in idx[-16:]]))<1e-9)
   for h in [16,64,128]:ck(abs(r['targets'][str(h)]-statistics.mean(p[c:c+h]))<1e-9);ck(r['horizon_seconds'][str(h)]==t[c+h-1]-t[c-1])
   for q in r['qualified'].values():
    ck(len(q['fields'])==29);views+=1
    for f in q['fields'].values():
     cells+=1;status[f['status']]=status.get(f['status'],0)+1;classes[f['class']]=classes.get(f['class'],0)+1
   ck(set(r['qualified'])==({'P'} if n==256 else {'P','V'}))
 counts[stage]={'groups':len(d),'views':sum(len(g['rows']) for g in d),'batteries':views,'field_cells':cells,'statuses':status,'class_cells':classes}
pred=json.loads((P/'HELD/PREDICTIONS.json').read_text());scores=json.loads((P/'HELD/SCORES.json').read_text());ck(len(pred)==1944)
keys={r['key'] for r in pred};ck(keys==set(scores));N=0
for k in sorted(keys):
 ms=[]
 for i in [4,22]:
  errs=[r['pred']-r['target'] for r in pred if r['key']==k and r['i']==i];ck(len(errs)==6)
  mae=statistics.mean(map(abs,errs));rmse=math.sqrt(statistics.mean(x*x for x in errs));ck(abs(mae-scores[k][str(i)]['mae'])<1e-9);ck(abs(rmse-scores[k][str(i)]['rmse'])<1e-9);ms.append(mae);N+=1
 ck(abs(statistics.mean(ms)-scores[k]['mean_mae'])<1e-9)
out={'assertions':checks,'prediction_rows':len(pred),'score_groups':N,'counts':counts}
(P/'AUDIT.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(out)
