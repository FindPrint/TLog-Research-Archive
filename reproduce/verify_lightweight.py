#!/usr/bin/env python3
"""Strict S67 lightweight checkout verifier; historic corpus checked separately.

No assertion statements (works under python -O), no network or archive fetch.
Historical reference must be a separately checked-out, exact pinned commit.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import unicodedata
from urllib.parse import quote

MANIFEST = "MANIFEST_PUBLICATION.sha256"
BASELINE = "docs/s67/BASELINE_S66.sha256"
MAP = "docs/s67/migration_map.json"
HISTORY_COMMIT = "efae97b02e8db79891c33d49a8e00188cff0c6e1"
HISTORY_MANIFEST_SHA256 = "b2fcd4801fbedb941e397ad1baa1bd2c3d3034a3a7ae24db38401ce6e2bca199"
ACTIVE = "TLog_V3_2_4_Universel_Candidate.py"
ACTIVE_SHA256 = "f89401dc3e894aa3c42a909b67e0fb75baa36d65d9d2024ffe09a8ec3fa70464"
LOCK = "reproduce/requirements-linux-x86_64-cp312.sha256.txt"
LOCK_SHA256 = "3f0c6cc5c2c4b8062ed7628b8bc9883bd766cc046c97ff148670006e4c6e17ab"
REPO = "https://github.com/FindPrint/TLog-Research-Archive"


class VerificationError(RuntimeError):
    """A malformed inventory, unsafe path, or integrity failure."""


def check(condition, message):
    if not condition:
        raise VerificationError(message)


def canonical(name):
    return unicodedata.normalize("NFC", name).casefold()


def safe_name(name):
    check(isinstance(name, str), "Path is not a string")
    p = PurePosixPath(name)
    check(bool(name) and not p.is_absolute() and str(p) == name
          and all(x not in (".", "..") and not x.endswith((".", " ")) for x in p.parts)
          and not any(c in name for c in "\\:\x00\r\n\t")
          and all(ord(c) >= 32 and ord(c) != 127 for c in name)
          and all(not re.fullmatch(r"(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])", x.split(".")[0], re.I) for x in p.parts)
          and p.parts[0] != ".git", f"Unsafe path: {name!r}")
    return p


def namespace(names):
    files = set()
    prefixes = {}
    for name in names:
        p = safe_name(name)
        k = canonical(name)
        check(k not in files, f"Duplicate or case/Unicode collision: {name}")
        files.add(k)
        for i in range(1, len(p.parts)+1):
            raw = "/".join(p.parts[:i])
            norm = canonical(raw)
            check(norm not in prefixes or prefixes[norm] == raw, f"Path collision: {raw}")
            prefixes[norm] = raw
    for name in names:
        p = safe_name(name)
        for i in range(1,len(p.parts)):
            check(canonical("/".join(p.parts[:i])) not in files, f"File/directory collision: {name}")


def parse_manifest(raw, *, allow_manifest=False):
    try:
        lines=raw.decode("utf-8").splitlines()
    except UnicodeDecodeError as exc:
        raise VerificationError("Manifest is not UTF-8") from exc
    entries={}
    for line in lines:
        # No comments, empty rows, or lenient recovery of malformed entries.
        m=re.fullmatch(r"([0-9a-f]{64})  (.+)",line)
        check(m is not None,f"Malformed manifest line: {line!r}")
        h,n=m.groups()
        check(n not in entries, f"Duplicate manifest path: {n}")
        check(allow_manifest or n!=MANIFEST,"Manifest cannot include itself")
        entries[n]=h
    check(bool(entries),"Empty manifest")
    namespace(list(entries))
    if not allow_manifest:
        namespace([*entries,MANIFEST])
    return entries


def sha(path):
    with path.open("rb") as fp:
        return hashlib.file_digest(fp, "sha256").hexdigest()


def local_file(root, name):
    p=root
    for part in safe_name(name).parts:
        p=p/part
        check(not p.is_symlink(),f"Symlink forbidden: {p}")
    check(p.is_file() and stat.S_ISREG(p.stat().st_mode),f"Missing/nonregular file: {p}")
    return p


def actual_inventory(root):
    """Reject symlink dirs/files and special files, including unlisted ones.

    Only the checkout's actual root .git metadata is excluded. No cache,
    temp, untracked-file or ignored-file exemptions.
    """
    check(root.is_dir() and not root.is_symlink(),"Root must be a normal directory")
    names=[]
    for base, dirs, files in os.walk(root,topdown=True,followlinks=False):
        p=Path(base)
        for d in sorted(list(dirs)):
            q=p/d
            check(not q.is_symlink(),f"Symlink directory forbidden: {q.relative_to(root)}")
            if p==root and d==".git":
                dirs.remove(d)
                continue
            check(stat.S_ISDIR(q.stat().st_mode),f"Non-directory: {q}")
            safe_name(q.relative_to(root).as_posix())
        for f in sorted(files):
            q=p/f
            check(not q.is_symlink(),f"Symlink file forbidden: {q.relative_to(root)}")
            check(stat.S_ISREG(q.stat().st_mode),f"Nonregular file: {q.relative_to(root)}")
            if p==root and f==".git":
                continue
            n=q.relative_to(root).as_posix()
            if n!=MANIFEST:
                names.append(n)
    namespace(names)
    return set(names)


def verify_tree(root):
    root=Path(root)
    m=local_file(root,MANIFEST)
    rows=parse_manifest(m.read_bytes())
    actual=actual_inventory(root)
    check(actual==set(rows),f"Inventory differs: missing={sorted(set(rows)-actual)}, unlisted={sorted(actual-set(rows))}")
    for path,expected in rows.items():
        check(sha(local_file(root,path))==expected,f"SHA-256 mismatch: {path}")
    return rows


def strict_json(raw):
    def pairs(items):
        out={}
        for k,v in items:
            check(k not in out,f"Duplicate JSON key: {k}")
            out[k]=v
        return out
    def bad(s):
        raise VerificationError(f"Nonstandard JSON constant: {s}")
    try:
        return json.loads(raw,object_pairs_hook=pairs,parse_constant=bad)
    except (UnicodeDecodeError,json.JSONDecodeError) as exc:
        raise VerificationError("Malformed JSON") from exc


def assert_history_commit(history):
    try:
        p=subprocess.run(["git","-C",str(history),"rev-parse","HEAD"],check=True,capture_output=True,text=True)
    except (OSError,subprocess.CalledProcessError) as exc:
        raise VerificationError("Historical checkout is not a readable git tree") from exc
    check(p.stdout.strip()==HISTORY_COMMIT,"Wrong historical commit")


def pin_history(root,history):
    """Use external raw SHA and commit pin; never trust only map's claims."""
    hist=Path(history)
    assert_history_commit(hist)
    old_manifest=local_file(hist,MANIFEST)
    check(sha(old_manifest)==HISTORY_MANIFEST_SHA256,"Historical manifest SHA differs from pinned S66")
    baseline=local_file(root,BASELINE)
    old=parse_manifest(old_manifest.read_bytes())
    expected_baseline={**old,MANIFEST:HISTORY_MANIFEST_SHA256}
    check(parse_manifest(baseline.read_bytes(),allow_manifest=True)==expected_baseline,"Baseline rows differ from pinned historical manifest and self SHA")
    # The old verifier also runs, including ZIP CRC. Independently check old bytes here.
    for n,h in old.items():
        check(sha(local_file(hist,n))==h,f"Historical file SHA mismatch: {n}")
    old[MANIFEST]=HISTORY_MANIFEST_SHA256
    return old


