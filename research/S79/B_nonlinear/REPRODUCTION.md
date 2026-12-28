# S79-B — Rejouer sans écraser les originaux

Dependencies: Python 3, NumPy, SciPy and the exact monolith V3.2.5; no external data.
Download the published standalone monolith from
https://raw.githubusercontent.com/FindPrint/TLog-Research-Archive/e20e1e182c28632ada540baddf0e2bb9239ef974/TLog_V3_2_5_Universel_Candidate.py
and place it as monolith.py here. Its SHA-256 is e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc.
The evidence archive does not duplicate or modify the monolith.

- Verify all distributed members: sha256sum -c MANIFEST.sha256
- Verify actual frozen inputs: sha256sum -c FROZEN.sha256 (requires monolith.py)
- PRE_DEV.sha256 identifies the original R0 s79b.py, retained in s79b_R0_predev.py. The original protocol has not changed. R0a changes only LB guard and registry order before HELD; see PREHELD_CLARIFICATION.md.
- OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit_s79b.py --dev-only
- OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit_s79b.py
- OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python s79b.py replay
The replay recomputes summary and all predictions with frozen fits and regenerates six held witness groups. Audit rechecks all frozen fits/CAL and held predictions, labels, metrics and gates. No need to create new HELD data or modify any frozen originals.
For full new regeneration, copy protocol/code and monolith into a new directory, run dev then verify actual fit/DEV/CAL digests against the historical FROZEN.sha256. Historical private readback cannot be reproduced from local files alone. A new held run is separate from the historical record and requires explicit GO.
