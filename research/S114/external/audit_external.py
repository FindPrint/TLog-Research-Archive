"""S114 external source qualification; metadata-only deterministic audit.

Input: private directory of metadata responses (not distributed).
No target or measurement arrays are parsed.
Run from public directory: python audit_external.py ../private > qualification_external.json
"""
import sys
import json
import hashlib
from pathlib import Path

p = Path(sys.argv[1] if len(sys.argv) > 1 else "../private")
checks = 0

def check(condition):
    global checks
    checks += 1
    assert condition

def digest(path):
    b = path.read_bytes()
    return {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}

def data_cite(name, expected_doi):
    f = p / name
    q = json.loads(f.read_bytes())["data"]["attributes"]
    check(q["doi"].lower() == expected_doi.lower())
    check(any(x.get("rightsIdentifier") == "cc-by-4.0" for x in q["rightsList"]))
    return {"doi": q["doi"], "title": q["titles"][0]["title"],
            "url": q["url"], "publisher": q["publisher"],
            "license": "CC-BY-4.0", "metadata": digest(f)}

def mendeley(name, expected_doi):
    f = p / name
    s = f.read_text()
    marker = "window.INITIAL_STATE = "
    q = json.JSONDecoder().raw_decode(s.split(marker, 1)[1])[0]["dataset"]["snapshot"]
    check(q["doi"].lower() == expected_doi.lower())
    check(q["licence"]["short_name"] == "CC BY 4.0")
    check(not q["is_confidential"])
    return {"doi": q["doi"], "version": q["version"], "title": q["name"],
            "license": q["licence"]["short_name"], "metadata": digest(f)}

mu = data_cite("3HDP-GF23.json", "10.48764/3HDP-GF23")
han = mendeley("hannover.html", "10.17632/zpxs87bjt8.1")
nona_dc = data_cite("nonastreda_datacite.json", "10.17632/m892d2wtzh.1")
nona_men = mendeley("nonastreda_mendeley.html", "10.17632/m892d2wtzh.1")
tree_file = p / "nona_hf_raw_tree.json"
tree = json.loads(tree_file.read_bytes())
signal = [x for x in tree if x["path"] == "raw/forces_xyz_raw.mat"][0]
check(signal["size"] == 269959519 == signal["lfs"]["size"])
check(signal["lfs"]["oid"] == "5e79551df62f31d99f7b8ccd6219cefc802de88c1c894def3506b74a533b4c2d")
check(signal["type"] == "file")
code_tree = json.loads((p / "nona_girape_tree.json").read_bytes())
spectrogram_script = [x for x in code_tree if x.get("name") == "spectrograms_outof_mat.ipynb"][0]
check(spectrogram_script["sha"] == "ac4a6b2f6b0b05b54251d9171ff0b76decdb8681")
check(spectrogram_script["size"] == 170426)

status = {
 "mu_http.txt": "MU 503",
 "han_http.txt": "HA 200",
 "han_datacite_http.txt": "HA_DC 000",
 "han_v3_http.txt": "HA_v3 000",
 "han_files_http.txt": "HA_files 000",
 "han_folders_http.txt": "HA_folders 000",
 "han_v3_datacite_http.txt": "HA_v3_DC 000",
 "nona_hf_http.txt": "NONA_HF 200",
 "nona_hf_raw_http.txt": "NONA_HF_RAW 200",
 "nona_datacite_http.txt": "NONA_DC 200",
 "nona_mendeley_http.txt": "NONA_MENDELEY 200",
 "nona_mendeley_files_http.txt": "NONA_FILES 000",
 "nona_girape_http.txt": "NONA_CODE 200",
 "nona_prefix_http.txt": "NONA_PREFIX 000",
 "nona_script_http.txt": "NONA_SCRIPT 000",
 "nona_blob_http.txt": "NONA_BLOB 000",
}
request_audit = {}
for name, prefix in status.items():
    text = (p / name).read_text()
    check(any(x.startswith(prefix) for x in text.splitlines()))
    # Sanitized lines have no temporary signed URLs or provider cookies.
    line = next(x for x in text.splitlines() if x.startswith(prefix))
    _, code, size = line.split()[:3]
    request_audit[name] = {"http_status": int(code) or None,
                           "download_bytes": int(size),
                           "timeout": int(code) == 0}
    if int(code) == 0:
        check(int(size) == 0)
