"""Offline consistency checks for external qualification; not empirical validation."""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
checks = 0
def check(condition):
    global checks
    assert condition, "qualification consistency error"
    checks += 1

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--original-metadata", type=Path,
                   help="Optional directory containing 3 untouched DataCite JSON responses")
    args = p.parse_args()
    q = json.loads((HERE/"QUALIFICATION.json").read_text())
    check(q["state"] == "NO_GO_EXTERNAL_CONFIRMATION")
    for k in ("measurements_downloaded", "signals_read", "labels_read_from_measurement_files",
              "paired_measurements", "models_evaluated", "scores_computed"):
        check(q[k] == 0)
    check(q["external_reserve_consumed"] is False)
    check(not any(q["claims"].values()))
    check(q["lenze"]["external_vibration_documented"] is False)
    check(q["lenze"]["current_only_transfer_admissible"] is False)
    check(q["lenze"]["physical_specimen_independence_verified"] is False)
    check(q["kaist"]["current_documented"])
    check(q["kaist"]["vibration_documented"])
    check(q["kaist"]["external_transfer_admissible"] is False)
    check(q["kaist"]["physical_specimen_independence_verified"] is False)
    r = [json.loads((HERE/fn).read_text()) for fn in ("PROBES.json", "KAIST_PROBES.json")]
    check(len(r[0]) == 6)
    check(len(r[1]) == 5)
    logs = r[0] + r[1]
    check(sum(x["status"] == 200 for x in logs) == 3)
    check(sum(x["status"] == 403 for x in logs) == 8)
    check(all(x["url"].startswith("https://api.datacite.org/") for x in logs if x["status"] == 200))
    check(all("sha256" not in x for x in logs if x["status"] != 200))
    records = json.loads((HERE/"DATACITE_VERIFIED_FIELDS.json").read_text())
    check(len(records) == 3)
    for a in records:
        x = next(x for x in logs if x["filename"] == a["original_filename"] and x["status"] == 200)
        check(x["bytes"] == a["bytes"])
        check(x["sha256"] == a["sha256"])
        check(a["doi"] in x["url"])
        check(a["rights"][0]["rightsIdentifier"] == (
            "cc-by-nc-4.0" if a["doi"].startswith("10.5281/") else "cc-by-4.0"))
        if args.original_metadata:
            raw = (args.original_metadata/a["original_filename"]).read_bytes()
            check(len(raw) == a["bytes"])
            check(hashlib.sha256(raw).hexdigest() == a["sha256"])
            attrs = json.loads(raw)["data"]["attributes"]
            check(all(attrs[k] == a[k] for k in ("doi","titles","publisher","publicationYear","version","url")))
            check(attrs["rightsList"] == a["rights"])
    check(not any(x["filename"].lower().endswith("data.zip") for x in logs))
    print(json.dumps({"checks": checks, "status": "PASS", "evidence": "offline metadata/decision consistency only",
                      "original_metadata_checked": bool(args.original_metadata), "external_scores": 0}, sort_keys=True))
if __name__ == "__main__":
    main()
