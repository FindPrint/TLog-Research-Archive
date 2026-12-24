from pathlib import Path
import zipfile,json,hashlib,collections,argparse
a=argparse.ArgumentParser();a.add_argument('private_zip',type=Path);a.add_argument('public_repo',type=Path);args=a.parse_args()
def sha(f):return hashlib.file_digest(f,'sha256').hexdigest()
pub=collections.defaultdict(set); digests=set();bundles=[]
def add(name,h):
    pub[name].add(h);digests.add(h)
    if name.startswith('S37_archive/'):pub[name[len('S37_archive/'):]].add(h)
for p in sorted(args.public_repo.iterdir()):
    if p.is_file():
        with p.open('rb') as f:add(p.name,sha(f))
        if p.suffix=='.zip':
            with zipfile.ZipFile(p) as zv:
                bundles.append({'file':p.name,'entries':len(zv.namelist()),'compressed_bytes':p.stat().st_size})
                for n in zv.namelist():
                    with zv.open(n) as f:add(n,sha(f))
with zipfile.ZipFile(args.private_zip) as z:
    pri={n:h for h,n in (l.split('  ',1) for l in z.read('MANIFEST_S45.sha256').decode().splitlines())}
    pri['MANIFEST_S45.sha256']=hashlib.sha256(z.read('MANIFEST_S45.sha256')).hexdigest()
    sizes={i.filename:i.file_size for i in z.infolist()}
    assert len(pri)==len(sizes)==14482
def coverage(prefix):
    keys=[n for n in pri if n.startswith(prefix)]
    q=[n for n in keys if pri[n] not in digests]
    return {'prefix':prefix,'total_entries':len(keys),'matched_hash_anywhere':len(keys)-len(q),'unmatched_hash_entries':len(q),'unmatched_uncompressed_bytes':sum(sizes[n] for n in q),'unmatched_extensions':dict(collections.Counter(Path(n).suffix for n in q).most_common())}
# aggregate only; no individual names or unshared private paths
out={'scope':'Byte-level match across archive top-level logical entries and the published root and nested public ZIP members; not a measure of information missing or access rights. Nested historical payload and aggregated/redacted variants may contain additional equivalent information.','private_entries':len(pri),'exact_normalized_name_and_hash':sum(h in pub.get(n,set()) for n,h in pri.items()),'private_entries_with_hash_match_anywhere':sum(h in digests for h in pri.values()),'private_unique_hash_count':len(set(pri.values())),'private_unique_hashes_matched':len(set(pri.values())&digests),'public_zip_count':len(bundles),'public_zip_entries_including_manifest':sum(x['entries'] for x in bundles),'by_campaign':[coverage(f'S{n}/') for n in range(23,46)],'S45_by_branch':[coverage('S45/'+x+'/') for x in ['universal','blackbox','review','conditional','relations','real','root']],'public_bundles':bundles}
print(json.dumps(out,indent=2,ensure_ascii=False))
