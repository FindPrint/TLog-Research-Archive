import json,collections,itertools,argparse
from pathlib import Path
from campaign import CAT,center
p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);a=p.parse_args()
d=a.directory
j=json.loads((d/'h8_result.json').read_text());v=j['registry']['fields'];assert len(v)==29
counts=collections.Counter()
for role,r in j['role_reports'].items():
 for w in r['analysis']['windows']:
  f=w['representations']['raw']['fields'];assert set(f)==set(v)
  counts['raw_slots']+=len(f)
assert counts['raw_slots']==348
assert len(j['signed_profiles'])==348 and len(j['orientation_profiles'])==1044
assert len(j['all_role_sign_vectors'])==87
family=collections.Counter((x['h8_class'],x['status']) for x in j['signed_profiles'])
pairs=[(a,b) for a,b in itertools.combinations(CAT,2) if all(center(q,CAT[a])==center(q,CAT[b]) for q in ('axis','target','control','flux'))]
breaks={q:sum(center(q,CAT[a])!=center(q,CAT[b]) for a,b in pairs) for q in ('repeat','cadence','independent','reference','system_do','instrument_do')}
e=json.loads((d/'early_certificate_result.json').read_text())['views']['future']
assert e['fully_tested_compatible_ids']==['24'] and set(e['not_excluded_ids'])=={'16','24'}
assert e['questions']['context']['labels']==['-1'] and e['questions']['context']['status']=='ABSTAIN_INCOMPLETE_SUPPORT'
out={'raw_slots':348,'signed_profiles':348,'orientation_profiles':1044,'all_role_vectors':87,'family_status_counts':{'|'.join(k):v for k,v in sorted(family.items())},'exact_initial_alias_pairs':len(pairs),'alias_pairs_separated_on_declared_query':breaks,
     'early_certificate':{'L':['24'],'U':['16','24'],'projection_U_context':['-1'],'physical_not_certified':True,'v360_status':'ABSTAIN_INCOMPLETE_SUPPORT'}}
(d/'additional_audit.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
