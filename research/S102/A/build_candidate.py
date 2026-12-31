"""Minimal S102 A loupe resolution qualification; original untouched."""
import argparse, hashlib, pathlib, re
P=pathlib.Path(__file__).resolve().parent
base='569e51d33e28fc16a5fd1c01fe1a895af774a276dd42ec894aa7952ddb3e9e1b'
a=argparse.ArgumentParser();a.add_argument('--parent',type=pathlib.Path,default=P.parents[1]/'s101/D/TLog_V3_4_3_Universel_Candidate.py');a.add_argument('--out',type=pathlib.Path,default=P/'TLog_V3_4_4_Universel_Candidate.py');args=a.parse_args()
assert args.out.resolve()!=args.parent.resolve();raw=args.parent.read_bytes();assert hashlib.sha256(raw).hexdigest()==base;s=raw.decode()
def replace(old,new):
 global s
 assert s.count(old)==1,old;s=s.replace(old,new)
replace('TLog V3.4.3-candidate-s101-c4 —','TLog V3.4.4-candidate-s102-loupe —')
replace('VERSION = "3.4.3-candidate-s101-c4"','VERSION = "3.4.4-candidate-s102-loupe"\nS102_PARENT_SHA256 = "'+base+'"')
replace('"distribution": "universal_h8_S101_c4_candidate",','"distribution": "universal_h8_S102_loupe_candidate",')
replace('"parent_sha256": S101_PARENT_SHA256,','"parent_sha256": S102_PARENT_SHA256,\n        "s101_previous_parent_sha256": S101_PARENT_SHA256,')
replace('Independent MC reference draws, then held null ranks; no epsilon scale or extrapolation.','Independent MC reference draws; distinguish amplitude from held empirical ranks.')
replace('''    if sd <= 0 or not np.isfinite(sd):
        out["status"] = "NULL_ZERO_DISPERSION"''','''    # A nonzero float64 span can still be below the representation
    # contract. Refuse its standardized magnitude (and any derived z
    # contrast), without confusing an empirical rank with a z-score.
    resolution = v25_resolution_contract(a)
    if resolution["unresolved"]:
        out["status"] = "NULL_DISPERSION_BELOW_NUMERICAL_RESOLUTION"
        out["reference_resolution_contract"] = resolution
        out["rank_status"] = "NO_INFERENCE"
        if inference and len(tr) == len(a) and te and all(v is not None for v in te):
            from fractions import Fraction

            # Center on the exact mean of the represented binary64 values.
            # Work in original units so a tiny null SD is never a divisor.
            c_exact = sum(Fraction(float(v)) for v in a) / len(a)
            distance = abs(Fraction(x) - c_exact)
            magnitude = float(np.max(np.abs(a)))
            exceed = 0
            for v in te:
                v_distance = abs(Fraction(v) - c_exact)
                # Include numerical ties conservatively at the largest
                # operand magnitude, using the existing 32-ULP contract.
                floor = v25_resolution_contract(
                    [max(magnitude, abs(x), abs(v))]
                )["representation_floor"]
                if floor is None:
                    exceed += 1
                else:
                    exceed += int(v_distance + Fraction(floor) >= distance)
            out["p_raw"] = (1 + exceed) / (len(te) + 1)
            out["rank_status"] = "EMPIRICAL_RAW_DISTANCE_RANK_CONDITIONAL_NO_Z"
        return out, None, None
    if sd <= 0 or not np.isfinite(sd):
        out["status"] = "NULL_ZERO_DISPERSION"''')
replace('''    check("shared_registry_29", lambda: len(V25_BATTERY_NAMES) == 29)
''','''    check("shared_registry_29", lambda: len(V25_BATTERY_NAMES) == 29)
    def loupe_resolution_test():
        for exponent in (-400, 0, 400):
            unit = math.ldexp(1.0, exponent)
            a = [unit, float(np.nextafter(unit, np.inf))] * 2
            c, held, z = s46_loupe_calibration(1.01 * unit, a, a, True)
            if (c["status"] != "NULL_DISPERSION_BELOW_NUMERICAL_RESOLUTION"
                    or c["p_raw"] != 0.2 or z is not None or held is not None):
                return False
            c, _, _ = s46_loupe_calibration(a[1], a, a, True)
            if c["p_raw"] != 1.0:
                return False
        return True
    check("s102_loupe_resolution_rank_separate", loupe_resolution_test)
''')
data=s.encode()
for m in re.finditer(rb'(?m)^# === BEGIN TLOG ([^\r\n]+) ===\n',data):
 label=m.group(1).decode();end=data.index(("# === END TLOG "+label+" ===\n").encode(),m.end()); digest=hashlib.sha256(data[m.end():end]).hexdigest()
 s,k=re.subn(rf"(?m)^(    '{re.escape(label)}': ')[0-9a-f]{{64}}(',)$",lambda a:a.group(1)+digest+a.group(2),s);assert k==1
s,k=re.subn(r"(?m)^(_TLOG_SOURCE_SEAL_SHA256 = ')[0-9a-f]{64}(')$",lambda m:m.group(1)+'0'*64+m.group(2),s);assert k==1
canonical=hashlib.sha256(s.encode()).hexdigest();s=s.replace("_TLOG_SOURCE_SEAL_SHA256 = '"+'0'*64+"'","_TLOG_SOURCE_SEAL_SHA256 = '"+canonical+"'")
args.out.write_bytes(s.encode());assert hashlib.sha256(args.parent.read_bytes()).hexdigest()==base;print(hashlib.sha256(args.out.read_bytes()).hexdigest())
