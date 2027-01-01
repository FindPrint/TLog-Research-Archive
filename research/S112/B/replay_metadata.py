"""Optional live recheck of metadata-only endpoints (no signal content).
This is a network replay, not a deterministic reproduction of server state.
Use a new output directory. HTTP denial is retained, not bypassed.
"""
import argparse
import datetime
import hashlib
import json
import urllib.request
import urllib.error
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    here = Path(__file__).parent
    for fn in ("PROBES.json", "KAIST_PROBES.json"):
        recorded = json.loads((here / fn).read_text())
        result = []
        for i, p in enumerate(recorded):
            u = p["url"]
            a = {"utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                 "url": u, "filename": p["filename"], "previous_status": p["status"]}
            headers = ({"Accept": "application/vnd.mendeley-public-dataset.1+json"}
                       if "api.mendeley.com" in u else {})
            try:
                with urllib.request.urlopen(urllib.request.Request(u, headers=headers), timeout=20) as r:
                    a.update(status=r.status, final_url=r.url,
                             content_type=r.headers.get("Content-Type"),
                             length_header=r.headers.get("Content-Length"))
                    b = r.read(10_000_001)
                    if len(b) > 10_000_000:
                        raise ValueError("metadata size exceeds cap")
                    a.update(bytes=len(b), sha256=hashlib.sha256(b).hexdigest(),
                             md5=hashlib.md5(b).hexdigest())
                    (args.output / f"{fn}_{i}_{p['filename']}").write_bytes(b)
            except urllib.error.HTTPError as e:
                a.update(status=e.code, final_url=e.url,
                         content_type=e.headers.get("Content-Type"),
                         length_header=e.headers.get("Content-Length"))
            except Exception as e:
                a.update(error=repr(e))
            result.append(a)
        (args.output / fn).write_text(json.dumps(result, indent=2) + "\n")
if __name__ == "__main__":
    main()
