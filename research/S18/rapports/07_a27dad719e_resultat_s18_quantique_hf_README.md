---
language:
- en
license: cc-by-4.0
pretty_name: 'FrontierAI4S Quantum Error Correction: Sycamore development data and verifier inputs'
size_categories:
- 1M<n<10M
task_categories:
- tabular-classification
tags:
- quantum-error-correction
- surface-code
- sycamore
- alphaqubit
- frontierai4s
---

# FrontierAI4S Quantum Error Correction: Sycamore development data and verifier inputs

The FrontierAI4S Quantum Error Correction task trains a surface-code decoder to predict whether a logical observable flipped, using detection events from repeated stabilizer measurements. [Task on GitHub](https://github.com/openssi-dev/FrontierAI4S/tree/main/tasks/surface-code-decoding)

This repository holds labeled training and validation data and unlabeled test inputs from hard-readout experiments on Google's Sycamore quantum processor.

## Contents

| File | Contents |
| --- | --- |
| `development.tar.gz` (77.4 MB) | Extracts to `development/` with 2,584,400 labeled training shots, 665,600 labeled validation shots, ideal circuits and detector error models for simulation. The `reference/` directory contains validation predictions and metrics, an aggregate test score, and a submission template without trained weights. |
| `verifier-inputs.tar.gz` (64.8 MB) | Extracts to `verifier/` with 3,250,000 test shots containing opaque shot IDs and detection events, plus ideal circuits. Test labels are held out for the grader. |
| [release-manifest.json](release-manifest.json) | Compressed and expanded archive sizes and SHA-256 checksums. |
| [NOTICE.md](NOTICE.md) | Source attribution and license notices. |
| `README.md` | This dataset card. |
| `.gitattributes` | Git file handling settings. |

The data cover 130 conditions across four distance-3 patches, one distance-5 patch, X and Z bases, and odd round counts from 1 to 25. Within each condition, training uses the first 19,880 even-numbered source rows, validation uses the last 5,120 even-numbered rows, and test uses all 25,000 odd-numbered rows, with zero-based indexing.

Each condition's NumPy `.npz` file contains `sample_ids` (`uint64`) and `detectors` (bit-packed `uint8`, little-endian bit order). Training and validation files also contain `labels` (`uint8`) for logical observable flips. Each split's `manifest.json` lists conditions, file paths, shot counts and hashes. The published detector error models were fitted to training and validation detection events only, without logical labels.

## Use

Run this command from the FrontierAI4S repository root.

```bash
runner/prepare.sh surface-code-decoding DIR
```

The runner downloads the two public archives at revision `5854e88feabf953882d6eb7f7839f2be881756b6`, checks their sizes and SHA-256 hashes, and verifies every extracted file against the archive's `inventory.json`. For full benchmark preparation, set `HF_TOKEN` to a Hugging Face token authorized to read the private grader archive. To fetch the public development data alone, use the materializer with `--roles development`. [Materialization guide](https://github.com/openssi-dev/FrontierAI4S/blob/main/tasks/surface-code-decoding/environment/data/MATERIALIZE.md)

Use the training data to train decoders and the validation data for model selection. The verifier inputs and held-out test labels are for scoring only and must not be used for training or model selection. This also applies to the historical test shots available from the public upstream source.

## Sources and licenses

- The measurements, ideal circuits and detector error models come from Google Quantum AI's Sycamore surface-code memory experiments. The experimental data are licensed under Creative Commons Attribution 4.0 International. [Zenodo record 6804040](https://zenodo.org/records/6804040) · [CC BY 4.0 license](https://creativecommons.org/licenses/by/4.0/)
- The benchmark's AlphaQubit reference is an independently implemented and trained decoder based on the method described by Bausch et al. [AlphaQubit paper](https://www.nature.com/articles/s41586-024-08148-8)
- The task code uses PyMatching for matching comparisons and includes a secondary recurrent decoder from QRENND. Both are licensed under Apache 2.0. [PyMatching](https://github.com/oscarhiggott/PyMatching) · [PyMatching license](https://github.com/oscarhiggott/PyMatching/blob/master/LICENSE) · [QRENND](https://github.com/BorisVarbanov/qrennd) · [QRENND license in the task code](https://github.com/openssi-dev/FrontierAI4S/blob/main/tasks/surface-code-decoding/environment/baseline/alphaqubit/baselines/reference/LICENSE)

## Citation

- Google Quantum AI. “Suppressing quantum errors by scaling a surface code logical qubit.” *Nature* 614, 676–681 (2023). [Paper](https://www.nature.com/articles/s41586-022-05434-1) · [Dataset](https://zenodo.org/records/6804040)
- Bausch et al. “Learning high-accuracy error decoding for quantum processors.” *Nature* 635, 834–840 (2024). [Paper](https://www.nature.com/articles/s41586-024-08148-8)
- Varbanov et al. “Neural network decoder for near-term surface-code experiments.” *Physical Review Research* 7, 013029 (2025). [Paper](https://doi.org/10.1103/PhysRevResearch.7.013029)
- FrontierAI4S benchmark. [Leaderboard](https://openssi.dev/frontier-ai4s/)
