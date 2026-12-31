import pathlib,json,collections,hashlib
P=pathlib.Path(__file__).resolve().parent
a,b=[json.loads((P/f).read_text(),parse_constant=lambda s:(_ for _ in ()).throw(ValueError(s)))['result'] for f in ('CLI_PARENT_RESULT.json','CLI_RESULT.json')]
hits=[];checks=0
for rowa,rowb in zip(a['views'],b['views']):
 assert rowa['segment']==rowb['segment'];checks+=1
 for mode in ['raw','before_normalized']:
  va,vb=rowa[mode],rowb[mode]
  assert va['field_count']==vb['field_count']==29 and va['null']['values']==vb['null']['values'];checks+=1
  invalid=set()
  for k,f0 in {**va['fields'],**va['anchor_fields']}.items():
   f1={**vb['fields'],**vb['anchor_fields']}[k]; c,d=f0['calibration'],f1['calibration']
   assert f0['value']==f1['value'];checks+=1
   if d['status']=='NULL_DISPERSION_BELOW_NUMERICAL_RESOLUTION':
    invalid.add(k)
    assert d['z'] is None and d['rank_status']=='EMPIRICAL_RAW_DISTANCE_RANK_CONDITIONAL_NO_Z'
    hits.append(dict(segment=rowb['segment'],view=mode,field=k,old_z=c['z'],old_p=c['p_raw'],new_p=d['p_raw'],new_null_sd=d['null_sd'],reference_resolution=d['reference_resolution_contract']));checks+=1
   else:
    assert {k:v for k,v in c.items() if k not in ('p_adjusted','rejected')}=={k:v for k,v in d.items() if k not in ('p_adjusted','rejected')};checks+=1
  for c,d in zip(va['oriented_contrasts'],vb['oriented_contrasts']):
   assert (c['from'],c['to'])==(d['from'],d['to']);checks+=1
   if invalid.intersection([c['from'],c['to']]):
    assert d['signed_difference_z_from_minus_to'] is None and d['p_raw'] is None;checks+=1
   else:
    assert {k:v for k,v in c.items() if k not in ('p_adjusted','rejected')}=={k:v for k,v in d.items() if k not in ('p_adjusted','rejected')};checks+=1
assert len(hits)==5 and all(x['field']=='FisherInfo' for x in hits);checks+=1
out={'checks':checks,'original_holm':a['multiplicity'],'new_holm':b['multiplicity'],'hits':hits,'original_sha256':hashlib.sha256((P/'CLI_PARENT_RESULT.json').read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256((P/'CLI_RESULT.json').read_bytes()).hexdigest()}
(P/'CLI_AUDIT.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out,indent=2))
