"""S94-A deterministic derivation of candidate, no modification of parent."""
import hashlib
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
PARENT = HERE.parent / 'TLog_V3_4_0_Universel_Candidate.py'
OUT = HERE / 'TLog_V3_4_1_Universel_Candidate.py'
BASE_SHA = 'e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e'
def main():
    raw = PARENT.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == BASE_SHA
    s = raw.decode('utf-8')
    def replace(old,new):
        nonlocal s
        assert s.count(old)==1, old
        s=s.replace(old,new)
    # Single section 03A extension and explicit opt-in, no new dispatcher.
    replace('TLog V3.4.0-candidate-s91 —','TLog V3.4.1-candidate-s94 —')
    replace('Aucun résultat de campagne ni modèle universel de nul incorporé.',
            'S94 : contrat optionnel scale_contract dans --h8, avec support,\n'
            'cadence, b/b0 et tension externe signée entre échelles déclarées.\n'
            'Aucun résultat de campagne ni modèle universel de nul incorporé.')
    replace('VERSION = "3.4.0-candidate-s91"',
            'VERSION = "3.4.1-candidate-s94"\nS94_PARENT_SHA256 = "'+BASE_SHA+'"')
    replace('def h8_analyze(request):', (HERE/'scale_impl.txt').read_text()+'def h8_analyze(request):')
    replace('"flow_calibration", "reference_model"}',
            '"flow_calibration", "reference_model", "scale_contract"}')
    replace('    direct = request.get("direct_measures", [])',
            '    scale_definition = None\n'
            '    if "scale_contract" in request:\n'
            '        if "cutoff" not in request:\n'
            '            raise ValueError("scale_contract requires an explicit exclusive cutoff")\n'
            '        scale_definition = _h8_scale_definition(request["scale_contract"], windows)\n'
            '    direct = request.get("direct_measures", [])')
    replace('                               "dependence_and_exchangeability_not_verified": True}\n    return report\n\n\ndef h8_cli',
            '                               "dependence_and_exchangeability_not_verified": True}\n'
            '    if scale_definition is not None:\n'
            '        report["scale_contract"] = _h8_scale_contract(scale_definition, report)\n'
            '    return report\n\n\ndef h8_cli')
    replace('help="strict JSON tlog-h8-v1; see --help-all and guide"',
            'help="strict JSON tlog-h8-v1, optional scale_contract tlog-h8-scale-v1; see --help-all and guide"')
    replace('# === END TLOG 03A H8_ANALYSE_PRINCIPALE ===',
            (HERE/'scale_selftest.txt').read_text()+'\n# === END TLOG 03A H8_ANALYSE_PRINCIPALE ===')
    replace('"distribution": "universal_h8_S91_candidate",','"distribution": "universal_h8_S94_candidate",')
    replace('"parent_sha256": S91_PARENT_SHA256,',
            '"parent_sha256": S94_PARENT_SHA256,\n        "s91_previous_parent_sha256": S91_PARENT_SHA256,')
    replace('            "old_routes_preserved": True,',
            '            "old_routes_preserved": True,\n'
            '            "optional_scale_contract": {\n'
            '                "schema": "tlog-h8-scale-v1",\n'
            '                "scope": "declared external Q/reference, nested common-end past windows, signed logarithmic segments",\n'
            '                "no_automatic_dimension_or_reference": True,\n'
            '                "C7": "external scale path not calibrated",\n'
            '                "C8": "declared numerical support only",\n'
            '            },')
    replace('                "C1/C4 mesures directes déclarées ; C2/C3/C5/C6 29 champs ; C7/C8 transversaux.\\n"',
            '                "C1/C4 mesures directes déclarées ; C2/C3/C5/C6 29 champs ; C7/C8 transversaux.\\n"\n'
            '                "S94 option scale_contract (tlog-h8-scale-v1) : cutoff explicite, fenêtres imbriquées à fin commune; b, Q et référence externes, cumul et signes.\\n"')
    replace("    'S91_h8_primary_analysis': h8_selftest,",
            "    'S91_h8_primary_analysis': h8_selftest,\n    'S94_declared_scale_contract': _h8_scale_selftest,")
    # Refresh only integrity metadata and canonical seal.
    data=s.encode('utf-8')
    for m in re.finditer(rb"(?m)^# === BEGIN TLOG ([^\r\n]+) ===\n",data):
        label=m.group(1).decode()
        end=("# === END TLOG "+label+" ===\n").encode()
        endpos=data.index(end,m.end())
        digest=hashlib.sha256(data[m.end():endpos]).hexdigest()
        pattern=rf"(?m)^(    '{re.escape(label)}': ')[0-9a-f]{{64}}(',)$"
        s,k=re.subn(pattern,lambda a:a.group(1)+digest+a.group(2),s)
        assert k==1,label
    s,k=re.subn(r"(?m)^(_TLOG_SOURCE_SEAL_SHA256 = ')[0-9a-f]{64}(')$",
                lambda m:m.group(1)+'0'*64+m.group(2),s)
    assert k==1
    canonical=hashlib.sha256(s.encode()).hexdigest()
    s=s.replace("_TLOG_SOURCE_SEAL_SHA256 = '"+'0'*64+"'", "_TLOG_SOURCE_SEAL_SHA256 = '"+canonical+"'")
    OUT.write_bytes(s.encode('utf-8'))
    assert hashlib.sha256(PARENT.read_bytes()).hexdigest()==BASE_SHA
    print(hashlib.sha256(OUT.read_bytes()).hexdigest())

if __name__=='__main__':
    main()
