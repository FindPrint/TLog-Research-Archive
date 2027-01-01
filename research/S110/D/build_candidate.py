#!/usr/bin/env python3
"""Build the single-file S110 candidate from the byte-exact S104 parent and canonical source fragments."""
from pathlib import Path
import argparse
import hashlib
import re

BASE = Path(__file__).resolve().parent
PARENT = BASE.parent.parent / 's104' / 'E' / 'TLog_V3_4_6_Universel_Candidate.py'
PARENT_SHA = '1d2e15c6c97559083a6dd50e5cf5cfb5cedd947bbaafd8905038df4a4f4f9cbb'
VERSION = '3.5.0-candidate-s110-c8-observability'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--parent', type=Path, default=PARENT)
    p.add_argument('--envelope', type=Path, default=BASE.parent/'A'/'c8_envelope.py')
    p.add_argument('--reference', type=Path, default=BASE.parent/'B'/'c8_reference.py')
    p.add_argument('--atlas', type=Path, default=BASE.parent/'C'/'response_atlas.py')
    p.add_argument('--integration', type=Path, default=BASE/'observability_integration.py')
    p.add_argument('--selftest', type=Path, default=BASE/'observability_selftest.py')
    p.add_argument('--output', type=Path, default=BASE/'TLog_V3_5_0_Universel_Candidate.py')
    args = p.parse_args()
    raw = args.parent.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PARENT_SHA:
        raise ValueError('S104 parent hash mismatch')
    src = raw.decode('utf-8')

    def replace_once(old, new):
        nonlocal src
        if src.count(old) != 1:
            raise ValueError(f'Non-unique patch anchor: {old!r} ({src.count(old)})')
        src = src.replace(old, new, 1)

    replace_once('TLog V3.4.6-candidate-s104-scale-metrology', 'TLog V'+VERSION)
    replace_once("Une étendue d'axe arrondie ne certifie pas l'égalité exacte à b.",
        """Une étendue d'axe arrondie ne certifie pas l'égalité exacte à b.
S110 : contrat H8 optionnel observability (C8), unités et acquisitions déclarées,
enveloppes exactes sous hypothèses externes, alias des références et atlas de
réponses signées ; aucune calibration automatique ni prédiction certifiée.""")
    replace_once('VERSION = "3.4.6-candidate-s104-scale-metrology"',
                 f'VERSION = "{VERSION}"\nS110_PARENT_SHA256 = "{PARENT_SHA}"')
    replace_once('"distribution": "universal_h8_S104_scale_metrology_candidate",',
                 '"distribution": "universal_h8_S110_c8_observability_candidate",')
    replace_once('"parent_sha256": S104_PARENT_SHA256,',
                 '"parent_sha256": S110_PARENT_SHA256,\n        "s104_previous_parent_sha256": S104_PARENT_SHA256,')
    replace_once('    _h8_keys(request, required, {"axis_tolerance", "profile_pairs"}, "joint H8")',
        '    _h8_keys(request, required, {"axis_tolerance", "profile_pairs", "observability"}, "joint H8")')
    replace_once('''    cutoff = _v33_int(request["cutoff"], "cutoff", 2, min(100000, len(request["axis"])))
    axis = request["axis"][:cutoff]''',
        '''    cutoff = _v33_int(request["cutoff"], "cutoff", 2, min(100000, len(request["axis"])))
    observations = _h8_observability_prepare(request, cutoff)
    axis = request["axis"][:cutoff]''')
    # Attach even to refused joint support, retaining reason and explicit
    # external contracts as separate from the qualified H8 observations.
    start = src.index('def h8_multiflux_analyze(request):')
    stop = src.index('\ndef _h8_joint_signed_profiles', start)
    joint = src[start:stop]
    if joint.count('return result') != 3:
        raise ValueError('Unexpected joint return cardinality')
    src = src[:start] + joint.replace('return result',
        'return _h8_observability_attach(result, observations)') + src[stop:]

    replace_once('"flow_calibration", "reference_model", "scale_contract"}',
                 '"flow_calibration", "reference_model", "scale_contract", "observability"}')
    replace_once('''    cutoff = _v33_int(request.get("cutoff", len(request["values"])), "cutoff", 1, min(len(request["values"]), 100_000))
    # Prefix only''',
        '''    cutoff = _v33_int(request.get("cutoff", len(request["values"])), "cutoff", 1, min(len(request["values"]), 100_000))
    observations = _h8_observability_prepare(request, cutoff)
    # Prefix only''')
    replace_once('''    if scale_definition is not None:
        report["scale_contract"] = _h8_scale_contract(scale_definition, report)
    return report''',
        '''    if scale_definition is not None:
        report["scale_contract"] = _h8_scale_contract(scale_definition, report)
    return _h8_observability_attach(report, observations)''')
    fragments = [args.envelope,args.reference,args.atlas,args.integration]
    extension = '\n\n'.join(f.read_text(encoding='utf-8').strip() for f in fragments)
    replace_once('def h8_analyze(request):', extension+'\n\n\ndef h8_analyze(request):')
    replace_once('''    if sum(map(len,pages.values()))>32*1024*1024:''',
        '''    if "observability" in report:
        extra = _h8_observability_svg(report)
        if (len(pages)+len(extra)>150 or set(pages).intersection(extra)
                or any(not name.startswith("observabilite-") or not name.endswith(".svg")
                       or "/" in name or "\\\\" in name or not isinstance(raw, bytes)
                       for name, raw in extra.items())):
            raise ValueError("SVG observability page contract or total budget exceeded")
        pages.update(extra)
    if sum(map(len,pages.values()))>32*1024*1024:''')
    replace_once('help="strict JSON tlog-h8-v1 or tlog-h8-multiflux-v1; optional scale_contract tlog-h8-scale-v1; see --help-all and guide"',
                 'help="strict JSON tlog-h8-v1 or tlog-h8-multiflux-v1; optional scale_contract or observability; see --help-all and guide"')
    replace_once('# === END TLOG 03A H8_ANALYSE_PRINCIPALE ===',
        args.selftest.read_text(encoding='utf-8').strip()+'\n\n\n# === END TLOG 03A H8_ANALYSE_PRINCIPALE ===')
    replace_once('''            "optional_scale_contract": {''',
        '''            "optional_observability": {
                "schema": "tlog-h8-observability-v1",
                "scope": "optional conditional metrology; external declarations and report-only response atlas; no physical or causal certification",
                "requires_explicit_cutoff": True,
                "components": ["envelope", "reference", "atlas"],
                "C8": "external bound provenance and availability declared, not independently verified",
                "C7": "no new null or calibrated uncertainty",
                "no_automatic_dimension_or_reference": True,
            },
            "optional_scale_contract": {''')
    replace_once('''                "S94 option scale_contract (tlog-h8-scale-v1) : cutoff explicite, fenêtres imbriquées à fin commune; b, Q et référence externes, cumul et signes.\\n"''',
        '''                "S94 option scale_contract (tlog-h8-scale-v1) : cutoff explicite, fenêtres imbriquées à fin commune; b, Q et référence externes, cumul et signes.\\n"
                "S110 option observability (tlog-h8-observability-v1) : cutoff explicite, enveloppes conditionnelles C8, alias des références et atlas signé.\\n"''')
    replace_once("    'S95_joint_h8_contract': _h8_multiflux_selftest,",
                 "    'S95_joint_h8_contract': _h8_multiflux_selftest,\n    'S110_conditional_observability': _h8_observability_selftest,")
    # Re-seal from the exact static source; unchanged section body hashes remain unchanged.
    for m in list(re.finditer(r'(?m)^# === BEGIN TLOG ([^\n]+) ===\n', src)):
        label=m[1]
        body=src[m.end():src.index(f'# === END TLOG {label} ===\n',m.end())]
        digest=hashlib.sha256(body.encode()).hexdigest()
        old=re.search(r"(?m)^    '"+re.escape(label)+r"': '([0-9a-f]{64})',",src)
        if old is None:
            raise ValueError('Missing section seal '+label)
        src=src[:old.start(1)]+digest+src[old.end(1):]
    seal=re.search(r"(?m)^_TLOG_SOURCE_SEAL_SHA256 = '([0-9a-f]{64})'\n",src)
    if seal is None:
        raise ValueError('Missing canonical full-file seal')
    canonical=src[:seal.start(1)]+'0'*64+src[seal.end(1):]
    src=src[:seal.start(1)]+hashlib.sha256(canonical.encode()).hexdigest()+src[seal.end(1):]
    payload=src.encode('utf-8')
    compile(src,str(args.output),'exec')
    # Never overwrite an existing candidate silently.
    with args.output.open('xb') as f:
        f.write(payload)
    print(args.output,len(payload),hashlib.sha256(payload).hexdigest())


if __name__=='__main__':
    main()
