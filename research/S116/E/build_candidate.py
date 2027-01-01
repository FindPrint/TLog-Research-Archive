#!/usr/bin/env python3
"""Build V3.5.1 from exact V3.5.0; additive C8 embedding bound diagnostics."""
import argparse
import hashlib
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent.parent / "s110/D/R1/TLog_V3_5_0_Universel_Candidate.py"
PARENT_SHA = "8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be"
VERSION = "3.5.1-candidate-s116-c8-embedding-support"
NAME = "TLog_V3_5_1_Universel_Candidate.py"


def build(parent, output):
    raw = parent.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PARENT_SHA:
        raise ValueError("parent hash mismatch")
    src = raw.decode("utf-8")

    def replace(old, new):
        nonlocal src
        if src.count(old) != 1:
            raise ValueError(f"ambiguous patch anchor ({src.count(old)}): {old[:80]!r}")
        src = src.replace(old, new, 1)

    replace('TLog V3.5.0-candidate-s110-c8-observability', 'TLog V'+VERSION)
    replace('réponses signées ; aucune calibration automatique ni prédiction certifiée.\n',
        'réponses signées ; aucune calibration automatique ni prédiction certifiée.\n'
        'S116 : C8 compare TwoNN/LevinaBickel à leur dimension ambiante de plongement ;\n'
        'la valeur brute et son statut sont préservés, sans écrêtage ni verdict physique.\n')
    replace('VERSION = "3.5.0-candidate-s110-c8-observability"',
        f'VERSION = "{VERSION}"\nS116_PARENT_SHA256 = "{PARENT_SHA}"')
    replace('"distribution": "universal_h8_S110_c8_observability_candidate",',
        '"distribution": "universal_h8_S116_c8_embedding_support_candidate",')
    replace('"parent_sha256": S110_PARENT_SHA256,',
        '"parent_sha256": S116_PARENT_SHA256,\n        "s110_previous_parent_sha256": S110_PARENT_SHA256,')
    replace('def s57_qualified_battery(\n', (HERE/'embedding_check.py').read_text().rstrip()+'\n\n\ndef s57_qualified_battery(\n')
    replace('''        if (
            k == "InformationD1"
            and backend == "native"
            and isinstance(known, dict)
        ):''','''        if k in ("TwoNN", "LevinaBickel"):
            fields[k]["embedding_dimension_check"] = _s116_embedding_dimension_check(
                k, v, status, contract, known)
        if (
            k == "InformationD1"
            and backend == "native"
            and isinstance(known, dict)
        ):''')
    replace('''            "effective_independent_sample_count": None,
        }
        _h8_direct''','''            "effective_independent_sample_count": None,
            "embedding_dimension_diagnostics": {
                field: dict(battery["fields"][field]["embedding_dimension_check"])
                for field in ("TwoNN", "LevinaBickel")
            },
        }
        _h8_direct''')
    # Atlas field C8 is projected from the authoritative precomputed report;
    # endpoints later deepcopy this record. Preserve all historical statuses.
    replace('''                    entry["fields"][field] = field_record
                    key = (name, window["name"], rep_name, field)''',
        '''                    if "embedding_dimension_check" in q:
                        field_record["C8"]["embedding_dimension_check"] = copy.deepcopy(
                            q["embedding_dimension_check"])
                    entry["fields"][field] = field_record
                    key = (name, window["name"], rep_name, field)''')
    replace('''                    color = "#dce9e5" if available else "#e0e2e6"
                    x = x0+j*cw
                    rows.append(box(x, y, cw-3, 40, color))''',
        '''                    diagnostic = q.get("embedding_dimension_check", {})
                    above = diagnostic.get("status") == "ABOVE_EMBEDDING_AMBIENT_BOUND"
                    color = "#ffe3bd" if above else "#dce9e5" if available else "#e0e2e6"
                    x = x0+j*cw
                    rows.append(box(x, y, cw-3, 40, color))''')
    replace('''                    rows.append(text(x+8, y+33, q["status"], 12, False, 48))
                y += 43
            add(f"29 champs | {role}: {name} | {rep_name}",
                "Valeurs dans leur propre unité ; vert pâle = disponible (pas un verdict), ? = non estimable ; 0 conservé.",''',
        '''                    annotation = (q["status"] + " | C8: d > m=" +
                                  str(diagnostic["ambient_dimension"]) if above else q["status"])
                    rows.append(text(x+8, y+33, annotation, 12, False, 48))
                y += 43
            add(f"29 champs | {role}: {name} | {rep_name}",
                "Valeurs natives ; vert = disponible (non physique) ; ambre = d > m (C8) ; ? = non estimable ; 0 conservé.",''')
    replace('''            "old_routes_preserved": True,
            "optional_svg_export": {''',
        '''            "old_routes_preserved": True,
            "embedding_dimension_check": {
                "fields": ["TwoNN", "LevinaBickel"],
                "scope": "Numeric comparison to actual constructed embedding coordinate count; not inferred physical dimension or effective rank",
                "excess": "Diagnostic only: raw values, original statuses, profiles, null computations and registry preserved",
                "automatic_reference_or_clipping": False,
                "uncertainty_calibrated": False,
            },
            "optional_svg_export": {''')
    replace('''                "S110 option observability (tlog-h8-observability-v1) : cutoff explicite, enveloppes conditionnelles C8, alias des références et atlas signé.\\n"''',
        '''                "S110 option observability (tlog-h8-observability-v1) : cutoff explicite, enveloppes conditionnelles C8, alias des références et atlas signé.\\n"
                "S116 C8 : comparaison de TwoNN/LevinaBickel à m effectivement construit ; diagnostic d>m sans écrêtage ni changement du statut numérique.\\n"''')
    replace('# === END TLOG 16 S57_QUALIFICATION_METROLOGIQUE ===',
        (HERE/'selftest_s116.py').read_text().rstrip()+'\n\n\n# === END TLOG 16 S57_QUALIFICATION_METROLOGIQUE ===')
    replace("    'S57_qualification': s57_qualification_selftest,",
        "    'S57_qualification': s57_qualification_selftest,\n    'S116_embedding_dimension_check': _s116_embedding_selftest,")
    # Update only recalculated section seals and canonical source seal.
    for match in list(re.finditer(r'(?m)^# === BEGIN TLOG ([^\n]+) ===\n', src)):
        label = match[1]
        digest = hashlib.sha256(src[match.end():src.index(
            f'# === END TLOG {label} ===\n', match.end())].encode()).hexdigest()
        old = re.search(r"(?m)^    '"+re.escape(label)+r"': '([0-9a-f]{64})',", src)
        if old is None:
            raise ValueError("missing section seal "+label)
        src = src[:old.start(1)]+digest+src[old.end(1):]
    seal = re.search(r"(?m)^_TLOG_SOURCE_SEAL_SHA256 = '([0-9a-f]{64})'\n",src)
    if seal is None:
        raise ValueError("missing canonical source seal")
    canonical = src[:seal.start(1)]+"0"*64+src[seal.end(1):]
    src = src[:seal.start(1)]+hashlib.sha256(canonical.encode()).hexdigest()+src[seal.end(1):]
    compile(src,str(output),"exec")
    with output.open("xb") as f:
        f.write(src.encode("utf8"))
    print(output, len(src.encode("utf8")), hashlib.sha256(src.encode("utf8")).hexdigest())


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent", type=Path, default=PARENT)
    p.add_argument("--output", type=Path, default=HERE/NAME)
    a=p.parse_args()
    build(a.parent,a.output)
