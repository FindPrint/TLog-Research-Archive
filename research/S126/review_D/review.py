"""Aggregate-only review; never opens individual detail or source data."""
from pathlib import Path
from zipfile import ZipFile
import json,hashlib,math
P=Path(__file__).resolve().parents[3]/'s126/D'
def main():
 c=0
 def ck(v):
    nonlocal c
    assert v
    c+=1
 pub=P/'public';r=json.loads((pub/'results.json').read_bytes());p=json.loads((pub/'protocol.json').read_bytes());a=json.loads((pub/'audit.json').read_bytes())
 ck(hashlib.sha256((pub/'protocol.json').read_bytes()).hexdigest()==(pub/'protocol.sha256').read_text().split()[0]);ck(hashlib.sha256((pub/'source_metadata.json').read_bytes()).hexdigest()==p['source_metadata_sha256'])
 counts={'TRAIN':6,'CAL':3,'HELD':4}
 for s,n in counts.items():
    x=r['support'][s];ck(x['complete_subjects']==n);ck(x['qualified_events']==2*n);ck(x['refused_events']==0);ck(x['by_label']=={'2-Back':n,'Walking':n})
 ck(sum(2*n for n in counts.values())==r['qualified_events']==26)
 for k,v in r['field_status_counts'].items():
    s,h,view=k.split('/');ck(sum(v.values())==2*counts[s]*29);ck(v['AVAILABLE_CATEGORY']==2*counts[s])
 ck(sum(sum(x.values()) for x in r['field_status_counts'].values())==26*6*29==4524)
 ck(a['checks']['29_fields']==156);ck(a['checks']['source_hash']==39)
 for m,o in r['outputs'].items():
    q=o['metrics'];N=q['n_qualified_HELD'];ck(N==8)
    ck(N==q['empty']+q['ambiguity']+q['singleton']);ck(q['singleton']==q['singleton_correct']+q['singleton_errors'])
    ck(math.isclose(q['coverage'],q['covered_true']/N));ck(math.isclose(q['singleton_coverage'],q['singleton']/N))
    ck(math.isclose(q['singleton_conditional_error'],q['singleton_errors']/q['singleton']))
    ck(math.isclose(q['correct_singleton_rate'],q['singleton_correct']/N))
    if 'catalogue' in o:
      x=o['catalogue'];ck(x['train_profiles']==12);ck(x['cal_profiles']==6);ck(len(x['fields'])==x['n_coordinates']==(71 if m=='F3' else 21))
 q=r['outputs']['F3']['metrics'];s=r['outputs']['DIRECT_SIGN']['metrics']
 ck(r['event_support_gate'] and not r['joint_gate'])
 ck(not (q['coverage']>=.9 and q['singleton_coverage']>=.5 and q['singleton_conditional_error']<=.1 and q['correct_singleton_rate']>=s['correct_singleton_rate']))
 ck(a['direct_sign_error_by_activity']=={'2-Back/correct':1,'2-Back/wrong':3,'Walking/correct':3,'Walking/wrong':1})
 z=a['exploratory_dominant_rejection_coordinate']
 ck(sum(z['F3']['max_coordinate_on_failed_true_label'].values())==8-q['covered_true'])
 ck(z['F3']['forced_nearest_descriptive']['unique_correct']==3);ck(z['DIRECT']['forced_nearest_descriptive']['unique_correct']==7)
 # Zip directory only before reading anything; strict allowlist and manifest entries, no individual measurements.
 allowed={f.name for f in pub.iterdir() if f.is_file()}
 archives={}
 for path in sorted(P.glob('*.zip')):
    with ZipFile(path) as f:
      names=f.namelist();ck(len(set(names))==len(names));ck(not any(any(b in x.lower() for b in ('detailed','raw','records','source.zip')) for x in names))
      # Inspect names only; only synthetic software / aggregate result / source provenance are allowed.
      ck(all(x.split('/')[-1] in allowed or x.split('/')[-1] in {'SHA256SUMS.txt','ARCHIVE_SHA256SUMS.txt','ARCHIVE_SHA256SUMS','audit_replay.json','results_replay.json'} for x in names))
      ck(f.testzip() is None)
      manifests={}
      for x in names:
        if 'SHA256SUMS' not in x:continue
        rows=f.read(x).decode().splitlines();seen=set()
        for row in rows:
          h,n=row.split(maxsplit=1);n=str(Path(x).parent / n.strip())
          ck(hashlib.sha256(f.read(n)).hexdigest()==h);seen.add(n)
        if '/' not in x:ck(seen==set(names)-{x})
        manifests[x]=len(seen)
      archives[path.name]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'members':len(names),'manifests':manifests}
 return {'checks':c,'events':26,'slots':4524,'HELD_subjects':4,'archives':archives,'scope':'aggregate results and manifests only, no individual measurements opened'}
if __name__=='__main__':print(json.dumps(main(),sort_keys=True,indent=2))
