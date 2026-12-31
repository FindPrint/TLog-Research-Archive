#!/usr/bin/env python3
"""Read-only source qualification. No measurement values saved; stdlib only."""
import argparse,csv,concurrent.futures,datetime,hashlib,html,io,json,re,urllib.parse,urllib.request
from urllib.error import HTTPError,URLError
from pathlib import Path

BASE='https://data.ceda.ac.uk/badc/deposited2023/QUANT'
DAP='https://dap.ceda.ac.uk/badc/deposited2023/QUANT'
ZEN='https://zenodo.org'
RECORD='10775692'
CSV_NAMES=['QUANT_SensorSystems_hourly.csv','QUANT_Reference_hourly.csv','QUANT_DuplicateRef_hourly.csv']
SITES=['maqs','laqs','fishergate']
REFERENCE='https://catalogue.ceda.ac.uk/uuid/f60761f3279042859e5c2902dfa0f2ef/'
YORK='https://uk-air.defra.gov.uk/data/flat_files?site_id=YK11'
LONDON='https://www.londonair.org.uk/london/asp/datadownload.asp'
LIMIT=2_000_000

def fetch(label,url,mode='GET',probe_range=False,limit=LIMIT):
    item={'label':label,'url':url,'method':mode,'range_probe':probe_range}
    headers={'Range':'bytes=0-4095'} if probe_range else {}
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers=headers,method=mode),timeout=25) as r:
            b=r.read(limit+1); item.update(status=r.status,final_url=r.url,content_type=r.headers.get('Content-Type'),reported_length=r.headers.get('Content-Length'),content_range=r.headers.get('Content-Range'),bytes_read=len(b))
            if len(b)>limit: item['bounded_read_truncated']=True; b=b[:limit]
            if b: item['sha256_of_read_prefix']=hashlib.sha256(b).hexdigest()
            return item,b
    except HTTPError as e:
        item.update(status=e.code,error='HTTPError',final_url=e.url);return item,b''
    except (URLError,TimeoutError,OSError) as e:
        item.update(status=None,error=type(e).__name__,detail=str(e));return item,b''

def parse_paths(b):
    """Parse only filename metadata, not actual time coverage."""
    links=re.findall(r'href=[\"\']([^\"\']+)[\"\']',b.decode(errors='replace'))
    pattern=r'([^/_-]+)[_-]([^/_-]+)[_-]NO2[_-](maqs|laqs|fishergate)[_-](\d{8})[_-](\d{8})\.nc$'
    out=[]
    for u in sorted(set(html.unescape(v) for v in links if 'download=1' in v and 'NO2' in v)):
        f=urllib.parse.urlsplit(u).path.rsplit('/',1)[-1]
        m=re.fullmatch(pattern,f)
        if m:
            out.append(dict(filename=f,producer=m[1],id=m[2],site=m[3],filename_start=m[4],filename_end=m[5],url=u))
        else:
            out.append(dict(filename=f,url=u,unparsed=True))
    return out

def parse_path_record(b):
    s=b.decode(errors='replace'); m=re.search(r'<h2>Path Record</h2>\s*<pre>(.*?)</pre>',s,re.S)
    if not m:return None
    row=json.loads(html.unescape(m[1]),strict=False); return {k:row[k] for k in ('path','size','last_modified','md5','phenomena') if k in row}

