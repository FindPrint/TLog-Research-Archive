#!/bin/sh
set -eu
CORE="$1"
python public/generate.py private/raw_replay.npz
cmp private/raw.npz private/raw_replay.npz
python public/measure.py "$CORE" private/raw_replay.npz private/measurements_replay.json private/measurement_summary_replay.json --workers 2
cmp private/measurements.json private/measurements_replay.json
cmp public/measurement_summary.json private/measurement_summary_replay.json
python public/analyze.py private/measurements_replay.json private/results_replay.json --workers 2
cmp public/results.json private/results_replay.json
python public/audit.py "$CORE" private/raw_replay.npz private/measurements_replay.json private/measurement_summary_replay.json private/results_replay.json private/audit_replay.json private/field_responses_replay.json
cmp public/audit.json private/audit_replay.json
cmp private/field_responses.json private/field_responses_replay.json
python public/summarize.py private/field_responses_replay.json private/field_summary_replay.json
cmp public/field_summary.json private/field_summary_replay.json
python public/exploratory_dx.py private/raw_replay.npz private/exploratory_dx_replay.json
cmp public/exploratory_dx.json private/exploratory_dx_replay.json
python public/diagnostic_signal.py private/raw_replay.npz private/diagnostic_signal_replay.json
cmp public/diagnostic_signal.json private/diagnostic_signal_replay.json
