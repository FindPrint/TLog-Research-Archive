#!/usr/bin/env python3
"""Build a SHA-256 manifest from explicitly git-tracked/staged files only.
Run from a Git checkout after staging and reviewing intended public changes.
Default prints the proposed manifest; --write replaces only its manifest file.
It never stages, commits, pushes, scans untracked files, or reads external data.
"""
from __future__ import annotations
import argparse, hashlib, pathlib, subprocess, os

def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args])

def fail(msg):
    raise SystemExit(msg)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write', action='store_true')
    p.add_argument('--root', type=pathlib.Path, default=pathlib.Path(__file__).resolve().parent.parent)
    args=p.parse_args()
    root=args.root.resolve()
    gitroot=pathlib.Path(git(root, 'rev-parse', '--show-toplevel').decode().strip()).resolve()
    if root != gitroot: fail('root must be the Git top-level directory')
    manifest='MANIFEST_PUBLICATION.sha256'
    raw=git(root,'ls-files','-z')
    names=raw.decode('utf-8').split('\0')
    names=[n for n in names if n and n != manifest]
    if len(names)!=len(set(names)) or not names: fail('empty or conflicting Git index')
    unstaged=git(root,'diff','--name-only','-z').decode('utf-8').split('\0')
    if any(n and n != manifest for n in unstaged): fail('unstaged tracked changes; stage reviewed changes first')
    rows=[]
    for name in sorted(names):
        parts=pathlib.PurePosixPath(name).parts
        if not parts or '..' in parts or pathlib.PurePosixPath(name).is_absolute() or any(x in name for x in '\r\n\t'):fail('unsafe path')
        if any(x in ('__pycache__', '.git') for x in parts):fail('cache or Git metadata staged')
        f=root/name
        if f.is_symlink() or not f.is_file():fail(f'not a regular file: {name}')
        if any((root.joinpath(*parts[:i])).is_symlink() for i in range(1,len(parts))):fail(f'path follows symlink: {name}')
        with f.open('rb') as b: d=hashlib.file_digest(b,'sha256').hexdigest()
        rows.append(f'{d}  {name}\n')
    body=''.join(rows)
    if args.write:
        target=root/manifest
        if target.is_symlink(): fail('refuse symlink manifest')
        temp=root/('.manifest-rebuild-'+str(os.getpid())+'.tmp')
        with temp.open('x',encoding='utf-8',newline='\n') as f:f.write(body)
        os.replace(temp,target)
        print(f'Wrote {len(rows)} entries; stage manifest separately.')
    else:
        print(body,end='')
if __name__=='__main__':main()
