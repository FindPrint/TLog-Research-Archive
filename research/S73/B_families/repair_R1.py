from run import *
def repair(a):
 split,j,i=a;rng=np.random.default_rng(731000+100*j+i);obs,y,lab,o=sim(split,j,rng);old=json.loads((P/'DEV_R0'/f'{j}_{i:02}.json').read_text())
 assert all(np.array_equal(obs[c],old['obs'][c]) for c in CHAN) and np.array_equal(y,old['y']) and lab==old['lab']
 nn={};changes=[]
 for n,c in itertools.product(PAST,CHAN):
  z=obs[c][256-n:256];key=f'{n}/{c}';new=battery(z[rng.permutation(n)],'ordered_time');nn[key]=clean(new)
  prev=old['nulls'][key]
  changes.append(dict(key=key,raw_equal=clean(new['raw'])==prev['raw'],qual_equal=clean(new['qual'])==prev['qual'],status_changed=[k for k in FIELD if new['st'][k]!=prev['st'][k]]))
 old['nulls']=nn
 return old,changes
if __name__=='__main__':
 d=P/'DEV';d.mkdir(exist_ok=True);aud=P/'R1_AUDIT';aud.mkdir(exist_ok=True)
 todo=[a for a in args('DEV') if not (d/f'{a[1]}_{a[2]:02}.json').exists()]
 with concurrent.futures.ProcessPoolExecutor(max_workers=2) as pool:
  for a,(r,v) in zip(todo,pool.map(repair,todo)):
   dump(d/f'{a[1]}_{a[2]:02}.json',r);dump(aud/f'{a[1]}_{a[2]:02}.json',v);print(a,flush=True)
