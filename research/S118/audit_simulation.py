"""Static audit of the pinned historical Simulation-tlog ZIP; never executes notebooks."""
import argparse, collections, hashlib, json, re, zipfile
from pathlib import PurePosixPath, Path
PIN = "c9ff4a3e1099bb64e37279bf0028096688030f7b"
SHA = "a335482ff83b6afe2fd1b2d78ff075a8fe733b810384b47d1699be17fa854904"
def digest(data):
    return hashlib.sha256(data).hexdigest()
def key(name):
    suffix = re.sub(r"^mode(?:fast|robust)_", "", name, flags=re.I)
    return suffix.replace("Copie 2 de ising 2D-1", "ising 2D-1")
def audit(path):
    raw = path.read_bytes()
    if digest(raw) != SHA:
        raise ValueError("unexpected input SHA-256")
    groups = collections.defaultdict(dict)
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        payload = [f for f in z.infolist() if not f.is_dir()]
        inventory = []
        for f in payload:
            name = PurePosixPath(f.filename).name
            assert f.filename.startswith("Simulation-tlog-"+PIN+"/")
            data = z.read(f)
            inventory.append(dict(name=name, bytes=f.file_size, sha256=digest(data)))
            if not name.endswith(".ipynb"):
                continue
            nb = json.loads(data)
            cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
            assert len(cells) == 1
            src = "".join(cells[0]["source"])
            lines = src.splitlines()
            mode = re.search(r"^\s*MODE\s*=\s*['\"]([^'\"]+)['\"]", src, re.M)
            assert mode
            normalized = re.sub(r"^(\s*MODE\s*=\s*)['\"][^'\"]+['\"]", r"\1'MASK'", src, flags=re.M)
            # Code only; outputs/markdown saved in notebooks not used as scientific confirmation.
            groups[key(name)][mode.group(1).lower()] = dict(name=name, source_sha256=digest(src.encode()), normalized_sha256=digest(normalized.encode()),
                lines=len(lines), q4_mean_lines=[i for i,x in enumerate(lines,1) if "np.mean(effects)" in x],
                q4_abs_lines=[i for i,x in enumerate(lines,1) if "effects.append(abs(" in x],
                threshold_scan_lines=[i for i,x in enumerate(lines,1) if "def scan_seuil_critique" in x],
                concatenate_lines=[i for i,x in enumerate(lines,1) if "np.concatenate" in x],
                future_backfill_lines=[i for i,x in enumerate(lines,1) if ".bfill(" in x],
                fda_drug_endpoint_lines=[i for i,x in enumerate(lines,1) if "api.fda.gov/drug/event.json" in x])
        assert len(payload)==50 and len(groups)==12
        pairs=[]
        for group, modes in sorted(groups.items()):
            assert set(modes)=={"fast","robust"}, (group, list(modes))
            fast,robust=modes["fast"],modes["robust"]
            pairs.append(dict(group=group, fast=fast,robust=robust,mode_only=fast["normalized_sha256"]==robust["normalized_sha256"]))
        assert sum(p["mode_only"] for p in pairs)==11
        assert all(p[m]["q4_mean_lines"] for p in pairs for m in ("fast","robust"))
        return dict(commit=PIN, archive_sha256=SHA, archive_bytes=len(raw), file_count=len(payload),
            extensions=dict(collections.Counter(PurePosixPath(f.filename).suffix for f in payload)),
            uncompressed_bytes=sum(f.file_size for f in payload), exact_source_pairs=11, distinct_pairs=12,
            inventory=sorted(inventory,key=lambda x:x["name"]), pairs=pairs)
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("zip",type=Path); p.add_argument("out",type=Path); a=p.parse_args()
    a.out.write_text(json.dumps(audit(a.zip),sort_keys=True,indent=2)+"\n")
