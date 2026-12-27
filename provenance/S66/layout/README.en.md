> **Current standalone software candidate (S62): [TLog V3.2.4](TLog_V3_2_4_Universel_Candidate.py)**. The original V3.2.1 is preserved as a historical reference; its legacy engine is no longer embedded. Experiments remain separate. [S62 report (French)](README_S62.md) · [User guide (French)](GUIDE_V3_2_4_FR.md).

# TLog / UNIVERSAL_LOG — research on dynamic information

[Français](README.md) · [Experiment index](experiments/README.md) · [Tool versions](docs/MONOLITHES.md) · [Changelog](CHANGELOG.md) · [Tool catalog](tools/README.md) · [Citation](CITATION.cff) · [Historical snapshots](docs/RELEASES.md) · [Data availability](DATA_AVAILABILITY.md) · [Sources and attribution](ATTRIBUTIONS.md)

Research project by TagPrint / FindPrint. Scientific status: **F25-S62 (26 December 2026)**. S62 corrects original-slot Theiler support for F3 D2 and adds optional metrological qualification; all prior sources and theory remain preserved. No physics detector is validated.

## Start here

| Purpose | File |
|---|---|
| Historical universal-tool reference | [V2.5.4 (.py)](TLog_V2_5_4_Pipeline_Universel.py) |
| **Current standalone software candidate** | [V3.2.4-S62 (.py)](TLog_V3_2_4_Universel_Candidate.py) · [Guide](GUIDE_V3_2_4_FR.md) |
| Frozen research reference | [V3.1.0](TLog_V3_1_0_Universel_Candidate.py) |
| Historical parent candidates | [Universal V2.6.1](TLog_V2_6_1_Candidate_Pipeline_Universel.py) · [Blackbox V7.1](Tlog_Blackbox_V7_1_Candidate.py) |
| Theory | [Original](TLog_Theorie_Originale.txt) · [V2.4](TLog_Theorie_V24.txt) |
| Latest scientific report (French) | [S66](README_S66.md) |
| Cumulative notes (French) | [Public S66 notes](TLog_Recherche_Notes_Cumulatives_S66_Public.md) |
| Protocols, data, results and code | [Experiment index](experiments/README.md) · [CSV](experiments/INDEX.csv) |

The current standalone tool is a single Python file requiring NumPy and SciPy, not a dependency-free program. Scientific experiments and replay scripts are kept separate from the tools. Historical versions remain in place.

## Quick start

From the repository root, using Python 3.11 or the original environment specified by a campaign:

```sh
python -m pip install numpy scipy
python TLog_V3_2_4_Universel_Candidate.py --verify
python TLog_V3_2_4_Universel_Candidate.py --doctor
python TLog_V3_2_4_Universel_Candidate.py --selftest-unified
python TLog_V3_2_4_Universel_Candidate.py --help-all
```

This checks software contracts, not scientific validity. This minimal installation does not provide all of the packages and exact versions used by historical experiments. See the [reproduction guide](docs/REPRODUCTION.md).

## Scientific scope and current evidence

S47: a numerical Levina–Bickel guard, 95/95 integrated tests, non-adopted multiple-change segmentation and conditional scans. Native C4 witnesses improve two simple models on SIMUL, but the conditional mechanism is not confirmed. No claim of physical regimes. See [S47](README_S47.md).

S46 corrects targeted numerical issues in the two PCA definitions and protects input paths. Contextual associations may be created or removed by conditioning. No general adoption of higher-order contradictions, oscillatory nulls or C4 predictive value is established. The independent inertial experiment uses average walking speed, not cadence. See [S46 report](README_S46.md).

Historical formula: `T_log(n,d) = (d−4) ln(n)`. Four theoretical classes: saturation (C1), criticality (C2), divergence (C3), null/reference (C4). The 29 fields, F1/F2 paths, and exploratory Blackbox examine disagreements among observations and estimators against controls and null models.

The universality of the threshold 4 has not been established; the sign is determined by d−4 when n>1. At fixed n the expression adds no independent information to d. Different estimators may measure incommensurable quantities. Rejecting a null does not prove a physical transition or causality.

S45: none of the four primary conditional-C4 criteria passed. EMG external tests did not demonstrate a robust advantage. Higher-order relations produced local predictive gains but did not establish a new latent order, class or phase. Both candidate tools have tested numerical improvements and documented remaining limitations. Negative results are preserved. See [S45](README_S45.md).

## Access, replication and rights

The public repository is a curated research archive rather than the complete private backup. Data may need to be reacquired from their original producers. Individual human data cannot be treated as freely redistributable merely because the source is available online: verify producer terms, licenses, and re-identification risk. Original project content is under the [MIT license](LICENSE) within the explicit [license scope](LICENSE_SCOPE.md). Third-party rights and licenses continue to apply to their own material.