# Files carrying raw sample-level labels or signals were deliberately not fetched.
check(not any((p / n).exists() for n in ("labels.csv", "labels_reg.csv", "forces_xyz_raw.mat", "nona_raw_prefix.bin")))
check(not (p / "han_root_files.json").exists())
result = {
 "schema": "tlog-s114-external-qualification-v1",
 "qualification_mode": "metadata_only",
 "nominal_source_count": 3,
 "actual_measurement_bytes_read": 0,
 "actual_numeric_targets_read_from_reserve": 0,
 "actual_signal_shapes_verified": 0,
 "score_count": 0,
 "qualification": "NO_GO_STRICT_TRANSFER_AND_MATCHED_TARGET_EXTERNAL_REPLICATION",
 "reasons": ["source_and_target_contract_mismatch", "missing_confirmed_direct_measurement_pair_mapping", "raw_data_inaccessible_or_unqualified"],
 "requests": request_audit,
 "sources": {
   "mondragon": {
     "article": "https://doi.org/10.1038/s41597-025-05168-5",
     "dataset": mu, "repository": "https://ebiltegia.mondragon.edu/xmlui/handle/20.500.11984/6926",
     "repository_error_document": digest(p / "eBiltegia.html"),
     "nominal_group": "whole_insert", "nominal_independent_groups": 9,
     "archive_sizes_provider_display": {"full": "4.122Gb", "sample": "376.7Mb"},
     "subset_experiment_range": [13, 20],
     "external_channels_nominal_hz": {"force": 50000, "vibration": 50000, "acoustic_emission": 1000000},
     "cnc_nominal_hz": 250,
     "strict_target": "NO_GO: pre-experiment VB, intervening unobserved roughing cuts",
     "strict_sensor_schema": "NO_GO",
     "possible_future": "Predeclare contemporaneous wear regression and whole-insert split; no scores in S114"
   },
   "hannover": {
     "article": "https://doi.org/10.1016/j.dib.2023.109574",
     "dataset_metadata_v1": han,
     "current_catalogue_version": 3, "current_catalogue_doi": "10.17632/zpxs87bjt8.3",
     "institutional_catalogue": "https://research.uni-hannover.de/en/datasets/multivariate-time-series-data-of-milling-processes-with-varying-t/",
     "nominal_files": 6418, "nominal_tools": 9, "nominal_machines": 3,
     "nominal_group": "whole_tool; machine-level transfer has 3 groups",
     "nominal_hz": {"force_sensor": 25000, "cnc": 500},
     "direct_measurement_uncertainty_um_documented": 5,
     "measurement_cadence": "1-2 complete material layers; others interpolated in cumulative contact time",
     "runs_renumbered_after_drops": True,
     "known_limitations": ["M2 T4-T6 force_axis and torque_spindle aliasing", "T7-T8 coordinate mismatch", "T8 early runs missing", "cross-instrument timing not inferable"],
     "strict_target": "NO_GO: interpolation uses later inspections; no direct-marker and consecutive-cut mapping proved",
     "strict_sensor_schema": "NO_GO",
     "possible_future": "If source direct-inspection anchors and times documented, forecast next inspection with grouped machine-held-out; do not use interpolated labels"
   },
   "nonastreda": {
     "article": "https://doi.org/10.1016/j.dib.2025.111905",
     "datacite": nona_dc, "mendeley": nona_men,
     "author_mirror": "https://huggingface.co/datasets/hubtru/nonastreda",
     "mirror_revision": "f39eea04464926cb19e28150b5fb7bb534bd3ce9",
     "mirror_filetree_metadata": digest(tree_file),
     "mirror_signal_path": signal["path"], "mirror_signal_declared_bytes": signal["size"],
     "mirror_signal_declared_sha256": signal["lfs"]["oid"], "mirror_signal_downloaded_bytes": 0,
     "declared_sha_not_verified_against_actual_data": True,
     "author_code_tree_metadata": digest(p / "nona_girape_tree.json"),
     "author_spectrogram_script_declared_git_blob_sha1": spectrogram_script["sha"],
     "nominal_tools": 10, "nominal_blade_image_records": 512,
     "nominal_group": "whole_tool; not image or blade",
     "force_nominal_hz": 1000,
     "microscope_expanded_uncertainty_um_documented": 2,
     "strict_target": "NO_GO pending chronology/force-pass/blade alignment; after-pass microscope promising, force-derived phase label circular",
     "strict_sensor_schema": "NO_GO",
     "possible_future": "Predeclare new force-only wear-state or next-pass study if sample-alignment validated; reserve tools before labels"
   }
 },
 "external_reserve_consumed": False,
 "monolith_changed": False,
 "checks": checks,
}
print(json.dumps(result, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False))
