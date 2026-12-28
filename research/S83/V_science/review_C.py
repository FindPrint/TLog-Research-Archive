"""Independent targeted S83-C review. Raw vendor files read locally, never exported.
Verify case identifiers/label presence, paired group losses and exact sign test,
source provenance, public projection stripping. Output aggregates only.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import argparse,hashlib,json,math,itertools,zipfile,re
from pathlib import Path
import numpy as np
from scipy.io import loadmat
R=Path(__file__).resolve().parents[1];C=R/'C';N=0

def ck(v,l):
 global N
 if not bool(v):raise AssertionError(l)
 N+=1

def close(a,b,l,tol=1e-10):
 if a is None or b is None:ck(a is None and b is None,l)
 else:ck(np.allclose(a,b,rtol=tol,atol=tol),l)
def read(f):return json.loads((C/f).read_text())
def ver(f):
 for row in (C/f).read_text().splitlines():
  digest,path=row.split(maxsplit=1);q=C/path.lstrip('* ');ck(hashlib.sha256(q.read_bytes()).hexdigest()==digest,'manifest '+f)
def mean(v):return math.fsum(v)/len(v)

def compare(a,b):
 c={}
 for r in a:ck(r['case']>=1 and r['case']<=16,'case valid')
 aa={(r['case'],r['run']):r for r in a};bb={(r['case'],r['run']):r for r in b};ck(set(aa)==set(bb) and len(aa)==len(a) and len(bb)==len(b),'pair keys')
 for case in sorted({r['case'] for r in a}):
  keys=[k for k in sorted(aa) if k[0]==case];ra=[k for k in keys if aa[k]['vb_mm'] is not None and aa[k]['pred_mm'] is not None];rb=[k for k in keys if bb[k]['vb_mm'] is not None and bb[k]['pred_mm'] is not None];both=sorted(set(ra)&set(rb))
  ck(all(aa[k]['vb_mm']==bb[k]['vb_mm'] for k in both),'paired target same, no output')
  if len(both)>=3:
   ma=mean([abs(aa[k]['pred_mm']-aa[k]['vb_mm']) for k in both]);mb=mean([abs(bb[k]['pred_mm']-bb[k]['vb_mm']) for k in both])
  else:ma=mb=None
  c[str(case)]={'common_n':len(both),'ref_n':len(ra),'cand_n':len(rb),'ref_mae':ma,'cand_mae':mb,'gain':ma-mb if ma is not None else None}
 return c

def score(a):
 out={}
 for case in sorted({r['case'] for r in a}):
  r=[abs(v['pred_mm']-v['vb_mm']) for v in a if v['case']==case and v['pred_mm'] is not None and v['vb_mm'] is not None];out[str(case)]={'n':len(r),'mae':mean(r) if len(r)>=3 else None}
 return out

def check_score_summary(pred,summary):
 checked=0
 for group,v in pred.items():
  for branch,w in v.items():
   for learner,rows in w.items():
    g=score(rows);q=summary['scores'][group][branch][learner];ck(sum(v['n'] for v in g.values())==q['n_eval'],'score n_eval');ck(sum(v['mae'] is not None for v in g.values())==q['groups_eval'],'score group count');
    for k,x in g.items():
     ck(x['n']==q['by_case'][k]['n'],'score per case n');close(x['mae'],q['by_case'][k]['mae'],'score MAE')
    ma=mean([x['mae'] for x in g.values() if x['mae'] is not None]) if all(x['mae'] is not None for x in g.values()) else None;close(ma,q['balanced_mae'],'balanced score');checked+=1
 return checked

def check_comparison(ref,cand,old,primary):
    q=compare(ref,cand);ck(set(q)==set(old['by_case']),'pair keys')
    for k,r in q.items():
     for j,v in r.items():close(v,old['by_case'][k][j],'by case pair comparison')
    v=[g for g in q.values() if g['gain'] is not None];ck(len(v)==old['n_groups'],'groups evaluated')
    ret={'groups':len(v),'per_case_common_n':{k:r['common_n'] for k,r in q.items()}}
    if len(v)==8:
     a=mean([g['ref_mae'] for g in v]);b=mean([g['cand_mae'] for g in v]);d=np.array([g['gain'] for g in v]);gain=float(d.mean());rel=gain/a if a>0 else None;close(a,old['ref_balanced_mae'],'balanced ref');close(b,old['cand_balanced_mae'],'balanced candidate');close(gain,old['gain_mm'],'gain');close(rel,old['relative_gain'],'relative gain');ret.update(ref=a,candidate=b,gain=gain,relative_gain=rel)
     if primary:
      rng=np.random.default_rng(83003);ci=np.quantile(d[rng.integers(0,len(d),size=(20000,len(d)))].mean(axis=1),[.025,.975]);
      # exhaustive normalized signs with group means; independent scalar fsum.
      perm=[math.fsum(float(s)*x for s,x in zip(sig,d))/len(d) for sig in itertools.product([-1,1],repeat=len(d))];p=sum(x>=gain-1e-14 for x in perm)/len(perm)
      close(ci,old['ci95'],'CI');close(p,old['p'],'exact p');ret.update(ci95=ci.tolist(),p=p,signed_means=len(perm))
    else:
     for k in ['gain_mm','ref_balanced_mae','cand_balanced_mae','relative_gain','p','ci95']:ck(old[k] is None,'not estimable group coverage')
    return ret

def source_check():
 # Only local official archive and metadata, not any outside records. No endpoint values printed.
 ver('SOURCE_HASHES.sha256');raw=C/'raw/mill.zip';
 with zipfile.ZipFile(raw) as z:
  ck(z.testzip() is None,'source CRC');ck(set(z.namelist())=={'mill.mat','Readme.pdf'},'source members')
  for n in z.namelist():ck(hashlib.sha256(z.read(n)).hexdigest()==hashlib.sha256((C/'raw'/n).read_bytes()).hexdigest(),'source member hash')
 v=loadmat(C/'raw/mill.mat',simplify_cells=True)['mill'];cases={}
 for m in v:
  case=int(m['case']);run=int(m['run']);a=np.asarray(m['VB']);target=float(a.flat[0]) if a.size==1 else None
  if target is not None and (not math.isfinite(target) or target<0):target=None
  ck((case,run) not in cases,'no duplicate case-run');cases[case,run]=target
 ck(len(cases)==167 and set(k[0] for k in cases)==set(range(1,17)),'source 167 runs/16 cases');return cases

def strip(v):
 if isinstance(v,dict):return {k:strip(x) for k,x in v.items() if k!='vb_mm'}
 if isinstance(v,list):return [strip(x) for x in v]
 return v

def has_vb_key(v):
 if isinstance(v,dict):return 'vb_mm' in v or any(has_vb_key(x) for x in v.values())
 if isinstance(v,list):return any(has_vb_key(x) for x in v)
 return False

def check_projection(proj):
 total=0
 for split in ['dev','held']:
  for item in ['measurements','predictions']:
   p=proj/split/(item+'.public.json');a=json.loads(p.read_text());b=read(split+'/'+item+'.json');ck(a==strip(b),'public projection exact except key removal');ck(not has_vb_key(a),'no raw target VB keys');total+=1
 return total

def review(parent):
 for f in ['FROZEN_PREDEV.sha256','FIT_FROZEN.sha256','AUDIT_PREHELD.sha256','PUBLIC_PROJECTION.sha256']:ver(f)
 cases=source_check();allresult={}
 for split,ss in [('dev',set(range(1,9))),('held',set(range(9,17)))]:
  rows=read(split+'/measurements.json');p=read(split+'/predictions.json');s=read(split+'/summary.json');d={(r['case'],r['run']):r for r in rows};expected={k for k in cases if k[0] in ss};ck(set(d)==expected and len(d)==len(rows),'case-run source alignment')
  for k,r in d.items():
   close(cases[k],r['vb_mm'],'raw measured endpoint private check');ck(r['target_status']==('MEASURED' if cases[k] is not None else 'MISSING_NOT_IMPUTED'),'no interpolated target')
   if r['macro_status']=='OK':ck(r['macro']['prior_runs']==[r['run']-3,r['run']-2,r['run']-1],'macro causal support')
  ck(len(d)==s['rows'] and sum(r['status']=='OK' for r in rows)==s['valid_micro'] and sum(r['macro_status']=='OK' for r in rows)==s['valid_macro'] and sum(r['vb_mm'] is not None for r in rows)==s['target_observed'],'summary row/support counts')
  nfields=0
  for r in rows:
   if r['status']=='OK':
    for ch in ['smcAC','AE_table']:
     for view in ['raw','resid']:ck(len(r['f3'][ch][view]['fields'])==29,'29 fields');nfields+=1
  ck(nfields==s['f3_batteries'],'F3 battery count');scoremodels=check_score_summary(p,s);prim={};sec={};pvals=[]
  for learner in ['ridge','et']:
   for ref,cand in [('BASE','RAW'),('RAW','RESID'),('RAW','PAIR')]:
    k=f'{learner}:{cand}_vs_{ref}';q=check_comparison(p['micro'][ref][learner],p['micro'][cand][learner],s['primary'][k],True);prim[k]=q;pvals.append(q.get('p',1.))
  order=sorted(prim,key=lambda k:prim[k].get('p',1.));val=0.
  for i,k in enumerate(order):
   q=prim[k];old=s['primary'][k];val=max(val,min(1.,q.get('p',1.)*(len(order)-i)));q['p_holm']=val if 'p' in q else None;close(q['p_holm'],old['p_holm'],'Holm');q['pass']=bool(q['groups']==8 and q['gain']>=.01 and q['relative_gain'] is not None and q['relative_gain']>=.10 and q['ci95'][0]>0 and q['p_holm']<=.05);ck(q['pass']==old['criterion'],'criterion')
  for group,m in s['secondary'].items():
   sec[group]={}
   for k,v in m.items():
    l,branches=k.split(':');c,r=branches.split('_vs_');sec[group][k]=check_comparison(p[group][r][l],p[group][c][l],v,False)
  adopt=any(all(prim[f'{l}:{branch}_vs_RAW']['pass'] and sec['micro'][f'{l}:{branch}_vs_BASE'].get('gain') is not None and sec['micro'][f'{l}:{branch}_vs_BASE']['gain']>=0 for l in ['ridge','et']) for branch in ['RESID','PAIR']);ck(adopt==s['adoption'],'adoption')
  allresult[split]=dict(rows=len(rows),valid_micro=s['valid_micro'],valid_macro=s['valid_macro'],observed=s['target_observed'],F3_batteries=nfields,individual_models_scored=scoremodels,cases=len(ss),primary=prim,adopt=adopt,secondary_model_pairs=sum(len(x) for x in sec.values()))
 proj=C/'public_stage';ck(proj.exists(),'public projection exists');projections=check_projection(proj)
 # New within archived parent source index and textual research documents; no global literature novelty claim.
 patterns=re.compile(r'milling[ ._%+-]*wear|milling data set|NASA[ ._-]*Milling|mill\.zip|data\.nasa\.gov/docs/legacy/mill',re.I)
 files=[p for p in parent.rglob('*') if p.is_file() and (p.name.startswith('SOURCES') or p.suffix.lower()=='.md')];hits=[]
 for file in files:
  try:
   if patterns.search(file.read_text(errors='replace')):hits.append(file.relative_to(parent).as_posix())
  except OSError:continue
 ck(not hits,'source already in selected parent files')
 return dict(status='PASS',assertions=N,source_case_runs=len(cases),source_donor='UC Berkeley BEST Lab',source_license_scope='NASA dataset catalogue public; other-license-specified display, metadata generic government-works link, no file-specific third-party license established',source_catalogue='https://data.nasa.gov/dataset/milling-wear',source_archive='https://data.nasa.gov/docs/legacy/mill.zip',novelty_checked_files=len(files),novelty_matches=len(hits),source_projection_files_exact=projections,VB_raw_key_absent=True,output_scope='aggregates only, no vendor endpoint labels',results=allresult)

if __name__=='__main__':
 pa=argparse.ArgumentParser();pa.add_argument('--parent',type=Path);args=pa.parse_args();parent=args.parent or next((R/'root'/'parent').iterdir());print(json.dumps(review(parent),sort_keys=True,indent=2,allow_nan=False))
