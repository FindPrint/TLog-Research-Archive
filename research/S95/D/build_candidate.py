"""S95-D deterministic derivation of candidate, no modification of parent."""
import hashlib
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
PARENT = HERE.parent / 'TLog_V3_4_1_Universel_Candidate.py'
OUT = HERE / 'TLog_V3_4_2_Universel_Candidate.py'
BASE_SHA = '38fe9c94a17772270d29a05120bf5115a256ea5e98e2983203de7940bb443ba2'
def main():
    raw = PARENT.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == BASE_SHA
    s = raw.decode('utf-8')
    def replace(old,new):
        nonlocal s
        assert s.count(old)==1, old
        s=s.replace(old,new)
    # New schema on the same primary H8 route; reuse S57 and H8.
    replace('TLog V3.4.1-candidate-s94 —','TLog V3.4.2-candidate-s95 —')
    replace('Aucun résultat de campagne ni modèle universel de nul incorporé.',
            'S95 : schema tlog-h8-multiflux-v1 sur --h8, roles declares, support conjoint exact,\n'
            '29 champs par role, profils signes et correction de Holm conjointe.\n'
            'Aucun résultat de campagne ni modèle universel de nul incorporé.')
    replace('VERSION = "3.4.1-candidate-s94"',
            'VERSION = "3.4.2-candidate-s95"\nS95_PARENT_SHA256 = "'+BASE_SHA+'"')
    replace('def h8_analyze(request):', (HERE/'multiflux_impl.txt').read_text()+'def h8_analyze(request):')
    replace('    required = {"schema", "values", "axis", "axis_kind", "axis_unit", "value_unit",',
            '    if isinstance(request, dict) and request.get("schema") == "tlog-h8-multiflux-v1":\n'
            '        return h8_multiflux_analyze(request)\n'
            '    required = {"schema", "values", "axis", "axis_kind", "axis_unit", "value_unit",')
    replace('help="strict JSON tlog-h8-v1, optional scale_contract tlog-h8-scale-v1; see --help-all and guide"',
            'help="strict JSON tlog-h8-v1 or tlog-h8-multiflux-v1; optional scale_contract tlog-h8-scale-v1; see --help-all and guide"')
    replace('# === END TLOG 03A H8_ANALYSE_PRINCIPALE ===',
            (HERE/'multiflux_selftest.txt').read_text()+'\n# === END TLOG 03A H8_ANALYSE_PRINCIPALE ===')
    replace('"distribution": "universal_h8_S94_candidate",','"distribution": "universal_h8_S95_candidate",')
    replace('"parent_sha256": S94_PARENT_SHA256,',
            '"parent_sha256": S95_PARENT_SHA256,\n        "s94_previous_parent_sha256": S94_PARENT_SHA256,')
    replace('            "optional_scale_contract": {',
            '            "optional_multiflux_contract": {\n'
            '                "schema": "tlog-h8-multiflux-v1",\n'
            '                "scope": "exact declared common prefix, explicit axis/target/control/flux roles, H8 role reports and signed scale profiles",\n'
            '                "no_automatic_dimension_or_reference": True,\n'
            '                "C7": "role nulls, joint multiplicity, no calibrated pair-profile test",\n'
            '                "C8": "declared numerical support only",\n'
            '            },\n'
            '            "optional_scale_contract": {')
    replace('                "S94 option scale_contract (tlog-h8-scale-v1) : cutoff explicite, fenêtres imbriquées à fin commune; b, Q et référence externes, cumul et signes.\\n"',
            '                "S94 option scale_contract (tlog-h8-scale-v1) : cutoff explicite, fenêtres imbriquées à fin commune; b, Q et référence externes, cumul et signes.\\n"\n'
            '                "S95 schema tlog-h8-multiflux-v1 : support conjoint exact, roles explicites, 29 champs par role, profils signes sans moyenne; aucune causalite.\\n"')
    replace("    'S94_declared_scale_contract': _h8_scale_selftest,",
            "    'S94_declared_scale_contract': _h8_scale_selftest,\n    'S95_joint_h8_contract': _h8_multiflux_selftest,")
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
