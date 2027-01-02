"""Independent source, support, score and interval set checks; aggregates only."""
import argparse,csv,json,math,hashlib
from pathlib import Path
from collections import defaultdict,Counter
import numpy as np
P=Path(__file__).resolve().parent
def main(data,result,detail):
 p=json.loads((P/'protocol.json').read_text());s=json.loads((P/'source_metadata.json').read_text());r=json.loads(Path(result).read_text());d=json.loads(Path(detail).read_text())
 c=Counter()
 def ck(q,k):
  assert q,k
  c[k]+=1
 rows=d['rows'];by={(x['label'],x['i']):x for x in rows};ref={(x['label'],x['i']):x for x in d['refusals']}
 for obj in s['files']:
  path=Path(data)/Path(obj['path']).name;b=path.read_bytes();ck(len(b)==obj['size'] and hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==obj['sha'],'source_git_blob')
  ck(hashlib.sha256(b).hexdigest()==r['source'][path.name]['sha256'],'source_SHA256')
  if path.name=='df_properties.csv':continue
  lab='forced' if 'transitions' in path.name else 'fixed';groups=defaultdict(list)
  for a in csv.DictReader(b.decode().splitlines()):groups[int(a['tsid'])].append((float(a['Time (s)']),float(a['Pressure (kPa)']),float(a['transition time (s)' if lab=='forced' else 'Voltage (V)'])))
  for split,ids in p['splits'][lab].items():
   for i in ids:
    ck(((lab,i) in by)!=((lab,i) in ref),'group_ledger')
    if (lab,i) in ref:continue
    z=np.array(groups[i]);x=by[lab,i]
    ck(x['split']==split,'disjoint_split')
    ck(np.all(np.isfinite(z)) and np.all(abs(np.diff(z[:,0])-.0005)<=1e-8),'axis')
    ck(len(set(z[:,2]))==1,'single_control')
    if lab=='forced':w=z[z[:,0]<=z[0,2]-.25][-2400:];ck(w[-1,0]<=z[0,2]-.25,'guard')
    else:
     a=(len(z)-2400)//2;w=z[a:a+2400]
    ck(len(w)==2400 and w[0,0]==x['start'] and w[-1,0]==x['end'],'window_support')
    for n in (128,256,512):
     for side,seq in [('EARLY',w[:512,1][-n:]),('LATE',w[-512:,1][-n:])]:
      v=x['views'][str(n)][side]
      sd=math.sqrt(sum((y-np.mean(seq))**2 for y in seq)/(n-1))
      ck(abs(v['direct']['sd']-sd)<1e-12,'direct_SD')
      u,v0=seq[:-1],seq[1:];corr=np.dot(u-u.mean(),v0-v0.mean())/(np.linalg.norm(u-u.mean())*np.linalg.norm(v0-v0.mean()))
      ck(abs(corr-v['direct']['lag1'])<1e-12,'direct_AC')
      ck(len(v['fields'])==29,'29_fields')
 ck(len(by)+len(ref)==29,'groups')
 train=[x for x in rows if x['split']=='TRAIN'];cal=[x for x in rows if x['split']=='CAL'];held=[x for x in rows if x['split']=='HELD']
 for mode,z in r['model_scores'].items():
  for model,v in z.items():
   pred=d['model_predictions'][mode][model];y=[x['label']=='forced' for x in held]
   loss=[(p-q)**2 for p,q in zip(pred,y)]
   ck(abs(math.fsum(loss)/len(loss)-v['brier'])<1e-12,'Brier')
   ck(abs(sum((p>=.5)==q for p,q in zip(pred,y))/len(y)-v['accuracy'])<1e-12,'accuracy')
 for mode,z in r['catalogue'].items():
  def ft(x):return {'D/'+k:v for k,v in x['direct_delta'].items()}|({'F/'+k:v for k,v in x['fdelta'].items()} if mode=='UNION' else {})
  coords=[];spans=[]
  for k in sorted(ft(train[0])):
   a=[ft(x)[k] for x in train]
   if any(v is None for v in a):continue
   span=max(a)-min(a)
   if span<=32*np.spacing(max(abs(v) for v in a)):continue
   coords.append(k);spans.append(span)
  ck(coords==z['coordinates'],'train_coordinates')
  bands={}
  for lab in ('forced','fixed'):
   vals=[[ft(x)[k] for k in coords] for x in train if x['label']==lab]
   lo=np.array([min(q) for q in zip(*vals)]);hi=np.array([max(q) for q in zip(*vals)])
   scores=[]
   for x in cal:
    if x['label']!=lab:continue
    v=[ft(x)[k] for k in coords]
    scores.append(None if None in v else max(max(a-b,b-c0,0)/s for a,b,c0,s in zip(lo,v,hi,spans)))
   rank=math.ceil((len(scores)+1)*.8);q=sorted(scores,key=lambda x:(x is None,x or 0))[rank-1] if rank<=len(scores) else None
   ck(rank==z['calibration'][lab]['rank'] and q==z['calibration'][lab]['q'],'CAL_group_rank')
   bands[lab]=None if q is None else (lo-q*np.array(spans),hi+q*np.array(spans))
  allstats=[Counter() for _ in range(3)]
  for x,rr in zip(held,d['catalogue_predictions'][mode]):
   v=[ft(x)[k] for k in coords];lastp=None;lastr=None
   for j,labelled in enumerate(rr['radii']):
    radius=labelled['radius'];poss=[];rob=[];unk=[]
    for lab,b in bands.items():
     if b is None:poss.append(lab);unk.append(lab);continue
     lo,hi=b;nonempty=True;whole=True;unknown=False
     for a,l,u,s in zip(v,lo,hi,spans):
      if a is None:unknown=True;continue
      nonempty &= a+radius*s>=l and a-radius*s<=u
      whole &= a-radius*s>=l and a+radius*s<=u
     if nonempty:
      poss.append(lab)
      if unknown:unk.append(lab)
      elif whole:rob.append(lab)
    ck(poss==labelled['possible'] and rob==labelled['robust'] and unk==labelled['unknown'],'exact_interval_sets')
    if j:ck(set(lastp)<=set(poss) and set(rob)<=set(lastr),'monotonicity')
    else:ck(poss==rob or bool(unk),'zero_radius')
    lastp=poss;lastr=rob
    st=allstats[j];st['true_possible']+=x['label'] in poss;st['true_robust']+=x['label'] in rob;st['singleton_correct']+=poss==[x['label']];st['singleton_wrong']+=len(poss)==1 and poss!=[x['label']];st['unknown_support']+=bool(unk);st['empty']+=not poss;st['ambiguous']+=len(poss)>1
  for st,v in zip(allstats,z['statistics']):
   ck(all(st[k]==v[k] for k in ('true_possible','true_robust','singleton_correct','singleton_wrong','unknown_support','empty','ambiguous')),'interval_summary')
 ck(not r['joint_gate'],'joint_gate_failed')
 return {'assertions':sum(c.values()),'checks':dict(c),'scope':'independent source and scoring arithmetic, nonconformity rank, possible/robust sets, not independent model fitting; same-group small calibration no physical guarantee'}
if __name__=='__main__':
 a=argparse.ArgumentParser()
 for k in ('data','result','detail','output'):a.add_argument('--'+k,required=True)
 o=a.parse_args();Path(o.output).write_text(json.dumps(main(o.data,o.result,o.detail),sort_keys=True,indent=2)+'\n')
