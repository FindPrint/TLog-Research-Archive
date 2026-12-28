#!/usr/bin/env python3
"""Separate S75 preservation audit; does not replace S66/S67/S68/S69/S70/S74/S74 or S45 CI."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode = True
from verify_lightweight import check, parse_manifest, local_file, sha, verify_tree, strict_json

PIN = 'aaee875df4117f7be0525dfcfdc7aae53e3d93ea'
PARENT_MANIFEST = '95133a5362297ad1684c95cec7e79586165812ebdfdb4341eb26367da724e55d'
MANIFEST = 'MANIFEST_PUBLICATION.sha256'
PREFIX = f'TLog-Research-Archive-{PIN}/'
LAYOUT = 'provenance/S74-published/layout/'
BASELINE = 'docs/s75/BASELINE_S74.sha256'
MAPPING = 'docs/s75/PRESERVATION_S74.json'

def verify(root, archive):
    rows = verify_tree(root)
    check(not any(p.lower().endswith('.zip') for p in rows), 'No ZIPs in lightweight HEAD')
    with zipfile.ZipFile(archive) as z:
        check(z.testzip() is None, 'S74 source ZIP CRC error')
        names = [n for n in z.namelist() if not n.endswith('/')]
        check(all(n.startswith(PREFIX) for n in names), 'Unexpected pinned source ZIP path')
        check(len(names) == len(set(names)), 'Duplicate ZIP member')
        raw = z.read(PREFIX + MANIFEST)
        check(hashlib.sha256(raw).hexdigest() == PARENT_MANIFEST, 'Wrong S74 manifest hash')
        prior = parse_manifest(raw)
        prior[MANIFEST] = PARENT_MANIFEST
        check(set(names) == {PREFIX + n for n in prior}, 'S74 pinned ZIP inventory mismatch')
        check(parse_manifest(local_file(root, BASELINE).read_bytes(), allow_manifest=True) == prior,
              'S74 baseline differs from original manifest + self hash')
        for n, h in prior.items():
            check(hashlib.sha256(z.read(PREFIX+n)).hexdigest() == h, f'S74 archive mismatch: {n}')
        mapping = strict_json(local_file(root, MAPPING).read_bytes())
        check(isinstance(mapping, list), 'Expected preservation list')
        seen = set()
        for item in mapping:
            n = item['path']
            check(n not in seen and n in prior, f'Unexpected duplicate/path: {n}')
            seen.add(n)
            dest = LAYOUT+n
            check(item['sha256'] == prior[n] and item['exact_copy'] == dest and item['commit'] == PIN
                  and item['bytes'] == z.getinfo(PREFIX+n).file_size, f'Mapping mismatch: {n}')
            check(rows.get(dest) == prior[n] and sha(local_file(root,dest)) == prior[n],f'Exact copy missing: {n}')
        for n,h in prior.items():
            if rows.get(n) == h:
                continue
            check(n in seen and rows.get(LAYOUT+n) == h, f'S74 path not preserved: {n}')
    print(f'PASS: {len(prior)} S74 paths retained, {len(seen)} copies mapped; {len(rows)} current manifest entries')
def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parent.parent)
    p.add_argument('--s74-archive',type=Path,required=True)
    a=p.parse_args()
    verify(a.root,a.s74_archive)
if __name__=='__main__':main()