def verify_map(root,history,rows,old,map_name=MAP):
    """Map must enumerate every exact historical path, including its manifest."""
    data=strict_json(local_file(root,map_name).read_bytes())
    check(isinstance(data,list),"Migration map must be a JSON array")
    mapped={}
    targets=[]
    actions={"archive_pointer","active_keep","keep","history_source","history_layout","history_navigation","move"}
    for item in data:
        check(isinstance(item,dict),"Migration row must be an object")
        n=item.get("old_path")
        safe_name(n)
        check(n not in mapped and n in old,f"Unknown or duplicate historical path: {n}")
        check(item.get("sha256")==old[n],f"Old SHA mismatch: {n}")
        f=local_file(history,n)
        check(type(item.get("bytes")) is int and item["bytes"]==f.stat().st_size,f"Old size mismatch: {n}")
        check(item.get("original_commit")==HISTORY_COMMIT,f"Wrong original commit: {n}")
        link=REPO+"/blob/"+HISTORY_COMMIT+"/"+quote(n,safe="/")
        check(item.get("original_path_permalink")==link,f"Wrong original permalink: {n}")
        rawlink=REPO+"/raw/"+HISTORY_COMMIT+"/"+quote(n,safe="/")
        check(item.get("original_download_permalink")==rawlink,f"Wrong original download permalink: {n}")
        check(item.get("original_codeload")=="https://codeload.github.com/FindPrint/TLog-Research-Archive/zip/"+HISTORY_COMMIT,f"Wrong codeload pin: {n}")
        check(item.get("manifest_member") is (n!=MANIFEST),f"Wrong historical manifest membership: {n}")
        nav=item.get("navigation")
        safe_name(nav)
        check(nav in rows,f"Navigation path missing: {n}")
        kind=item.get("target_kind");target=item.get("target")
        safe_name(target)
        check(kind in ("git_tracked_path","pinned_archive_reference"),f"Unknown target kind: {n}")
        action=item.get("action")
        check(action in actions,f"Unknown migration action: {n}")
        check((kind=="pinned_archive_reference")==(action=="archive_pointer"),f"Action/target kind mismatch: {n}")
        targets.append(target)
        if kind=="git_tracked_path":
            check(target in rows,f"Tracked target missing: {n} -> {target}")
            # Every mapped tracked target retains original bytes; modern projections are separate paths.
            check(rows[target]==old[n] and sha(local_file(root,target))==old[n],f"Mapped tracked bytes changed: {n} -> {target}")
        else:
            # The assets path is an offline restoration layout, not proof of a new file.
            check(target.startswith("assets/"),f"Unexpected archive staging path: {target}")
            bucket=item.get("bucket");ref=item.get("archive_reference_name")
            safe_name(bucket);safe_name(ref)
            check(target==f"assets/{bucket}/{ref}",f"Archive reference path/metadata mismatch: {n}")
            check(item.get("archive_file_url")==rawlink and item.get("requires_individual_reupload") is False,f"Archive pointer does not preserve original raw path: {n}")
            check(item.get("archive_tag")=="archive-s66-2026-12-27" and item.get("archive_release_url")==REPO+"/releases/tag/archive-s66-2026-12-27",f"Wrong archive release reference: {n}")
        mapped[n]=item
    check(set(mapped)==set(old),f"Missing historical map paths: {sorted(set(old)-set(mapped))}")
    namespace(targets)
    return mapped


