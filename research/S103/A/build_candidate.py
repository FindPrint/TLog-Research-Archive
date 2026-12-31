"""S103 A: opt-in SVG render only; seal the candidate source, never parent."""
import argparse, hashlib, pathlib, re
P=pathlib.Path(__file__).resolve().parent
base='332ae48463ea33b8f9a7f036d41de658d777b610e2205741fb7743209c29568c'
a=argparse.ArgumentParser()
a.add_argument('--parent',type=pathlib.Path,default=P.parents[1]/'s102/A/TLog_V3_4_4_Universel_Candidate.py')
a.add_argument('--out',type=pathlib.Path,default=P/'TLog_V3_4_5_Universel_Candidate.py')
args=a.parse_args()
assert args.out.resolve()!=args.parent.resolve()
raw=args.parent.read_bytes();assert hashlib.sha256(raw).hexdigest()==base
s=raw.decode()
def replace(old,new):
    global s
    assert s.count(old)==1,old
    s=s.replace(old,new)
replace('TLog V3.4.4-candidate-s102-loupe —','TLog V3.4.5-candidate-s103-svg —')
replace('VERSION = "3.4.4-candidate-s102-loupe"','VERSION = "3.4.5-candidate-s103-svg"\nS103_PARENT_SHA256 = "'+base+'"')
replace('"distribution": "universal_h8_S102_loupe_candidate",','"distribution": "universal_h8_S103_svg_candidate",')
replace('"parent_sha256": S102_PARENT_SHA256,','"parent_sha256": S103_PARENT_SHA256,\n        "s102_previous_parent_sha256": S102_PARENT_SHA256,')
replace('29 champs par role, profils signes et correction de Holm conjointe.',
        '29 champs par role, profils signes et correction de Holm conjointe.\nS103 : --figures-dir dossier_neuf sur H8, export SVG descriptif sans recalcul.')
replace('def h8_cli(argv):',''+(P/'svg_fragment.py').read_text()+'def h8_cli(argv):')
replace('''    parser.add_argument("--output", help="new output path, never overwrites")
    args = parser.parse_args(argv)
    try:
        result = h8_analyze(_v33_json_object(args.input))
        _v33_write_json(result, args.output, args.input)
    except''','''    parser.add_argument("--output", help="new output path, never overwrites")
    parser.add_argument("--figures-dir", help="optional new directory of descriptive SVG pages; no recalculation or overwrite")
    args = parser.parse_args(argv)
    try:
        if args.figures_dir is not None:
            _h8_svg_preflight(args.input, args.output, args.figures_dir)
        result = h8_analyze(_v33_json_object(args.input))
        if args.figures_dir is None:
            _v33_write_json(result, args.output, args.input)
        else:
            pages = _h8_svg_pages(result)
            _h8_svg_preflight(args.input, args.output, args.figures_dir)
            # JSON file, when requested, is authoritative. Its successful
            # creation is not rolled back if the separate figure export fails.
            if args.output is not None:
                _v33_write_json(result, args.output, args.input)
            try:
                _h8_svg_publish(args.figures_dir, pages, result)
            except (OSError, ValueError) as exc:
                raise ValueError("SVG export incomplete; missing manifest means incomplete directory; "
                                 "requested JSON file may already exist: " + str(exc)) from exc
            if args.output is None:
                _v33_write_json(result, None, args.input)
    except''')
replace('''    checks["no_automatic_null"] = raw["classes"]["C7"]["status"] == "NOT_REQUESTED"
    checks["suffix_invariant"]''','''    checks["no_automatic_null"] = raw["classes"]["C7"]["status"] == "NOT_REQUESTED"
    # SVG is an optional projection, not a new estimator or verdict.
    import xml.etree.ElementTree as ET
    snapshot=json.dumps(clean_json(o),sort_keys=True,allow_nan=False)
    pages=_h8_svg_pages(o)
    roots=[ET.fromstring(p) for p in pages.values()]
    allowed={"svg","title","desc","g","rect","text"}
    checks["s103_svg_read_only_complete"] = (
        len(pages)==2 and pages==_h8_svg_pages(o)
        and all(k.encode() in pages["002_champs.svg"] for k in V25_BATTERY_NAMES)
        and all(e.tag.split("}")[-1] in allowed for r in roots for e in r.iter())
        and snapshot==json.dumps(clean_json(o),sort_keys=True,allow_nan=False))
    checks["suffix_invariant"]''')
replace('''            "old_routes_preserved": True,
            "optional_multiflux_contract":''','''            "old_routes_preserved": True,
            "optional_svg_export": {
                "flag": "--figures-dir", "schema": "tlog-h8-svg-v1",
                "scope": "read-only SVG pages and manifest, no additional numerical computation or physical claim",
                "directory": "explicit new directory; individual files exclusive; manifest last",
                "dependency": "stdlib only", "limits": "150 pages, 32 MiB total SVG",
            },
            "optional_multiflux_contract":''')
data=s.encode()
for m in re.finditer(rb'(?m)^# === BEGIN TLOG ([^\r\n]+) ===\n',data):
    label=m.group(1).decode();end=data.index(("# === END TLOG "+label+" ===\n").encode(),m.end())
    digest=hashlib.sha256(data[m.end():end]).hexdigest()
    s,k=re.subn(rf"(?m)^(    '{re.escape(label)}': ')[0-9a-f]{{64}}(',)$",lambda a:a.group(1)+digest+a.group(2),s)
    assert k==1
s,k=re.subn(r"(?m)^(_TLOG_SOURCE_SEAL_SHA256 = ')[0-9a-f]{64}(')$",lambda m:m.group(1)+'0'*64+m.group(2),s);assert k==1
canonical=hashlib.sha256(s.encode()).hexdigest()
s=s.replace("_TLOG_SOURCE_SEAL_SHA256 = '"+'0'*64+"'","_TLOG_SOURCE_SEAL_SHA256 = '"+canonical+"'")
with args.out.open("xb") as fp:fp.write(s.encode())
assert hashlib.sha256(args.parent.read_bytes()).hexdigest()==base
print(hashlib.sha256(args.out.read_bytes()).hexdigest())