Results are exploratory, not peer-reviewed; no universal law, new physical phase, clinical diagnosis or therapy has been demonstrated. See the [supplemental synthetic evidence](evidence/README.md), [interpretation rules](docs/INTERPRETATION.md), [experiment index](experiments/README.md), and [reproduction guide](docs/REPRODUCTION.md).

For citation, use the repository URL, tool version, campaign, specific commit, and report; see [CITATION.cff](CITATION.cff). No project DOI is established here. Official historical documentation remains available in the [historical README and audit](docs/historique/README.md) and [immutable S45 commit](https://github.com/FindPrint/TLog-Research-Archive/tree/662cdcced6a635bccededb4d3aa6573d87df2c5d).

**S48:** V3.0.1 is unchanged. [Research report (French)](README_S48.md). Context-conditioned associations pass a constructed IID benchmark, not a causal or universal-regime test. C4 and multiple-change segmentation are not adopted. Strict historical CI remains intact; numerical portability is separately documented.

**S49:** V3.0.1 unchanged. [Research report (French)](README_S49.md): dynamic contextual associations, identifiability and qualified external tests. No universal null or physical-regime validation.

**S50:** [research report (French)](README_S50.md). V3.0.1 unchanged. Exploratory HARTH reanalysis separated from independent validation; representation, reliability and complementary measurement tested separately.


**S51:** native InformationD1 support metadata only; 101/101 software checks, no universal T_log detector or new physical regime validated. [Report (French)](README_S51.md).

**S52:** [research report (French)](README_S52.md). Measurement qualification and contrast geometry, equal-cost acquisition, independently audited Ising, context and multiple changes, and a new real-data study. No general scientific adoption; three quantum gap references fail independent audit and the failure is retained. Monoliths unchanged.

**S53:** [research report (French)](README_S53.md). Metrology, log-factor falsification, independently certified Ising reference, acquisition, context, multiple changes and portability. No general adoption. Strict S45 workflow unchanged.

**S54:** [Scientific report (French)](README_S54.md). Prospective C4 specificity failed; local WISDM improvement and exploratory MaxLyapunov F3 witness. No universal admission. AMD still not qualified; historical workflow retained.

**S55-R1:** exact standalone candidate and AMD evidence, research artifacts reconstructed and audited after a cloud reset. [French scientific report](README_S55.md). No physical detector adopted. HAPT had already been used historically; MotionSense supports a local scale-dependent proxy, not universal chaos.

**S56:** [French report](README_S56.md). V3.2.0 was the standalone candidate, V3.1.0 is frozen. Fresh 107/107 software tests. Local neighbor growth can disagree with a known tangent exponent; no universal physical detector is adopted. Complementary measurement, reserved tests and failures are documented separately.

**S57:** [report (French)](README_S57.md), 134/134 software tests, 5,220/5,220 exact regression fields. V3.2.1 is the standalone software candidate; V3.2.0 is its historical parent and V3.1.0 the frozen research reference. No new physics detector is adopted. See the report for portability limits.

**S58:** [report (French)](README_S58.md). Fixed complementary acquisition improved simple baselines at equal acquisition cost; no specific TLog advantage or new regime was confirmed. Incident and negative results are preserved. V3.2.1 and theory remain frozen.

**S59:** [report (French)](README_S59.md). Conditional canonical link to the quartic coupling, fractal dimension metrology, and limits of the reference 4; no new physical regime. V3.2.1 and theory remain frozen.

**S60:** [report (French)](README_S60.md). Modern V3.2.2 software refactor, scientific banks and isolated numerical candidates; no physical detector adopted.

**S61:** [report (French)](README_S61.md). Stable numerical separation, explicit prospective contract, independent audit and scientific tests; no physical detector adopted.

**S62:** [report (French)](README_S62.md). F3 D2 original-slot correction, opt-in qualified separation, 158/158 self-tests; independent studies, no physics adoption.


**S63-P:** [multi-horizon exploratory pilot (French)](README_S63_PILOT.md); candidate V3.2.4 unchanged; no scientific adoption.


**S64:** [multihorizon tomography (French)](README_S64.md); six studies, V3.2.4 unchanged, separate research prototype, no scientific adoption. [Reconstruct A](RESTORE_S64_A.md).


**S65:** [complementary acquisition and hydraulic propagation (French)](README_S65.md). V3.2.4 unchanged, separate research.


**S66 :** [Géométrie, observation, dynamique](README_S66.md). V3.2.4 inchangée; expériences séparées.
