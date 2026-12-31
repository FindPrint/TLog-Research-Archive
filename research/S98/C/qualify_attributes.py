#!/usr/bin/env python3
"""Extract whitelisted CEDA DAP attribute metadata; no measurements, no PII."""
from datetime import datetime,timezone
from pathlib import Path
import argparse,hashlib,json,re,urllib.request
SOURCE='https://dap.ceda.ac.uk/thredds/dodsC/badc/deposited2023/QUANT/maqs/Aeroqual-AQY874-NO2_maqs_20191210-20221031.nc.das'
KEYS={'time':['units'],'sensornumber':['date_first_measurement','date_last_measurement'],'calibration':['flag_values','flag_meanings','date_calibration_applied'],'no2':['units','_FillValue'],'qc_flag_no2':['flag_values','flag_meanings'],'qc_flag_reason_no2':['flag_values','flag_meanings'],'NC_GLOBAL':['Conventions','history','instrument_studyid','averaging_interval','time_coverage_start','time_coverage_end','last_revised_date']}
def extract(text):
    out={}
    for name,keys in KEYS.items():
        b=re.search(r'\n\s*'+re.escape(name)+r'\s*\{([^{}]*)\}',text)
        if b is None:raise ValueError('missing group '+name)
        fields={}
        for key in keys:
            f=re.search(r'\b'+re.escape(key)+r'\s+(?:"([^"\n]*)"|([^;\n]+))\s*;',b[1])
            if f is None:raise ValueError(f'missing {name}.{key}')
            fields[key]=f[1] if f[1] is not None else f[2].strip()
        out[name]=fields
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',default='ATTRIBUTES.json');a=p.parse_args()
    with urllib.request.urlopen(SOURCE,timeout=20) as r:
        b=r.read(100000); data={'source':SOURCE,'http_status':r.status,'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'checked_at_utc':datetime.now(timezone.utc).isoformat(),'attributes':extract(b.decode())}
    t0,t1=data['attributes']['sensornumber']['date_first_measurement'].split();e0,e1=data['attributes']['sensornumber']['date_last_measurement'].split();gap=datetime.fromisoformat(t1)-datetime.fromisoformat(e0)
    data['gap_between_reported_sensor_intervals_seconds']=gap.total_seconds()
    data['gap_between_reported_sensor_intervals_days']=gap.total_seconds()/86400
    Path(a.output).write_text(json.dumps(data,sort_keys=True,indent=2),encoding='utf-8');print('qualified attributes',len(b),data['sha256'],'gap days',data['gap_between_reported_sensor_intervals_days'])
