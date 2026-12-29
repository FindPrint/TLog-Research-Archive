"""Verify archive CRC, path safety, and complete inner manifest (SHA or JSON)."""
import hashlib, json, pathlib, sys, zipfile

def sha(data): return hashlib.sha256(data).hexdigest()

def verify(path):
    path=pathlib.Path(path)
    with zipfile.ZipFile(path) as z:
        names=[n.filename for n in z.infolist() if not n.is_dir()]
        if len(set(names))!=len(names) or any(pathlib.PurePosixPath(n).is_absolute() or ".." in pathlib.PurePosixPath(n).parts or "\\" in n for n in names):
            raise ValueError("unsafe or duplicate member")
        assert z.testzip() is None
        possible=[n for n in names if n.rsplit("/",1)[-1] in ("MANIFEST.json","MANIFEST.sha256","PREHELD.sha256","PRE_HELD.sha256","SHA256SUMS","MANIFEST_PUBLICATION.sha256")]
        for m in possible:
            data=z.read(m).decode()
            if m.endswith(".json"):
                try: hashes=json.loads(data)
                except ValueError: continue
                if "files" in hashes and isinstance(hashes["files"],dict):hashes=hashes["files"]
                if not isinstance(hashes,dict) or not all(isinstance(v,str) and len(v)==64 for v in hashes.values()): continue
            else:
                try:
                    hashes={line.split(maxsplit=1)[1].lstrip("*"):line.split(maxsplit=1)[0] for line in data.splitlines() if line.strip()}
                except IndexError: continue
            prefix=m.rpartition("/")[0]
            mapped={(prefix+"/" if prefix else "")+n.removeprefix("./"):h for n,h in hashes.items()}
            if set(mapped)==set(names)-{m}:
                assert all(sha(z.read(n))==h for n,h in mapped.items()), (path,m)
                return {"name":path.name,"bytes":path.stat().st_size,"sha256":sha(path.read_bytes()),"entries":len(names),"payload_hashes":len(mapped),"manifest":m}
        raise ValueError(f"no complete manifest in {path}: {possible}")
if __name__=="__main__":
    print(json.dumps([verify(p) for p in sys.argv[1:]],indent=2))
