# TLog V3.3.0 candidate — Quick start

One standalone Python file: TLog_V3_3_0_Universel_Candidate.py. Python 3.10+, NumPy and SciPy. No network access, automatic installation, repository or research payload needed at runtime. Technical candidate only, not scientific approval.

    python TLog_V3_3_0_Universel_Candidate.py --doctor
    python TLog_V3_3_0_Universel_Candidate.py --verify
    python TLog_V3_3_0_Universel_Candidate.py --help-all
    python TLog_V3_3_0_Universel_Candidate.py --selftest-unified

Existing native/F3 measurement routes remain unchanged. The two new options are independent and explicitly requested.

## Controlled trend decomposition

    python TLog_V3_3_0_Universel_Candidate.py --detrend --input example_detrend.json --output detrend_result.json

Or an explicit CSV with columns t,x:

    python TLog_V3_3_0_Universel_Candidate.py --detrend --input signal.csv --column x --axis-column t --axis-kind time --axis-unit s --value-unit V --order ordered --clock-provenance "declared clock" --method causal_rolling_affine --window 64 --min-support 16 --expected-step 1 --battery --output result.json

retrospective_affine uses a full contiguous series, never for forecasting; causal_rolling_affine and causal_prefix_affine fit strictly prior slots, never the current target or future slots. A missing row or invalid step resets history (no interpolation or gap compression). Define units and regular expected_step or gap_limit explicitly. Time requires clock provenance and expected_step. JSON numeric-axis strings allow precise decimal-origin subtraction for large timestamps.

The report preserves raw decoded float64, anchored fitted trend, residual, slot status, mask and exact fitting support. Optional 29-field battery analyses all three representations on the same single contiguous common input slice and keeps their field-specific internal supports and qualifications separate. Constants are not fake available dimensions. For several valid separated runs, the global battery is refused, not compressed. User-supplied null_series can replay the same transformation, with support comparison only, no automatic null generation or p-value. Detrending can erase a real ramp or step, and retrospective fitting uses future observations relative to prior rows. A descriptive pooled battery is not a prospective decision model.

## Conditional flow calibration

    python TLog_V3_3_0_Universel_Candidate.py --calibrate-flow --input example_flow_calibration.json --output flow_result.json

Requires the explicitly declared raw positive measured scalar coupling; never feed residues, normalized data, or a score reconstructed from TLog to this route. Declare physical length ratios b (dimensionless, starting at 1), interaction, coupling units/source, independent external D anchors and disjoint training/holdout identities. At least three known levels D and two groups per level are required. Caller declares c,dc,a bounds and numerical holdout limits in the JSON contract. The fitted scalar equation is du/dln b = c(dc − D)u − a u². Only TRAIN fits c,dc,a. Holdout gates measure forward and inverse accuracy, range, rank and conditioning; target inverses are refused when gates fail or outside the qualified range. Target geometry d is declared separately and never used to fit or invert the flow. No physical certification, automatic null calibration, error bar inference, universal reference, regime or auto-calibrated original TLog assignment is claimed. The provided example files are software fixtures only, not research data.

Both new CLI routes produce strict JSON and create a new output exclusively. They refuse to overwrite inputs, source, links/aliases or existing outputs. A filesystem without atomic hard-link support fails safely; stdout is still available. Existing routes retain historical behavior.

Sections 21 and 22 contain the two new named public interfaces. Section 23 is the sole static routing/self-test table, replacing scattered historical registration statements. Source integrity covers all sections and the entire file. Full details and the section-by-section architecture are in the French guide.
