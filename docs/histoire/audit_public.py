"""Read-only preservation audit. No raw files redistributed; selected archived bytes are read for SHA/CRC and report membership only."""
import hashlib as H, json, zipfile, urllib.request, urllib.parse, io,csv, pathlib,concurrent.futures as cf,time, datetime,collections,re,argparse
P=pathlib.Path(__file__).resolve().parent
HEAD='2a4a1f71f14a878ab5c4535acd11c104665ac53c'
HIST='efae97b02e8db79891c33d49a8e00188cff0c6e1'
INITIAL='40845ff7ad76e8c47a300683ae4f0de2ce42fd4c'
REPO='https://github.com/FindPrint/TLog-Research-Archive'
API='https://api.github.com/repos/FindPrint/TLog-Research-Archive'
RAW='https://raw.githubusercontent.com/FindPrint/TLog-Research-Archive/'
sha=lambda b:H.sha256(b).hexdigest()
blob=lambda b:H.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def get(u,attempts=2):
    for i in range(attempts):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'TLog-history-audit'}),timeout=50) as r:return r.read()
        except Exception:
            if i==attempts-1:raise
def save(n,x): (P/n).write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def refs_for(tags):
    return {a['tag_name']:a for a in remote['/releases?per_page=100'] if a['tag_name'] in tags}
