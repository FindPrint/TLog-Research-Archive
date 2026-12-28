"""Read-only public expurgation and technical scope check. No raw-label export."""
from pathlib import Path
import hashlib,zipfile,json
R=Path(__file__).resolve().parents[1]

def direct_target(v):
 if isinstance(v,dict):return 'vb_mm' in v or any(direct_target(x) for x in v.values())
 if isinstance(v,list):return any(direct_target(x) for x in v)
 return False

def sha(b):return hashlib.sha256(b).hexdigest()

def main():
 p=R/'C/S83_C_Milling_Detrend_Public.zip';n_hash=0;json_count=0
 with zipfile.ZipFile(p) as z:
  names=set(z.namelist());assert len(names)==len(z.namelist())==28 and z.testzip() is None
  for line in z.read('MANIFEST.sha256').decode().splitlines():
   d,n=line.split(maxsplit=1);assert n in names and sha(z.read(n))==d;n_hash+=1
  assert n_hash==27
  assert all(not n.startswith('raw/') and not n.endswith(('.mat','.pdf','.zip')) and 'held_wear_trajectories' not in n for n in names)
  projections={f'{sp}/{nm}.public.json' for sp in ['dev','held'] for nm in ['predictions','measurements']};assert projections<=names
  assert {n for n in names if n.endswith('.png')}=={'held_case_scores.png','held_predictions_public.png'}
  for n in names:
   if n.endswith('.json'):assert not direct_target(json.loads(z.read(n))),n;json_count+=1
 d=R/'D';code=d/'TLog_V3_3_0_Universel_Candidate.py';hash0=sha(code.read_bytes());v=json.loads((d/'verify.json').read_text());a=json.loads((d/'build_audit.json').read_text());f=json.loads((d/'focused_contracts.json').read_text());s=json.loads((d/'selftest_all.json').read_text())
 assert hash0==v['monolith_sha256']==a['output_sha256']==f['candidate_sha256']=='84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3'
 assert code.stat().st_size==a['candidate_bytes']==855901 and a['sections']==24 and a['old_functions_unchanged']==328 and a['old_top_level_functions']==331 and len(a['central_routes'])==14
 assert v['theory_verified'] and v['registry_verified'] and v['sections_verified'] and f['all_passed'] and s['all_passed']
 assert set(a['old_functions_changed'])=={'main','v25_manifest','v30_capabilities'} and {'--detrend','--calibrate-flow'}<=set(a['central_routes'])
 print(json.dumps(dict(C={'asset':p.name,'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size,'entries':len(names),'hashes':n_hash,'json_without_direct_vb_mm':json_count,'projection_members':sorted(projections),'raw_sources_absent':True,'actual_label_figure_absent':True},D={'candidate_sha256':hash0,'candidate_bytes':code.stat().st_size,'section_count':24,'old_functions_preserved':328,'old_functions_total':331,'opt_in_routes':['--detrend','--calibrate-flow'],'validated_technical_file_identity_only':True,'no_scientific_adoption_claim':True}),sort_keys=True,indent=2))
if __name__=='__main__':main()
