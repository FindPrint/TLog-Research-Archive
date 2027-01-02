#!/usr/bin/env python3
"""Rebuild single-file V3.6.1 from exact sealed V3.6.0 parent."""
import argparse,hashlib,re
from pathlib import Path
H=Path(__file__).resolve().parent
PARENT=H.parents[1]/'s117/E/TLog_V3_6_0_Universel_Candidate.py'
SHA='4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a'
VERSION='3.6.1-candidate-s120-conditional-inverse-certificates'
NAME='TLog_V3_6_1_Universel_Candidate.py'

def build(parent,out):
    b=parent.read_bytes()
    if hashlib.sha256(b).hexdigest()!=SHA:raise ValueError('parent hash mismatch')
    text=b.decode('utf8')
    def rep(old,new):
        nonlocal text
        if text.count(old)!=1:raise ValueError('ambiguous patch anchor '+repr(old[:120])+': '+str(text.count(old)))
        text=text.replace(old,new,1)
    rep('TLog V3.6.0-candidate-s117-finite-inverse-catalog','TLog V'+VERSION)
    rep('diagnostique opt-in ; aucune moyenne, prior, classe ou causalité inférée.\n',
        'diagnostique opt-in ; aucune moyenne, prior, classe ou causalité inférée.\n'
        'S120 : contrat optionnel certificate_contract sur cette même route ;\n'
        'projection de bornes finies L/U par question, témoignage robuste exact,\n'
        'enveloppe Fast extérieure déclarée, aucune exclusion par le MC.\n'
        'La faisabilité cartésienne conjointe doit être déclarée explicitement ;\n'
        'les certificats restent logiques, conditionnels, non physiques.\n')
    rep('VERSION = "3.6.0-candidate-s117-finite-inverse-catalog"',
        f'VERSION = "{VERSION}"\nS120_PARENT_SHA256 = "{SHA}"')
    rep('"distribution": "universal_h8_S117_finite_inverse_catalog_candidate",','"distribution": "universal_h8_S120_conditional_inverse_certificates_candidate",')
    rep('"parent_sha256": S117_PARENT_SHA256,','"parent_sha256": S120_PARENT_SHA256,\n        "s117_previous_parent_sha256": S117_PARENT_SHA256,')
    # Single integrated catalogue section, no additional engine or wrapper.
    a=text.index('def _s117_packet(');z=text.index('\n\ndef _s117_overlap',a)
    text=text[:a]+(H/'packet_s120.py').read_text().rstrip()+text[z:]
    rep('def _s117_questions(rows, compatible, questions, unresolved):',
        (H/'certificate_s120.py').read_text().rstrip()+'\n\n\ndef _s117_questions(rows, compatible, questions, unresolved, *, fully=None, certificate=None):')
    rep('''        result[question] = {"status": status, "labels": sorted(grouped),
                            "label_members": dict(sorted(grouped.items())),
                            "physical_certification": False}
    return result''',
        '''        result[question] = {"status": status, "labels": sorted(grouped),
                            "label_members": dict(sorted(grouped.items())),
                            "physical_certification": False}
        if certificate is not None:
            lower = {rows[hid]["labels"][question] for hid in fully}
            result[question]["conditional_certificate"] = _s120_project_certificate(
                lower, set(grouped), bool(fully), certificate["blocking_declarations"])
    return result''')
    rep('''    _h8_keys(request, {"schema", "cutoff_exclusive", "catalog", "questions",
                      "coordinates", "observations", "views"},
             {"mc", "acquisition_candidates"}, "finite inverse")''',
        '''    _h8_keys(request, {"schema", "cutoff_exclusive", "catalog", "questions",
                      "coordinates", "observations", "views"},
             {"mc", "acquisition_candidates", "certificate_contract"}, "finite inverse")''')
    rep('''    frozen = _s117_bool(cat["frozen_before_observation_declared"], "catalog frozen declaration")
    if available_at > cutoff:''',
        '''    frozen = _s117_bool(cat["frozen_before_observation_declared"], "catalog frozen declaration")
    certificate = (_s120_certificate_contract(request["certificate_contract"], frozen)
                   if "certificate_contract" in request else None)
    if available_at > cutoff:''')
    rep('''    if n * len(views) * len(questions) > 262144:
        raise ValueError("inverse question projection output budget exceeded")''',
        '''    if n * len(views) * len(questions) > 262144:
        raise ValueError("inverse question projection output budget exceeded")
    if certificate is not None and n * len(views) * len(questions) > 131072:
        raise ValueError("inverse certificate projection output budget exceeded")''')
    rep('''        predictions[hid] = {cid: _s117_packet(pred[cid], coordinates[cid]["kind"],
                                               observed=False, cutoff=cutoff)
                            for cid in sorted(pred)}''',
        '''        predictions[hid] = {cid: _s117_packet(pred[cid], coordinates[cid]["kind"],
                                               observed=False, cutoff=cutoff,
                                               certified=certificate is not None)
                            for cid in sorted(pred)}''')
    rep('''            else:
                matrix[hid][cid] = ("OVERLAP" if _s117_overlap(observed,p[1],c["kind"])
                                    else "DISJOINT")

    mc = None''',
        '''            elif certificate is not None:
                matrix[hid][cid] = _s120_coordinate_evidence(
                    observed, p, c["kind"], certificate["declarations"])
            else:
                matrix[hid][cid] = ("OVERLAP" if _s117_overlap(observed,p[1],c["kind"])
                                    else "DISJOINT")

    mc = None''')
    rep('''    for vid, view in views.items():
        coords = view["included_coordinates"]
        records = []''',
        '''    if certificate is not None:
        out["scope"] = "CONDITIONAL_LOWER_UPPER_COMPATIBILITY_IN_DECLARED_FINITE_CATALOG"
        out["certificate_contract"] = certificate
        out["candidate_meta_roles"].update(
            C8_candidate_certificate="CONDITIONAL_LOWER_UPPER_PROJECTION_ONLY",
            C9_candidate_certificate="DECLARED_BOUNDS_FIDELITY_AND_JOINT_FEASIBILITY_NOT_VERIFIED",
            C10_candidate_certificate="DECLARED_PAIRWISE_SEPARATION_NO_ACQUISITION_OR_COST_OPTIMIZATION")
        if mc is not None:
            mc["certificate_uses_mc"] = False
            mc["exact_catalog_enumerated_meaning"] = "ALL_IDENTITIES_CHECKED_FOR_DECLARED_UPPER_BOUND_NOT_ALL_ROBUST_REFINED"
    for vid, view in views.items():
        coords = view["included_coordinates"]
        records = []''')
    rep('''            records.append({"id": hid, "status": state, "disjoint_coordinates": excluded,
                            "unresolved_coordinates": [
                                {"id": cid, "reason": status[cid]} for cid in missing],
                            "overlap_count": sum(status[cid] == "OVERLAP" for cid in coords)})''',
        '''            record = {"id": hid, "status": state, "disjoint_coordinates": excluded,
                      "unresolved_coordinates": [
                          {"id": cid, "reason": status[cid]} for cid in missing],
                      "overlap_count": sum(status[cid] == "OVERLAP" for cid in coords)}
            if certificate is not None:
                record["outer_disjoint_coordinates"] = [
                    cid for cid in excluded
                    if predictions[hid][cid][0]["fidelity"] == "fast_outer_envelope"]
                record["robust_disjoint_coordinates"] = [
                    cid for cid in excluded
                    if predictions[hid][cid][0]["fidelity"] == "robust_exact"]
            records.append(record)''')
    rep('''        for parent in view["extends"]:
            if not set(compatible) <= set(out["views"][parent]["not_excluded_ids"]):
                raise RuntimeError("cumulative compatibility invariant")
        if not compatible:''',
        '''        for parent in view["extends"]:
            if not set(compatible) <= set(out["views"][parent]["not_excluded_ids"]):
                raise RuntimeError("cumulative compatibility invariant")
            if certificate is not None and not set(fully) <= set(out["views"][parent]["fully_tested_compatible_ids"]):
                raise RuntimeError("cumulative robust witness invariant")
        if not compatible:''')
    rep('''                             "questions": _s117_questions(rows, compatible, questions, unresolved),
                             "physical_qualification": "NOT_ESTABLISHED"}
        if mc is not None:''',
        '''                             "questions": _s117_questions(rows, compatible, questions, unresolved,
                                                           fully=fully, certificate=certificate),
                             "physical_qualification": "NOT_ESTABLISHED"}
        if certificate is not None:
            out["views"][vid]["finite_set_certificate"] = {
                "lower_witness_ids_field": "fully_tested_compatible_ids",
                "upper_non_excluded_ids_field": "not_excluded_ids",
                "lower_count": len(fully), "upper_count": len(compatible),
                "all_retained_robustly_tested": not unresolved,
                "inclusion_under_declared_guarantees": not certificate["blocking_declarations"],
                "physical_qualification": "NOT_ESTABLISHED"}
        if mc is not None:''')
    rep('''                "computational_scope": "SUBSET_DIAGNOSTIC_NOT_PROBABILITY",
            }
    if acquisition:''',
        '''                "computational_scope": "SUBSET_DIAGNOSTIC_NOT_PROBABILITY",
            }
            if certificate is not None:
                sample = set(mc["sampled_catalog_ids"])
                lower = set(fully)
                mcv = mc["views"][vid]
                mcv["exact_not_excluded_ids_scope"] = "U_UPPER_NOT_NECESSARILY_EXACT_E"
                mcv["lower_robust_witness_count"] = len(lower)
                mcv["sample_lower_robust_witness_ids"] = sorted(lower & sample)
                mcv["missed_lower_robust_witness_ids"] = sorted(lower - sample)
                mcv["upper_not_excluded_count"] = len(compatible)
                mcv["certificate_uses_mc"] = False
    if acquisition and certificate is not None and certificate["blocking_declarations"]:
        out["acquisition_diagnostic"] = {
            "status": "ABSTAIN_UNVALIDATED_DECLARATIONS",
            "scope": "NO_QUALIFIED_CERTIFICATE_ACQUISITION_COUNTS",
            "requested_coordinates": acquisition, "views": {},
            "conditional_bounds_retained": True, "action_taken": False}
    elif acquisition:''')
    rep('''                "action_taken": False,
            }
    return out


def finite_inverse_cli''',
        '''                "action_taken": False,
            }
        if certificate is not None:
            out["acquisition_diagnostic"].pop("exact_compatibility_retained", None)
            out["acquisition_diagnostic"]["conditional_bounds_retained"] = True
            out["acquisition_diagnostic"]["bound_scope"] = (
                "ROBUST_RECTANGLES_OR_DECLARED_OUTER_ENVELOPES_DISJOINT_ONLY")
            out["acquisition_diagnostic"]["independence_verified"] = False
    return out


def finite_inverse_cli''')
    rep('''        description="Opt-in finite rectangular catalog; exact conditional set compatibility, no posterior or regime certification",''',
        '''        description="Finite rectangular catalog, optional logical L/U certificates; no posterior, physical or causal certification",''')
    rep('''                rows.append((vid + " / " + q, preview, item["status"]))
        page("catalogue-inverse"''',
        '''                rows.append((vid + " / " + q, preview, item["status"]))
                if "conditional_certificate" in item:
                    logical = item["conditional_certificate"]
                    rows.append((vid + " / " + q + " · logique",
                                 f'L={len(logical["lower_labels"])} ; U={len(logical["upper_labels"])} ; '
                                 f'réponse={logical["answer"] if logical["answer"] is not None else "non établie"}',
                                 logical["status"]))
        page("catalogue-inverse"''')
    rep('''            "mc_diagnostic": "Seeded finite pseudo-random subset; exact enumeration never pruned",
            "limits":''',
        '''            "mc_diagnostic": "Seeded finite pseudo-random subset; exact enumeration never pruned",
            "optional_certificate_contract": {
                "schema": "tlog-finite-inverse-certificate-v1",
                "scope": "DECLARED_FINITE_RECTANGULAR_CATALOG_ONLY",
                "fidelity": ["robust_exact", "fast_outer_envelope", "unexamined"],
                "joint_cartesian_feasibility_declaration_required": True,
                "logical_certificates_only": True, "physical_or_causal_certification": False,
                "question_projection_slots": 131072,
                "monte_carlo_excludes_nothing": True},
            "limits":''')
    rep('''                "S117 : --inverse-catalog --input catalogue.json (tlog-finite-inverse-v1) ; ou H8 observability.inverse_catalog ; catalogue fini, vues déclarées, questions et contrôle MC descriptif.\\n"''',
        '''                "S117 : --inverse-catalog --input catalogue.json (tlog-finite-inverse-v1) ; ou H8 observability.inverse_catalog ; catalogue fini, vues déclarées, questions et contrôle MC descriptif.\\n"
                "S120 : certificate_contract optionnel (tlog-finite-inverse-certificate-v1), preuves conditionnelles L/U et fidélité explicite ; aucun témoin conjoint sans déclaration cartésienne conjointe.\\n"''')
    rep('# === END TLOG 03A H8_ANALYSE_PRINCIPALE ===',(H/'selftest_s120.py').read_text().rstrip()+'\n\n\n# === END TLOG 03A H8_ANALYSE_PRINCIPALE ===')
    rep("    'S117_finite_inverse_catalog': _s117_inverse_selftest,","    'S117_finite_inverse_catalog': _s117_inverse_selftest,\n    'S120_conditional_inverse_certificates': _s120_certificate_selftest,")
    for m in list(re.finditer(r'(?m)^# === BEGIN TLOG ([^\n]+) ===\n',text)):
        label=m[1];digest=hashlib.sha256(text[m.end():text.index(f'# === END TLOG {label} ===\n',m.end())].encode()).hexdigest()
        old=re.search(r"(?m)^    '"+re.escape(label)+r"': '([0-9a-f]{64})',",text)
        if old is None:raise ValueError("missing section "+label)
        text=text[:old.start(1)]+digest+text[old.end(1):]
    seal=re.search(r"(?m)^_TLOG_SOURCE_SEAL_SHA256 = '([0-9a-f]{64})'\n",text)
    canon=text[:seal.start(1)]+'0'*64+text[seal.end(1):]
    text=text[:seal.start(1)]+hashlib.sha256(canon.encode()).hexdigest()+text[seal.end(1):]
    compile(text,str(out),'exec')
    with out.open('xb') as f:f.write(text.encode('utf8'))
    print(out,len(text.encode()),hashlib.sha256(text.encode()).hexdigest())
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--parent',type=Path,default=PARENT);p.add_argument('--output',type=Path,default=H/NAME);a=p.parse_args();build(a.parent,a.output)
