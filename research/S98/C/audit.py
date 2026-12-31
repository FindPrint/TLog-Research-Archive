#!/usr/bin/env python3
import json,hashlib,math
from pathlib import Path
root=Path(__file__).resolve().parent
q=json.loads((root/'QUALIFICATION.json').read_text());a=json.loads((root/'ATTRIBUTES.json').read_text());checks=[]
def check(name,cond):
    if not cond:raise AssertionError(name)
    checks.append(name)
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
check('protocol exact pre-measurement freeze',sha('PROTOCOL.md')=='8b1658d218eb4db9069044d8aaf6e19308704fd49e8a1de3bb2bd952daa8fb1d')
check('stop status',q['status']=='BLOCKED_SUPPORT_NOT_CERTIFIED')
check('no qualified actual pairs',q['qualified_pairs']==0)
check('no score',q['held_scores'] is None)
for k,v in q['criteria'].items():check('unqualified '+k,v is False)
check('manifest count',q['manifest_instrument_count']==49)
check('sum site files',sum(q['catalogue_no2_by_site'].values())==q['catalogue_no2_file_count']==42)
check('counts by site',q['catalogue_no2_by_site']==dict(maqs=34,laqs=4,fishergate=4))
check('no unparsed paths',not q['unparsed_no2_filenames'])
check('no unknown IDs',not q['ids_unmatched_manifest'])
check('known devices less than total manifest',q['distinct_no2_device_ids']==34)
check('eight cross-site IDs',len(q['cross_site_ids_maqs'])==8)
for id,sites in q['cross_site_ids_maqs'].items():check('two sites and MAQS '+id,len(sites)==2 and 'maqs' in sites)
check('six path metadata records',len(q['selected_path_records'])==6)
for x in q['selected_path_records']:
    check('catalogue digest '+x['path'],len(x['md5'])==32 and x['size']>0)
    p={i['var_id']:i for i in x['phenomena']};check('NO2 ppb '+x['path'],p['no2']['units']=='ppb')
    check('qc calibration sensor metadata '+x['path'],{'qc_flag_no2','qc_flag_reason_no2','calibration','sensornumber','time'}<=p.keys())
check('selected file total catalogue bytes',sum(x['size'] for x in q['selected_path_records'])==243390928)
zen=[x for x in q['network_observations'] if x['label'].startswith('zenodo_')]
check('seven blocked Zenodo paths',len(zen)==7 and all(x['status']==403 for x in zen))
by={x['label']:x for x in q['network_observations']}
for key in ('maqs','laqs','fishergate','instrument_list','dataset_meta','ceda_licence','reference_manchester_catalogue','reference_york_catalogue','reference_london_catalogue','candidate_ncdas','candidate_ncdds'):check(key+' access status',by[key]['status']==200)
check('bounded byte range',by['candidate_nc_prefix']['status']==206 and by['candidate_nc_prefix']['bytes_read']==4096)
check('classic NetCDF magic',q['nc_prefix_magic'].startswith('43444601'))
check('exact DAP attribute replay',a['sha256']==by['candidate_ncdas']['sha256_of_read_prefix'] and a['bytes']==by['candidate_ncdas']['bytes_read']==3981)
x=a['attributes'];check('sensor number intervals',x['sensornumber']['date_first_measurement']=='2019-12-10T14:39:00Z 2022-07-08T10:20:00Z' and x['sensornumber']['date_last_measurement']=='2020-03-05T11:31:00Z 2022-10-31T23:59:00Z')
check('gap 854.95 days',math.isclose(a['gap_between_reported_sensor_intervals_days'],854.9506944444445,rel_tol=1e-13))
check('all calibration states retained',x['calibration']['flag_values']=='1 2 3' and x['calibration']['flag_meanings']=='out-of-box cal1 cal2')
check('actual dates of calibration',x['calibration']['date_calibration_applied']=='2019-12-10T14:39:00Z 2020-04-22T00:00:00Z 2021-03-04T00:00:00Z')
check('actual source resolution',x['NC_GLOBAL']['averaging_interval']=='1 min' and x['time']['units']=='seconds since 1970-01-01 00:00:00')
check('NO2 fill value preserved',x['no2']['units']=='ppb' and x['no2']['_FillValue']=='-9999.0')
check('no retrospective QC conflation',x['qc_flag_reason_no2']['flag_meanings']=='None Retrospectively_collected')
check('no e-mail attributes',all('email' not in k.lower() for v in x.values() for k in v))
print(f'{len(checks)} structural checks passed; no held data or score')
(root/'AUDIT.json').write_text(json.dumps({'count':len(checks),'passed':checks,'qualified_pairs':0,'held_scores':None},indent=2,sort_keys=True))
