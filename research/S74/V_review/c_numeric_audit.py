"""Independent archive reaggregation and frozen coefficient feature-order audit; no engine or refit."""
import collections,itertools,json,hashlib,math,sys,zipfile
from pathlib import Path
import numpy as np
P=Path(__file__).parent;N=0
def ck(t):
 global N
 assert t;N+=1
def near(a,b):return np.allclose(a,b,atol=1e-11,rtol=1e-11,equal_nan=True)
def main(p):
 z=zipfile.ZipFile(p);ck(z.testzip() is None);ck(len(z.namelist())==len(set(z.namelist())));get=z.read;j=lambda n:json.loads(get(n));sha=lambda b:hashlib.sha256(b).hexdigest()
 m={b:a for a,b in (line.split()for line in get('MANIFEST.sha256').decode().splitlines())};ck(set(z.namelist())==set(m)|{'MANIFEST.sha256'})
 for b,a in m.items():ck(sha(get(b))==a)
 seals={}
 for name in ('FREEZE.sha256','DEV.sha256'):
  rows=[x.split()for x in get(name).decode().splitlines()]
  for a,b in rows:ck(sha(get(b))==a)
  seals[name]=len(rows)
 F=j('DEV/FIT.json');D=j('DEV/RAW.json');H=j('HELD/RAW.json');E=j('HELD/RESULTS.json');M=F['models'];B=E['predictions'];R=E['results'];ck(len(M)==94);ck(len(B)==94)
 ck(M['H4']==M['H5']==M['H7core']);ck(B['H4']==B['H5']==B['H7core'])
 quality={};counts={}
 for phase,rows in enumerate((D,H)):
  ck(len(rows)==64)
  q=collections.Counter();bas=0;cells=0
  for i,r in enumerate(rows):
   bits=[int(bool(i&(1<<k)))for k in range(6)];ck(r['i']==i and r['phase']==phase and r['bits']==bits)
   o=r['oracle'];ck(o['confining']==bool(bits[0])and o['saturation_transfer']==bool(bits[1])and o['transition_index']==(128 if bits[2]else None));ck(o['q']==1+2*bits[4] and near(o['lyapunov_continuous'],math.log(2+phase)if bits[5]else 0));ck(o['pole']==((.25,.92),(.50,.97))[phase][bits[3]])
   ck(len(r['raw_A'])==256 and len(r['raw_extra'])==len(r['raw_red'])==2)
   ck(all(len(a)==128 for a in r['raw_extra']+r['raw_red']));ck(len(r['qualified']['fields'])==29)
   bas+=1;cells+=29
   for a in r['quality']:
    ck(len(a['qualified']['fields'])==29);q[a['type']+':'+a['qualified']['status']]+=1;bas+=1;cells+=29
    if a['type']=='gap':ck(sum(v is None for v in a['values'])==4)
    if a['type']=='constant':ck(len(set(a['values']))==1)
  ck(q=={'gap:REFUSED_PREFLIGHT':2,'constant:REFUSED_PREFLIGHT':2,'quantized:AVAILABLE_DESCRIPTIVE':2,'clean:AVAILABLE_DESCRIPTIVE':2});quality[str(phase)]=dict(q);counts[str(phase)]=dict(groups=len(rows),batteries=bas,fields=cells)
 Y=np.array([r['bits']for r in H]);Y0=np.array([r['bits']for r in D]);ck(np.array_equal(Y,Y0));ck(np.all(Y.sum(0)==32))
 def arm(k):return 'red'if k in ('S_red','UniformRed','H7red')else 'extra'if k in ('S_extra','UniformExtra','H7extra','Chain')or k.startswith('Pseudo')else 'none'
 ww={};scores={};errors={}
 for k,v in M.items():
  pre=F['prep'][arm(k)];sq=collections.Counter();flat=sum(v['groups'],[]);ck(len(set(flat))==len(flat))
  for f,w in v['weights'].items():
   width=len(pre[f]['cat'])+2 if 'cat'in pre[f]else 2
   sq['simple' if f.startswith('S') and f[1:].isdigit()else'added']+=width*w*w
  ck(near(sq['simple'],1) and near(sq['added'],bool(flat)));ck(near(v['ridge']['df'],8)and v['ridge']['rank']>8)
  if k.startswith('Pseudo'):ck(sorted(map(len,v['groups']))==[2,2,5,6,7,11]);ck(set(flat)==set(sum(M['H7extra']['groups'],[])))
  pp=np.array(B[k]);ck(pp.shape==(64,6)and np.isfinite(pp).all() and ((pp>=0)&(pp<=1)).all());d=(Y-pp)**2
  scores[k]=float(d.mean());errors[k]=((pp>=.5)!=Y).sum(0).tolist();ck(near(scores[k],R[k]['brier'])and near(d.mean(0),R[k]['axis_brier']));ck(errors[k]==R[k]['errors'])
  ww[k]={'simple':sq['simple'],'added':sq['added'],'fields':len(flat),'df':v['ridge']['df']}
 rng=np.random.default_rng(np.random.SeedSequence([7403001,100]));idx=rng.integers(64,size=(5000,64));tests={}
 for ref in ('UniformExtra','H7red','H7core','S_extra'):
  d=((Y-np.asarray(B[ref]))**2-(Y-np.asarray(B['H7extra']))**2).mean(1);ci=np.quantile(d[idx].mean(1),[.025,.975]);w=int(sum(d>1e-12));l=int(sum(d<-1e-12));pval=math.fsum(math.comb(w+l,k)/2**(w+l)for k in range(w,w+l+1))if w+l else 1.
  a=E['tests'][ref];ck(near([d.mean(),*ci,w,l,pval],[a['gain'],*a['CI95'],a['wins'],a['losses'],a['p']]));tests[ref]=dict(gain=float(d.mean()),ci=ci.tolist(),p=pval,wins=w,losses=l)
 adj=0
 for i,(k,v)in enumerate(sorted(tests.items(),key=lambda x:x[1]['p'])):
  adj=max(adj,min(1,v['p']*(4-i)));v.update(holm=adj,passed=bool(v['gain']>=.01 and v['ci'][0]>0 and adj<=.05));ck(v['passed']==E['tests'][k]['passed']and near(adj,E['tests'][k]['holm']))
 pseudo=sum(scores[f'Pseudo{i:02}']<=scores['H7extra']for i in range(16));ck(pseudo==1)
 code=np.max(Y*np.arange(1,7),axis=1);cc=np.bincount(code,minlength=7);cent=np.array([Y[code==k].mean(0)for k in range(7)]);ck(cc.tolist()==[1,1,2,4,8,16,32]);ck(np.array_equal(cent,F['chain_centroids']))
 ambiguous=int(sum(len(row)*sum((row[0]!=0)&(row[0]!=1)) for row in [cent[k:k+1] for k in range(7)])) if False else int(sum(cc[k]*sum((cent[k]>0)&(cent[k]<1))for k in range(7)))
 hamming=float(np.minimum(cent[code],1-cent[code]).sum()/Y.size);oracle=float(np.square(Y-cent[code]).mean());ck(ambiguous==258 and near(hamming,129/384)and near(oracle,.16796875))
 # Frozen coefficient input order audit: source fit f_row makes S0..S10 in insertion order;
 # JSON sort_keys serializes prep lexically; design's held skeys iterates loaded prep.
 # Reconstruct only the fixed Simple model both ways to demonstrate discrepancy, not refit.
 n=len(H[0]['simple']);train_order=[f'S{i}'for i in range(n)];held_order=[f for f in F['prep']['none']if f.startswith('S')and f[1:].isdigit()]
 ck(len(train_order)==len(held_order) and train_order!=held_order)
 def simple_design(order):
  cols=[]
  for f in order:
   pre=F['prep']['none'][f];i=int(f[1:]);x=np.array([r['simple'][i]for r in H]);v=np.clip((x-pre['m'])/pre['s'],-8,8)if pre['s'] else np.zeros_like(x)
   cols.append(np.c_[v,np.zeros_like(v)]*M['S']['weights'][f])
  return np.column_stack(cols)
 coef=np.asarray(M['S']['ridge']['coef']);inter=np.asarray(M['S']['ridge']['intercept'])
 pa=np.clip(simple_design(held_order)@coef+inter,0,1);pb=np.clip(simple_design(train_order)@coef+inter,0,1)
 ck(near(pa,np.asarray(B['S'])));ck(not near(pb,pa))
 order_audit={'training_feature_order':train_order,'serialized_held_feature_order':held_order,'actual_serialized_prediction_matches':True,'max_abs_difference_from_fit_order':float(np.max(abs(pa-pb))),'affected_block':'simple shared by all 94 models; equal shape/weight equality cannot reveal permutation','consequence':'Confirmed software deployment mismatch, original scores descriptive of mismatched program only; gate results cannot validate intended model. Post-hoc deterministic order correction on same HELD not fresh scientific validation.'}
 # Check archive source constant by text and trusted separately supplied unchanged source.
 src=P.parents[1]/'s73/root/kit/TLog_V3_2_5_Universel_Candidate.py';expected='e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc';ck(sha(src.read_bytes())==expected);ck(expected in get('run.py').decode())
 return dict(archive_sha256=sha(Path(p).read_bytes()),crc=True,manifest_entries=len(m),seals=seals,engine_sha256=expected,checks=N,counts=counts,C7_qualification=quality,models=len(M),prediction_cells=len(B)*64*6,weights=ww,alias_identical=True,scores=scores,errors=errors,tests=tests,original_program_gate_count=sum(v['passed']for v in tests.values()),pseudo_atleast_as_good=pseudo,forced_chain=dict(counts=cc.tolist(),exact_tuple_bound=7/64,ambiguous_bits=ambiguous,oracle_hamming=hamming,oracle_brier=oracle),order_audit=order_audit)
if __name__=='__main__':
 x=main(sys.argv[1]);(P/'C_AUDIT.json').write_text(json.dumps(x,sort_keys=True,indent=2)+'\n');print('PASS archived scores/FAIL coefficient order',N)
