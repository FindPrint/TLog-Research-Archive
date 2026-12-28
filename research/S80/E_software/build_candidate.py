"""Build a versioned technical candidate from exactly V3.2.5; no in-place edits."""
import argparse
import hashlib
import re
from pathlib import Path

PARENT_HASH = "e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc"
ROOT = Path(__file__).resolve().parent

def make(parent, target):
    raw = parent.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PARENT_HASH
    assert parent.resolve() != target.resolve()
    text = raw.decode("utf-8")
    def change(old, new):
        nonlocal text
        assert text.count(old) == 1, old[:80]
        text = text.replace(old, new, 1)
    # Header and actual version.
    text = text.replace("3.2.5-candidate-s68", "3.2.6-candidate-s80")
    change('Aucun résultat de campagne embarqué. Candidature logicielle, non-validation physique.', 'S80 : nuage F3 non ordonné opt-in ; cloud externe holographique refusé explicitement.\nAucun résultat de campagne embarqué. Candidature logicielle, non-validation physique.')
    change('VERSION = "3.2.6-candidate-s80"\n', f'VERSION = "3.2.6-candidate-s80"\nS80_PARENT_SHA256 = "{PARENT_HASH}"\n')
    change('"distribution": "universal_modern_S68_candidate"', '"distribution": "universal_modern_S80_candidate"')
    change('"parent_sha256": S68_PARENT_SHA256,', '"parent_sha256": S80_PARENT_SHA256,\n        "s68_previous_parent_sha256": S68_PARENT_SHA256,')
    change('native/F3 remain distinct; scientific campaigns separate.', 'native/F3 remain distinct; S80 unordered cloud opt-in; scientific campaigns separate.')
    # Backward compatible default cap, explicit alternative cap used only by S80.
    change('def f3_twonn_dimension(cloud, theiler=2):\n    D = f3_pairwise_distances_with_theiler(cloud, theiler)', 'def f3_twonn_dimension(cloud, theiler=2, *, max_points=420):\n    D = f3_pairwise_distances_with_theiler(cloud, theiler, max_points=max_points)')
    change('def s47_f3_levina_bickel_detail(cloud, k=10, theiler=2):', 'def s47_f3_levina_bickel_detail(cloud, k=10, theiler=2, *, max_points=420):')
    change('Ne mesure pas une stabilité physique."""\n    D = f3_pairwise_distances_with_theiler(cloud, theiler)', 'Ne mesure pas une stabilité physique."""\n    D = f3_pairwise_distances_with_theiler(cloud, theiler, max_points=max_points)')
    change('def f3_compute_holographic_state(x, cloud=None):\n    v =', 'def f3_compute_holographic_state(x, cloud=None):\n    """Historical series-only anchors; an external cloud is not interchangeable."""\n    if cloud is not None:\n        raise ValueError("External cloud not supported for series anchors; use s80_f3_cloud_detail with explicit unordered declaration")\n    v =')
    # S80 entrypoint discoverable by capabilities, no modifications to old selection.
    change('        "registered_routes": sorted(V30_ROUTES),', '        "s80_unordered_geometry": {\n            "entrypoints": ["--s80-f3-cloud"],\n            "functions": ["s80_f3_cloud_detail"],\n            "meaning": "Explicit unordered, canonical multiset, no temporal exclusion; descriptive only; S68 chronological F3 preserved",\n        },\n        "registered_routes": sorted(V30_ROUTES),')
    marker = 'if __name__ == "__main__":\n    raise SystemExit(main())'
    change(marker, (ROOT / 's80_extension.py').read_text() + '\n' + marker)
    # Add section record, refresh actual section hashes, finally seal canonical whole file.
    change("}\n_TLOG_ARCHIVED_LEGACY_SLICE_SHA256", "    '20 S80_NUAGE_NON_ORDONNE': '" + ('0'*64) + "',\n}\n_TLOG_ARCHIVED_LEGACY_SLICE_SHA256")
    out = text.encode("utf-8")
    labels = re.findall(rb"(?m)^# === BEGIN TLOG ([^\r\n]+) ===\n", out)
    assert len(labels) == 21
    for label in labels:
        a=b'# === BEGIN TLOG '+label+b' ===\n'; b=b'# === END TLOG '+label+b' ===\n'
        assert out.count(a)==out.count(b)==1
        i=out.index(a)+len(a); j=out.index(b)
        digest=hashlib.sha256(out[i:j]).hexdigest().encode()
        pat=rb"(?m)^    '"+re.escape(label)+rb"': '[0-9a-f]{64}',"
        out,n=re.subn(pat,b"    '"+label+b"': '"+digest+b"',",out)
        assert n==1
    pat = rb"(?m)^_TLOG_SOURCE_SEAL_SHA256 = '([0-9a-f]{64})'\n"
    m=list(re.finditer(pat,out));assert len(m)==1
    i,j=m[0].span(1)
    zero=out[:i]+b"0"*64+out[j:]
    out=out[:i]+hashlib.sha256(zero).hexdigest().encode()+out[j:]
    target.write_bytes(out)
    return hashlib.sha256(out).hexdigest()

if __name__ == "__main__":
    p=argparse.ArgumentParser();p.add_argument("parent",type=Path);p.add_argument("target",type=Path)
    a=p.parse_args();print(make(a.parent,a.target))