def by_sha(k):return {i['path']:i for i in remote['/git/trees/'+k+'?recursive=1']['tree'] if i['type']=='blob'}
# Obtain fresh read-only metadata unless explicitly reproduced from downloaded metadata snapshot.
# Metadata remote has already been acquired for this session; preserve the same reference observation.
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--metadata',type=pathlib.Path,default=P/'SANITIZED_REMOTE_META.json')
parser.add_argument('--codeload',type=pathlib.Path,default=P.parent.parent/'s98/root/S98_merged_codeload.zip')
args=parser.parse_args()
remote=json.loads(args.metadata.read_text())
currentzip=args.codeload
with zipfile.ZipFile(currentzip) as z:
    root=z.namelist()[0]; read=lambda n:z.read(root+n)
    manifest={l.split('  ',1)[1]:l.split('  ',1)[0] for l in read('MANIFEST_PUBLICATION.sha256').decode().splitlines()}
    hist=by_sha(HIST); actual=by_sha(HEAD); init=by_sha(INITIAL)
    names=[x[len(root):] for x in z.namelist() if not x.endswith('/')]
    assert remote['/branches/main']['commit']['sha']==HEAD
    assert remote['/git/ref/tags/archive-s66-2026-12-27']['object']['sha']==HIST
    assert len(names)==2700 and set(names)==set(actual)==set(manifest)|{'MANIFEST_PUBLICATION.sha256'}
    for n in names:
        b=read(n); assert len(b)==actual[n]['size'] and blob(b)==actual[n]['sha']
        if n in manifest:assert sha(b)==manifest[n]
    migration={v['old_path']:v for v in json.loads(read('docs/s67/migration_map.json'))}
    ziprefs={v['old_path']:v for v in json.loads(read('docs/s67/historical_zip_references.json'))['files']}
    source=json.loads(read('docs/s67/SOURCE_INDEX.json'))['stages']
    stage={int(r['campaign'][5:7]):r for r in source if r['campaign'].startswith('F25-S')}
    assert set(stage)==set(range(1,67))
    assert set(migration)==set(hist) and len(migration)==384
    assert all(hist[k]['size']==v['bytes'] for k,v in migration.items())
    assert set(ziprefs)=={k for k in hist if k.endswith('.zip')} and len(ziprefs)==215
    # Byte-verify the exact archived SHA256 baseline for S66 manifest as it was preserved in HEAD.
    baseline={l.split('  ',1)[1]:l.split('  ',1)[0] for l in read('docs/s67/BASELINE_S66.sha256').decode().splitlines()}
    assert set(baseline)==set(hist) and all(baseline[k]==v['sha256'] for k,v in migration.items())
    verified_current=set()
    for k,v in migration.items():
        if v['target_kind']=='git_tracked_path' and v['target'] in names:
            if sha(read(v['target']))==v['sha256']:verified_current.add(k)
    # Initial bundle archive object IDs unchanged from first public commit to S66.
    bundles_initial={b['path'] for r in stage.values() if int(r['campaign'][5:7])<=37 for b in r['bundle_urls']}
    assert len(bundles_initial)==6 and all(init[k]['sha']==hist[k]['sha'] for k in bundles_initial)
    select=set(bundles_initial)
    for i,r in stage.items():
        p=[b['path'] for b in r['bundle_urls']]
        assert all(b['exists'] and b['path'] in ziprefs for b in r['bundle_urls'])
        if i>37: select.add(min(p,key=lambda x:ziprefs[x]['bytes']))
    # Three final stages are release assets, not root layout.
    release_history=refs_for(['archive-s66-2026-12-27','s67-consolidation-evidence','v3.2.5-candidate','s69-decisive-evidence'])
    release_expected={}
    for i,tag,f in [(67,'s67-consolidation-evidence','docs/s67/ASSETS_S67.sha256'),(68,'v3.2.5-candidate','docs/s68/ASSETS_S68.sha256'),(69,'s69-decisive-evidence','research/S69/ASSETS_S69.sha256')]:
        exp={l.split('  ',1)[1]:l.split('  ',1)[0] for l in read(f).decode().splitlines()}
        ra=release_history[tag]; assert not ra['draft']
        release_expected[i]=(tag,exp,{a['name']:a for a in ra['assets']})
    # Hash/CRC for all S01–S37 bundles, and smallest indexed representative bundle for each S38–S66.
    # Additionally verify historical reports in selected bundles against the S67 report source index.
    def check_hist(p):
        b=get(RAW+HIST+'/'+urllib.parse.quote(p,safe='/'))
        h=ziprefs[p]; assert len(b)==h['bytes'] and sha(b)==h['sha256'] and blob(b)==hist[p]['sha']
        checked_reports=[]
        with zipfile.ZipFile(io.BytesIO(b)) as q:
            assert q.testzip() is None
            # A report may be nested; no report text output, only match original declared digest.
            def nested(q,parts):
                if len(parts)==1:return q.read(parts[0])
                with zipfile.ZipFile(io.BytesIO(q.read(parts[0]))) as qq:return nested(qq,parts[1:])
            for i,row in stage.items():
                for s in row['report_sources']:
                    ref=s['resolved_ref']
                    if ref.split('::')[0]==p and '::' in ref:
                        x=nested(q,ref.split('::')[1:])
                        assert len(x)==s['bytes'] and sha(x)==s['sha256']
                        checked_reports.append({'campaign':i,'reference':ref,'sha256':s['sha256']})
        return p,{'bytes':len(b),'sha256':sha(b),'git_blob_sha':blob(b),'crc_ok':True,'member_count':len(q.namelist()),'reports_verified':checked_reports,'status':'byte_hash_crc_verified'}
    histchecks={}; failures={}
    with cf.ThreadPoolExecutor(max_workers=5) as pool:
        futures={pool.submit(check_hist,p):p for p in sorted(select)}
        for f in cf.as_completed(futures):
            p=futures[f]
            try:
                n,x=f.result();histchecks[n]=x
                print('OK',n,x['bytes'],flush=True)
            except Exception as e:
                failures[p]=type(e).__name__+': '+str(e)
                print('FAIL',p,failures[p],flush=True)
            save('HISTORICAL_ARCHIVE_CHECKS.json',{'checks':histchecks,'failures':failures})
    # Re-read all release assets of stages 66, 67, 68 and 69, including the larger D archive.
    reljobs=[]; relchecks={}; relfail={}
    for i,(tag,exp,assets) in release_expected.items():
        for n,a in assets.items():
            if n in exp: assert a.get('digest')=='sha256:'+exp[n]
            reljobs.append((i,tag,n,a))
    for n,a in {a['name']:a for a in release_history['archive-s66-2026-12-27']['assets']}.items():
        reljobs.append((66,'archive-s66-2026-12-27',n,a))
    def check_rel(j):
        i,tag,n,a=j
        b=get(a['browser_download_url']); assert len(b)==a['size'] and a.get('digest')=='sha256:'+sha(b)
        crc=None; cnt=None
        if n.endswith('.zip'):
            with zipfile.ZipFile(io.BytesIO(b)) as q:
                assert q.testzip() is None
                crc=True;cnt=len(q.namelist())
        if i==66:assert sha(b)==baseline[n]
        return f'{i}:{n}',{'campaign':i,'name':n,'tag':tag,'url':a['browser_download_url'],'bytes':len(b),'sha256':sha(b),'crc_ok':crc,'member_count':cnt,'status':'byte_hash'+('_crc' if crc else '')+'_verified'}
    with cf.ThreadPoolExecutor(4) as pool:
        futures={pool.submit(check_rel,j):j for j in reljobs}
        for f in cf.as_completed(futures):
            j=futures[f]
            try:k,x=f.result();relchecks[k]=x;print('RELEASE OK',k,x['bytes'],flush=True)
            except Exception as e:
                relfail[f'{j[0]}:{j[2]}']=type(e).__name__+': '+str(e)
                print('RELEASE FAIL',j[2],relfail[f'{j[0]}:{j[2]}'],flush=True)
            save('RELEASE_CHECKS.json',{'checks':relchecks,'failures':relfail})
    reportverified=[]
    for i,r in stage.items():
        for s in r['report_sources']:
            path=s['resolved_ref']
            if '::' not in path and path in verified_current:
                assert s['sha256']==migration[path]['sha256']
                reportverified.append({'campaign':i,'reference':path,'verification':'current_preserved_bytes_equal_historical_sha256'})
            elif '::' in path and path.split('::')[0] in histchecks:
                reportverified.append({'campaign':i,'reference':path,'verification':'archive_member_sha256'})
    inv=[]
    for i,r in stage.items():
        b=[p['path'] for p in r['bundle_urls']]
        proven=[p for p in b if p in histchecks]
        assert set(b)<=set(hist)
        inv.append({'campaign':f'S{i:02d}','campaign_original':r['campaign'],'archive_scope':'historical_audit_selection_not_full_replay' if i<=37 else 'public_selection_not_private_completeness',
                    'public_location':REPO+'/tree/'+HIST,'published_bundles_count':len(b),'published_bundles_tree_size_verified':len(b),'published_bundles_reopened_this_audit':len(proven),
                    'availability_status':'PUBLIC_SELECTION_ALL_INDEXED_ZIPS_BYTE_CRC_VERIFIED' if len(b)==len(proven) else 'PUBLIC_SELECTION_PRESENT_TREE_AND_SOME_ZIPS_BYTE_CRC_VERIFIED' if proven else 'PUBLIC_SELECTION_PRESENT_TREE_ONLY',
                    'index_replay_status':r['index_replay_status'],'bundle_urls':[{'path':p,'url':ziprefs[p]['original_path_permalink'],'download':ziprefs[p]['original_download_permalink'],'bytes':hist[p]['size'],'sha256_historical':ziprefs[p]['sha256'],'git_blob':hist[p]['sha'],'verified_crc_sha_this_audit':p in histchecks} for p in b],
                    'reports_indexed':len(r['report_sources']),'reports_sha256_reverified_this_audit':sum(v['campaign']==i for v in reportverified),'report_sources':[{'reference':s['resolved_ref'],'url':s['url'],'sha256':s['sha256']} for s in r['report_sources']]})
    for i,(tag,exp,assets) in release_expected.items():
        checks=[v for v in relchecks.values() if v['campaign']==i]
        inv.append({'campaign':f'S{i:02d}','campaign_original':f'S{i:02d}',
                    'archive_scope':{67:'consolidation_and_protocol_proposed_not_executed',68:'technical_candidate_not_physical_proof',69:'public_scientific_evidence_not_private_completeness'}[i],
                    'public_location':REPO+'/releases/tag/'+tag,'published_bundles_count':len(assets),'published_bundles_tree_size_verified':len(assets),'published_bundles_reopened_this_audit':len(checks),
                    'availability_status':'RELEASE_ALL_ASSETS_BYTE_VERIFIED' if len(checks)==len(assets) else 'RELEASE_PRESENT_METADATA_PARTIAL_BYTE_VERIFIED','index_replay_status':'see original campaign report',
                    'bundle_urls':[{'path':n,'url':a['browser_download_url'],'bytes':a['size'],'sha256_historical':a.get('digest','').removeprefix('sha256:'),'verified_crc_sha_this_audit':f'{i}:{n}' in relchecks} for n,a in sorted(assets.items())],
                    'reports_indexed':None,'reports_sha256_reverified_this_audit':None,'report_sources':[]})
    inv.sort(key=lambda r:r['campaign'])
    assert len(inv)==69
    save('INVENTORY_S01_S69_PUBLIC.json',inv)
    cols=['campaign','campaign_original','archive_scope','public_location','published_bundles_count','published_bundles_tree_size_verified','published_bundles_reopened_this_audit','availability_status','index_replay_status','reports_indexed','reports_sha256_reverified_this_audit']
    with (P/'INVENTORY_S01_S69_PUBLIC.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore');w.writeheader();w.writerows(inv)
    save('SUMMARY_PUBLIC.json',{'head_commit':HEAD,'head_tree_blobs_byte_verified':len(names),'head_manifest_entries':len(manifest),'historical_commit':HIST,'historical_tag':'archive-s66-2026-12-27','historical_tree_entries_verified_path_size':len(hist),'historical_zip_objects':len(ziprefs),'historical_zip_total_bytes':sum(z['bytes'] for z in ziprefs.values()),'initial_commit':INITIAL,'initial_s01_s37_bundles_unchanged_git_sha':len(bundles_initial),'current_historical_tracked_files_byte_sha_verified':len(verified_current),'historical_zips_reopened_this_audit':len(histchecks),'historical_zip_selected':len(select),'historical_reopened_bytes':sum(x['bytes'] for x in histchecks.values()),'release_assets_reopened':len(relchecks),'release_assets_expected':len(reljobs),'release_reopened_bytes':sum(x['bytes'] for x in relchecks.values()),'reports_sha256_reverified':len(reportverified),'scopes':dict(collections.Counter(r['availability_status'] for r in inv)),'failures':failures,'release_failures':relfail})
    print('SUMMARY', (P/'SUMMARY_PUBLIC.json').read_text(),flush=True)