def main(path):
    work=[('zenodo_record_api',ZEN+'/api/records/'+RECORD),('zenodo_record_page',ZEN+'/records/'+RECORD),('zenodo_file_list',ZEN+'/api/records/'+RECORD+'/files')]
    work.extend(('zenodo_'+name,ZEN+f'/records/{RECORD}/files/{name}?download=1','HEAD') for name in CSV_NAMES)
    work.append(('zenodo_reference_content',ZEN+f'/api/records/{RECORD}/files/{CSV_NAMES[1]}/content','HEAD'))
    work.extend((site,BASE+'/'+site) for site in SITES)
    work.extend([('instrument_list',DAP+'/Quant_instrument_list.csv?download=1'),('dataset_meta',DAP+'/metadata.yaml?download=1'),('ceda_licence',DAP+'/00README_catalogue_and_licence.txt?download=1'),('reference_manchester_catalogue',REFERENCE),('reference_york_catalogue',YORK),('reference_london_catalogue',LONDON)])
    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        observations=list(ex.map(lambda p:fetch(*p),work))
    bodies={i['label']:b for i,b in observations}; results=[i for i,_ in observations]
    paths=[p for s in SITES for p in parse_paths(bodies[s])]
    known=[p for p in paths if 'id' in p]; bysite={s:len([p for p in known if p['site']==s]) for s in SITES}
    sites_by_id={i:sorted(set(p['site'] for p in known if p['id']==i)) for i in sorted(set(p['id'] for p in known))}; moved={i:s for i,s in sites_by_id.items() if len(s)>1 and 'maqs' in s}
    manifest=list(csv.DictReader(io.StringIO(bodies['instrument_list'].decode(errors='replace')))); idset={r['system_id'] for r in manifest if 'system_id' in r}
    metadata=json.loads(bodies['dataset_meta'],strict=False) if bodies['dataset_meta'] else {}
    # Fixed selection by metadata, not by measured performance: two moved Aeroqual IDs, two same-model comparators.
    chosen=[p for p in known if p['id'] in ('AQY872','AQY873','AQY874','AQY875')]
    lookup=[]
    for p in chosen:
        remote_path=urllib.parse.urlsplit(p['url']).path
        lookup.append(('pathinfo_'+p['filename'],'https://data.ceda.ac.uk/item_info?path='+urllib.parse.quote(remote_path,safe='/')))
    with concurrent.futures.ThreadPoolExecutor(6) as ex:
        extra=list(ex.map(lambda p:fetch(*p),lookup))
    results.extend(i for i,_ in extra)
    infos=[x for i,b in extra if (x:=parse_path_record(b)) is not None]
    # Bounded actual file checks of a fixed ID. No output measurement traces and no blind download.
    probe=next((p for p in chosen if p['id']=='AQY874' and p['site']=='maqs'),None)
    if probe:
        dappath=urllib.parse.urlsplit(probe['url']).path
        tests=[('candidate_nc_prefix',probe['url'],'GET',True,8192),('candidate_ncdas','https://dap.ceda.ac.uk/thredds/dodsC'+dappath+'.das'),('candidate_ncdds','https://dap.ceda.ac.uk/thredds/dodsC'+dappath+'.dds')]
        with concurrent.futures.ThreadPoolExecutor(3) as ex: more=list(ex.map(lambda p:fetch(*p),tests))
        results.extend(i for i,_ in more)
        # This is a metadata check only, preserve no data/response body.
        marker=next(b[:8].hex() for i,b in more if i['label']=='candidate_nc_prefix')
    else:marker=None
    source={'checked_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'network_observations':results,'official_documentation':{'descriptor':'https://doi.org/10.1038/s41597-024-03767-2','paper':'https://doi.org/10.5194/amt-17-3809-2024','hourly_data_doi':'https://doi.org/10.5281/zenodo.10775692','CEDA_catalogue':'https://catalogue.ceda.ac.uk/uuid/ae1df3ef736f4248927984b7aa079d2e/'},'manifest_instrument_count':len(manifest),'catalogue_time_range':metadata.get('time_range'), 'catalogue_quality':metadata.get('quality'), 'catalogue_no2_file_count':len(known),'unparsed_no2_filenames':[p['filename'] for p in paths if 'unparsed' in p],'catalogue_no2_by_site':bysite,'distinct_no2_device_ids':len(sites_by_id),'cross_site_ids_maqs':moved,'ids_unmatched_manifest':sorted(set(sites_by_id)-idset),'selected_paths':chosen,'selected_path_records':infos,'nc_prefix_magic':marker,'criteria':{'hourly_csv_bytes_verified':False,'actual_hourly_join_verified':False,'observational_budget_certified':False,'reference_version_verified':False,'same_device_return_confirmed_from_values':False,'independent_held_site':False},'qualified_pairs':0,'held_scores':None,'status':'BLOCKED_SUPPORT_NOT_CERTIFIED'}
    Path(path).write_text(json.dumps(source,indent=2,sort_keys=True),encoding='utf-8')
    print('S98-C qualification:',source['status'], 'catalogue NO2 files',len(known),'sites',bysite,'ids',len(sites_by_id),'cross-site MAQS IDs',len(moved),'path info',len(infos))
    for i in results:print(i['label'],i['status'],i.get('bytes_read'),i.get('error'))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',default='QUALIFICATION.json');main(p.parse_args().output)
