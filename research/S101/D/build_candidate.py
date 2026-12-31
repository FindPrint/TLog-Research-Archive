"""Minimal S101 D C4 proxy resolution qualification; original untouched."""
import argparse, hashlib, pathlib, re
P=pathlib.Path(__file__).resolve().parent
base='950df6e54188440b213aac04422df65b5bbff35cf59f1bbec550a01aa42e0b06'
a=argparse.ArgumentParser();a.add_argument('--parent',type=pathlib.Path,default=P.parents[1]/'s95/D/TLog_V3_4_2_Universel_Candidate.py');a.add_argument('--out',type=pathlib.Path,default=P/'TLog_V3_4_3_Universel_Candidate_S101.py');args=a.parse_args()
assert args.out.resolve()!=args.parent.resolve();raw=args.parent.read_bytes();assert hashlib.sha256(raw).hexdigest()==base;s=raw.decode()
def replace(old,new):
 global s
 assert s.count(old)==1,old;s=s.replace(old,new)
replace('TLog V3.4.2-candidate-s95 —','TLog V3.4.3-candidate-s101-c4 —')
replace('VERSION = "3.4.2-candidate-s95"','VERSION = "3.4.3-candidate-s101-c4"\nS101_PARENT_SHA256 = "'+base+'"')
replace('"distribution": "universal_h8_S95_candidate",','"distribution": "universal_h8_S101_c4_candidate",')
replace('"parent_sha256": S95_PARENT_SHA256,','"parent_sha256": S101_PARENT_SHA256,\n        "s95_previous_parent_sha256": S95_PARENT_SHA256,')
replace('''            # Only adjacent declared regular samples, not a relaxation time.
            try:
                z = _zscore(values)''','''            # Only adjacent declared regular samples, not a relaxation time.
            # Do not turn variations below declared or numerical resolution
            # into a full-amplitude standardized correlation. A numeric zero
            # range remains descriptive C1 evidence, not a C4 zero estimate.
            resolution = v25_resolution_contract(values, cfg["resolution"])
            if resolution["span"] is None or resolution["span"] == 0 or resolution["unresolved"]:
                item["proxy_qualification"] = (
                    "REFUSED_NUMERIC_RANGE" if resolution["span"] is None else
                    "NON_ESTIMABLE_CONSTANT" if resolution["span"] == 0 else
                    "REFUSED_UNRESOLVED_RESOLUTION"
                )
                continue
            try:
                z = _zscore(values)''')
replace('''    checks["reference_4_unchanged"] = o["references"]["historical_reference"]["value"] == 4
    return {"tests":checks''','''    checks["reference_4_unchanged"] = o["references"]["historical_reference"]["value"] == 4
    # S101: the C4 descriptive proxy must respect the same numeric resolution
    # as the 29-field preflight while C1 retains finite measured range.
    for key, series, resolution, expected in (
        ("binary64_floor", [1., float(np.nextafter(1., 2.))]*24, None, "REFUSED_UNRESOLVED_RESOLUTION"),
        ("declared_floor", [1., 1.00000001]*24, 1e-6, "REFUSED_UNRESOLVED_RESOLUTION"),
        ("constant", [1.]*48, None, "NON_ESTIMABLE_CONSTANT"),
    ):
        r = h8_analyze({**req, "values":series, "resolution":resolution, "proxies":True})["windows"][0]["representations"]["raw"]
        checks["s101_c4_"+key] = (r["status"] == "REFUSED_PREFLIGHT" and not r["classes"]["C4"]["proxies"] and
            r["classes"]["C4"]["proxy_qualification"] == expected and len(r["classes"]["C1"]["proxies"]) == 1)
    return {"tests":checks''')
data=s.encode()
for m in re.finditer(rb'(?m)^# === BEGIN TLOG ([^\r\n]+) ===\n',data):
 label=m.group(1).decode();end=data.index(("# === END TLOG "+label+" ===\n").encode(),m.end()); digest=hashlib.sha256(data[m.end():end]).hexdigest()
 s,k=re.subn(rf"(?m)^(    '{re.escape(label)}': ')[0-9a-f]{{64}}(',)$",lambda a:a.group(1)+digest+a.group(2),s);assert k==1
s,k=re.subn(r"(?m)^(_TLOG_SOURCE_SEAL_SHA256 = ')[0-9a-f]{64}(')$",lambda m:m.group(1)+'0'*64+m.group(2),s);assert k==1
canonical=hashlib.sha256(s.encode()).hexdigest();s=s.replace("_TLOG_SOURCE_SEAL_SHA256 = '"+'0'*64+"'","_TLOG_SOURCE_SEAL_SHA256 = '"+canonical+"'")
args.out.write_bytes(s.encode());assert hashlib.sha256(args.parent.read_bytes()).hexdigest()==base;print(hashlib.sha256(args.out.read_bytes()).hexdigest())
