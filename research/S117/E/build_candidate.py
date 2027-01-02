#!/usr/bin/env python3
"""Build V3.6.0 from V3.5.1 exact, finite conditional catalog opt-in."""
import argparse, hashlib, re, textwrap
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=HERE.parent.parent/"s116/E/public/TLog_V3_5_1_Universel_Candidate.py"
PARENT_SHA="d221539f811ad866bb6b75ebd41e17f7b725100894f22bf4ce515369561723f5"
VERSION="3.6.0-candidate-s117-finite-inverse-catalog"
NAME="TLog_V3_6_0_Universel_Candidate.py"

def build(parent,output):
    raw=parent.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PARENT_SHA:raise ValueError("parent hash mismatch")
    src=raw.decode("utf8")
    def replace(old,new):
        nonlocal src
        if src.count(old)!=1:raise ValueError(f"ambiguous patch anchor ({src.count(old)}): {old[:100]!r}")
        src=src.replace(old,new,1)
    replace("TLog V3.5.1-candidate-s116-c8-embedding-support","TLog V"+VERSION)
    replace("la valeur brute et son statut sont préservés, sans écrêtage ni verdict physique.\n",
            "la valeur brute et son statut sont préservés, sans écrêtage ni verdict physique.\n"
            "S117 : catalogue inverse fini déclaré (C9/C10 candidats), vues multi-niveaux,\n"
            "questions simultanées, compatibilité exacte d'intervalles et contrôle MC\n"
            "diagnostique opt-in ; aucune moyenne, prior, classe ou causalité inférée.\n")
    replace('VERSION = "3.5.1-candidate-s116-c8-embedding-support"',
            f'VERSION = "{VERSION}"\nS117_PARENT_SHA256 = "{PARENT_SHA}"')
    replace('"distribution": "universal_h8_S116_c8_embedding_support_candidate",',
            '"distribution": "universal_h8_S117_finite_inverse_catalog_candidate",')
    replace('"parent_sha256": S116_PARENT_SHA256,',
            '"parent_sha256": S117_PARENT_SHA256,\n        "s116_previous_parent_sha256": S116_PARENT_SHA256,')
    # Move, without changing, the existing backend-specific type metadata
    # into a shared helper used by both H8 and the inverse declaration.
    loc=src.index('def s57_qualified_battery(')
    a=src.index('        contract = typed_field_contract(k)\n',loc)
    b=src.index('        kind = "categorical"',a)
    block=src[a:b]
    helper=('def s57_typed_field_contract(k, backend):\n'
            '    """Single backend-specific typed contract for qualified measurements."""\n'+
            textwrap.indent(textwrap.dedent(block),'    ')+'    return contract\n\n\n')
    replace(block,'        contract = s57_typed_field_contract(k, backend)\n')
    replace('def s57_qualified_battery(\n',helper+'def s57_qualified_battery(\n')
    replace('# S110 — qualification C8 conditionnelle sur déclarations explicites.',
            (HERE/'inverse_catalog.py').read_text().rstrip()+'\n\n\n# S110 — qualification C8 conditionnelle sur déclarations explicites.')
    replace('_h8_keys(spec, {"schema"}, {"envelope", "reference", "atlas"}, "observability")',
            '_h8_keys(spec, {"schema"}, {"envelope", "reference", "atlas", "inverse_catalog"}, "observability")')
    replace('''    # The atlas consumes only the final, existing H8 report.
    return result, ("atlas" in spec), spec.get("atlas")''',
            '''    if "inverse_catalog" in spec:
        result["scope"] = "CONDITIONAL_EXTERNAL_DECLARATIONS_ATLAS_OR_FINITE_CATALOG_ONLY"
        result["inverse_catalog"] = finite_inverse_catalog(spec["inverse_catalog"], expected_cutoff=cutoff)
        # The catalog uses its own explicit declared packets; no H8 estimator
        # value is silently converted into a bound or a physical hypothesis.
    # The atlas consumes only the final, existing H8 report.
    return result, ("atlas" in spec), spec.get("atlas")''')
    replace('''    if sum(map(len, pages.values())) > 16 * 1024 * 1024:
        raise ValueError("observability SVG total output budget exceeded (16 MiB)")''',
        '''    if "inverse_catalog" in contract:
        inverse = contract["inverse_catalog"]
        rows = []
        for vid, view in inverse["views"].items():
            rows.append((vid, f'non exclus={len(view["not_excluded_ids"])} ; '
                              f'testés complets={len(view["fully_tested_compatible_ids"])} ; '
                              f'non résolus={len(view["unresolved_not_excluded_ids"])}',
                         view["status"]))
            for q, item in view["questions"].items():
                labels = item["labels"]
                preview = ", ".join(labels[:5])
                if len(labels) > 5:
                    preview += f" … ({len(labels)} étiquettes ; voir JSON)"
                rows.append((vid + " / " + q, preview, item["status"]))
        page("catalogue-inverse", "Catalogue inverse fini · vues et questions",
             "Compatibilité sous déclarations ; aucune probabilité, causalité, loi physique, ni classe automatique.", rows)
    if sum(map(len, pages.values())) > 16 * 1024 * 1024:
        raise ValueError("observability SVG total output budget exceeded (16 MiB)")''')
    replace('''                "components": ["envelope", "reference", "atlas"],''',
            '''                "components": ["envelope", "reference", "atlas", "inverse_catalog"],''')
    replace('''        "s90_relative_axis_support": {''',
            '''        "finite_inverse_catalog": {
            "entrypoints": ["--inverse-catalog", "--h8 observability.inverse_catalog"],
            "schema": "tlog-finite-inverse-v1",
            "scope": "Finite rectangular declared reference catalog; exact simultaneous coordinate intersection; unknown retains unresolved candidates",
            "questions": "Explicit projections of the same complete not-excluded set",
            "mc_diagnostic": "Seeded finite pseudo-random subset; exact enumeration never pruned",
            "limits": {"hypotheses": 16384, "coordinates": 128, "views": 16, "questions": 16,
                       "prediction_cells": 262144, "view_coordinate_checks": 1000000,
                       "candidate_view_rows": 131072, "question_projection_slots": 262144, "acquisition_pair_checks": 1000000},
            "posterior_probability": "NOT_ESTIMATED",
            "physical_qualification": "NOT_ESTABLISHED",
        },
        "s90_relative_axis_support": {''')
    replace('''                "S116 C8 : comparaison de TwoNN/LevinaBickel à m effectivement construit ; diagnostic d>m sans écrêtage ni changement du statut numérique.\\n"''',
            '''                "S116 C8 : comparaison de TwoNN/LevinaBickel à m effectivement construit ; diagnostic d>m sans écrêtage ni changement du statut numérique.\\n"
                "S117 : --inverse-catalog --input catalogue.json (tlog-finite-inverse-v1) ; ou H8 observability.inverse_catalog ; catalogue fini, vues déclarées, questions et contrôle MC descriptif.\\n"''')
    replace("    '--calibrate-flow': _v33_flow_cli,","    '--calibrate-flow': _v33_flow_cli,\n    '--inverse-catalog': finite_inverse_cli,")
    replace("# === END TLOG 03A H8_ANALYSE_PRINCIPALE ===",
            (HERE/'selftest_s117.py').read_text().rstrip()+'\n\n\n# === END TLOG 03A H8_ANALYSE_PRINCIPALE ===')
    replace("    'S116_embedding_dimension_check': _s116_embedding_selftest,",
            "    'S116_embedding_dimension_check': _s116_embedding_selftest,\n    'S117_finite_inverse_catalog': _s117_inverse_selftest,")
    for match in list(re.finditer(r'(?m)^# === BEGIN TLOG ([^\n]+) ===\n',src)):
        label=match[1]
        digest=hashlib.sha256(src[match.end():src.index(f'# === END TLOG {label} ===\n',match.end())].encode()).hexdigest()
        old=re.search(r"(?m)^    '"+re.escape(label)+r"': '([0-9a-f]{64})',",src)
        if old is None:raise ValueError("missing section seal "+label)
        src=src[:old.start(1)]+digest+src[old.end(1):]
    seal=re.search(r"(?m)^_TLOG_SOURCE_SEAL_SHA256 = '([0-9a-f]{64})'\n",src)
    if seal is None:raise ValueError("missing source seal")
    canonical=src[:seal.start(1)]+"0"*64+src[seal.end(1):]
    src=src[:seal.start(1)]+hashlib.sha256(canonical.encode()).hexdigest()+src[seal.end(1):]
    compile(src,str(output),"exec")
    with output.open("xb") as f:f.write(src.encode("utf8"))
    print(output,len(src.encode("utf8")),hashlib.sha256(src.encode("utf8")).hexdigest())

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent",type=Path,default=PARENT)
    p.add_argument("--output",type=Path,default=HERE/NAME)
    a=p.parse_args();build(a.parent,a.output)
