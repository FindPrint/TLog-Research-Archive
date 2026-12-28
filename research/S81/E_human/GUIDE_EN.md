# TLog — minimal English quick start (S81-E)

This guide concerns the audited single-file V3.2.6-candidate-s80. It is a measurement and exploration tool, not a confirmed physical law. Python 3.10+, NumPy and SciPy are required. Run `python TLog_V3_2_6_Universel_Candidate.py --verify`, `--doctor`, `--capabilities` and `--help-all`. Use `--selftest-unified` for software checks only. Generate synthetic fixtures with `python demo.py` in a new directory.

- For time series, declare the time column, timestep, unit and provenance; run `--input demo_series.csv --column x --axis-kind time --axis-column t --axis-unit s --expected-step 1 --clock-provenance simulation --qualify`.
- Use `--qualified-battery --input demo_series.csv --column x --order ordered_time --dt 1 --clock-provenance simulation --backend f3` for field-level measurement diagnostics.
- For unordered coordinate clouds use `--s80-f3-cloud --input demo_cloud.npy --columns x1,x2,x3 --order unordered`. No chronological interpretation; two descriptive estimators only.
- For aligned multiscale analysis use `--loupe --input demo_series.csv --columns x,y --split 64 --widths 32,48 --timestamp-column t --timestamp-unit s --null-family none`.
- For causal-prefix hygiene use `--prospective --input demo_prefix.json` (the exclusive cutoff counts source slots, not timestamps).
- For F3 use `--f3 demo_series.csv --targets x,y --fast --n-null 2 --json`: two surrogate draws are an interface demo, not a calibrated test.

Do not redirect stdout onto an input file. Native/F3 implementations are not equivalent; use field-level status, units and support. C1–C4 is the historical 29-field registry; H8 is a separate unvalidated research taxonomy. Keep reference 4 as a falsifiable hypothesis. Missing or non-estimable is not zero. A null rejection is neither a physical transition nor causal evidence. See GUIDE_FR.md for fuller explanations.