def verify_lightweight(root,history):
    root=Path(root);history=Path(history)
    check(root.resolve()!=history.resolve() and not root.resolve().is_relative_to(history.resolve())
          and not history.resolve().is_relative_to(root.resolve()), "History and HEAD must be separate checkouts")
    rows=verify_tree(root)
    check(not any(n.casefold().endswith(".zip") for n in rows),"Archive ZIP must not be tracked in lightweight HEAD")
    check(rows.get(ACTIVE)==ACTIVE_SHA256,"Active monolith SHA mismatch")
    check(rows.get(LOCK)==LOCK_SHA256,"Dependency lock SHA mismatch")
    old=pin_history(root,history)
    mapping=verify_map(root,history,rows,old)
    print(f"PASS: {len(rows)} lightweight files; {len(mapping)} exact historical paths mapped; source and dependency lock pinned")
    return rows,mapping


def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    ap.add_argument("--root",type=Path,default=Path(__file__).resolve().parent.parent)
    ap.add_argument("--history",type=Path,required=True)
    a=ap.parse_args(argv)
    try:
        verify_lightweight(a.root,a.history)
    except (VerificationError,OSError,ValueError) as exc:
        ap.exit(1,f"FAIL: {exc}\n")
    return 0


if __name__=="__main__":
    raise SystemExit(main())
