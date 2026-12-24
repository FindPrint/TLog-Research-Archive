# TLog / UNIVERSAL_LOG — research on dynamic information

[Français](README.md) · [Experiment index](experiments/README.md) · [Tool versions](docs/MONOLITHES.md) · [Changelog](CHANGELOG.md) · [Tool catalog](tools/README.md) · [Citation](CITATION.cff) · [Historical snapshots](docs/RELEASES.md) · [Data availability](DATA_AVAILABILITY.md) · [Sources and attribution](ATTRIBUTIONS.md)

Research project by TagPrint / FindPrint. Scientific status: **F25-S45 (24 December 2026)**. This documentation refactor does not constitute a new scientific experiment and does not change the theory, code or experimental results.

## Start here

| Purpose | File |
|---|---|
| Historical universal-tool reference | [V2.5.4 (.py)](TLog_V2_5_4_Pipeline_Universel.py) |
| Latest standalone technical candidate | [Universal V2.6.1 (.py)](TLog_V2_6_1_Candidate_Pipeline_Universel.py) |
| Latest exploratory third-way candidate | [Blackbox V7.1 (.py)](Tlog_Blackbox_V7_1_Candidate.py) |
| Theory | [Original](TLog_Theorie_Originale.txt) · [V2.4](TLog_Theorie_V24.txt) |
| Latest scientific report (French) | [S45](README_S45.md) |
| Cumulative notes (French) | [Public S45 notes](TLog_Recherche_Notes_Cumulatives_S45_Public.md) |
| Protocols, data, results and code | [Experiment index](experiments/README.md) · [CSV](experiments/INDEX.csv) |

Each standalone tool is one Python file, not a dependency-free program. Scientific experiments and replay scripts are kept separate from the tools. Historical versions remain in place.

## Quick start

From the repository root, using Python 3.11 or the original environment specified by a campaign:

```sh
python -m pip install numpy scipy
python TLog_V2_6_1_Candidate_Pipeline_Universel.py --verify
python TLog_V2_6_1_Candidate_Pipeline_Universel.py --doctor
python TLog_V2_6_1_Candidate_Pipeline_Universel.py --selftest-fast
python Tlog_Blackbox_V7_1_Candidate.py --selftest
```

This checks software contracts, not scientific validity. This minimal installation does not provide all of the packages and exact versions used by historical experiments. See the [reproduction guide](docs/REPRODUCTION.md).

## Scientific scope and current evidence

Historical formula: `T_log(n,d) = (d−4) ln(n)`. Four theoretical classes: saturation (C1), criticality (C2), divergence (C3), null/reference (C4). The 29 fields, F1/F2 paths, and exploratory Blackbox examine disagreements among observations and estimators against controls and null models.

The universality of the threshold 4 has not been established; the sign is determined by d−4 when n>1. At fixed n the expression adds no independent information to d. Different estimators may measure incommensurable quantities. Rejecting a null does not prove a physical transition or causality.

S45: none of the four primary conditional-C4 criteria passed. EMG external tests did not demonstrate a robust advantage. Higher-order relations produced local predictive gains but did not establish a new latent order, class or phase. Both candidate tools have tested numerical improvements and documented remaining limitations. Negative results are preserved. See [S45](README_S45.md).

## Access, replication and rights

The public repository is a curated research archive rather than the complete private backup. Data may need to be reacquired from their original producers. Individual human data cannot be treated as freely redistributable merely because the source is available online: verify producer terms, licenses, and re-identification risk. Original project content is under the [MIT license](LICENSE) within the explicit [license scope](LICENSE_SCOPE.md). Third-party rights and licenses continue to apply to their own material.

Results are exploratory, not peer-reviewed; no universal law, new physical phase, clinical diagnosis or therapy has been demonstrated. See the [supplemental synthetic evidence](evidence/README.md), [interpretation rules](docs/INTERPRETATION.md), [experiment index](experiments/README.md), and [reproduction guide](docs/REPRODUCTION.md).

For citation, use the repository URL, tool version, campaign, specific commit, and report; see [CITATION.cff](CITATION.cff). No project DOI is established here. Official historical documentation remains available in the [historical README and audit](docs/historique/README.md) and [immutable S45 commit](https://github.com/FindPrint/TLog-Research-Archive/tree/662cdcced6a635bccededb4d3aa6573d87df2c5d).
