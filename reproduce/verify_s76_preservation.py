#!/usr/bin/env python3
"""Separate S76 preservation audit; does not replace S66/S67/S68/S69/S70/S75/S75 or S45 CI."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode = True
from verify_lightweight import check, parse_manifest, local_file, sha, verify_tree, strict_json

PIN = '20c6d3056b95e08a12bcb8b653e07e8222ee0ea8'
PARENT_MANIFEST = 'eb7b39855809c7f5726c367e90f6a14d346232787c9c1d87ac864c4ac3eadd09'
MANIFEST = 'MANIFEST_PUBLICATION.sha256'
PREFIX = f'TLog-Research-Archive-{PIN}/'
LAYOUT = 'provenance/S75-H8-published/layout/'
BASELINE = 'docs/s76/BASELINE_S75.sha256'
MAPPING = 'docs/s76/PRESERVATION_S75.json'

def verify(root, archive):
    rows = verify_tree(root)
    check(not any(p.lower().endswith('.zip') for p in rows), 'No ZIPs in lightweight HEAD')
    with zipfile.ZipFile(archive) as z:
        check(z.testzip() is None, 'S75 source ZIP CRC error')
        names = [n for n in z.namelist() if not n.endswith('/')]
        check(all(n.startswith(PREFIX) for n in names), 'Unexpected pinned source ZIP path')
        check(len(names) == len(set(names)), 'Duplicate ZIP member')
        raw = z.read(PREFIX + MANIFEST)
        check(hashlib.sha256(raw).hexdigest() == PARENT_MANIFEST, 'Wrong S75 manifest hash')
        prior = parse_manifest(raw)
        prior[MANIFEST] = PARENT_MANIFEST
        check(set(names) == {PREFIX + n for n in prior}, 'S75 pinned ZIP inventory mismatch')
        check(parse_manifest(local_file(root, BASELINE).read_bytes(), allow_manifest=True) == prior,
              'S75 baseline differs from original manifest + self hash')
        for n, h in prior.items():
            check(hashlib.sha256(z.read(PREFIX+n)).hexdigest() == h, f'S75 archive mismatch: {n}')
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
            check(n in seen and rows.get(LAYOUT+n) == h, f'S75 path not preserved: {n}')
    print(f'PASS: {len(prior)} S75 paths retained, {len(seen)} copies mapped; {len(rows)} current manifest entries')
def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parent.parent)
    p.add_argument('--s75-archive',type=Path,required=True)
    a=p.parse_args()
    verify(a.root,a.s75_archive)
if __name__=='__main__':main()
