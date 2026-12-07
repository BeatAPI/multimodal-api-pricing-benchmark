# Effective Cost and Reliability Audit of Multimodal Video and Image Generation APIs (2026): Cross-Platform Unit Pricing, Normalization, and Retry Overhead

**Eric Kang · BeatAPI · 7 December 2026**  
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24916393.svg)](https://doi.org/10.5281/zenodo.24916393)

Preprint v1.1. The reserved DOI will become active upon publication of the Zenodo record.

[Read the technical report](paper/effective-cost-audit-multimodal-apis-2026.pdf)

## Abstract

A procurement decision for a generative media API depends on the cost of delivering a usable asset under a specified workload. This audit reconciles 129 public rate records from 9 retail platforms across 9 named model variants and 47 workload strata. Video comparisons hold output duration at eight seconds and separate reference duration, resolution tier and published audio state. Each image comparison uses a single output. For Seedance 2.5 at 720p without reference video, the highest public estimate is 2.42 times the lowest. With eight seconds of reference, the ratio is 4.14 across a smaller set of platforms. BeatAPI catalogue examples were cross-checked against a dated public snapshot. A parameterised sensitivity audit applies technical loss, a failed-charge coefficient and creative retakes to these empirical prices. For 500 accepted clips, the baseline USD 781.65 becomes USD 998.78 with 10% technical loss, a half-charge coefficient and 10% creative retakes. These results describe published rates and conditional budgets. Platform reliability, media quality and production invoices require separate observations.

## Reproduce the tables

Run from the repository root with Python 3.9 or later. The audit uses the standard library and runs offline.

```sh
python3 scripts/reproduce_audit.py --verify
```

The program prints every observed stratum, the provider-specific rates and the full sensitivity grid. Verification compares displayed values in the paper source with values recalculated from the CSV and validates matched catalogue records against the preserved evidence extract. To rebuild the PDF from HTML, install Playwright and PyMuPDF, then use local Chrome, set CHROME_BIN or install Playwright Chromium.

```sh
python3 -m pip install playwright pymupdf
python3 -m playwright install chromium
python3 paper/build_paper.py
```

## Selected findings

| Fixture or scenario | Result |
| --- | --- |
| 720p Seedance 2.5, 8 s, zero reference | USD 1.563300–3.784000, median 1.848960, max/min 2.42 |
| Same output with 8 s reference | 5 observed stores, max/min 4.14 |
| 500 accepted clips, no losses | USD 781.65 |
| 500 clips at 10% technical loss, half-charge coefficient, 10% creative retakes | USD 998.78 |

The last two rows are model outputs. The repository contains no measured third-party failure or latency observations. See §4 for the distinction between a capacity-adjusted budget and a ledger-only expectation.

## Data and provenance

[Full price snapshot](data/pricing_snapshot_2026_12.csv) · [Matched public catalogue extract](data/beatapi_matched_specs.json) · [Paper HTML and field dictionary](paper/src/paper.html)

The source index retains its 2 December check dates. The 45 BeatAPI rows were cross-checked on 7 December against the public price catalogue. Each row preserves its original reference and price. The JSON extract includes the full input snapshot’s SHA-256 digest. Dated snapshots take precedence over later changes to live URLs. Sources [1–23] are listed in the report.

## Citation

```bibtex
@techreport{kang2026multimodal,
  author = {Kang, Eric},
  title = {Effective Cost and Reliability Audit of Multimodal Video and Image Generation APIs (2026): Cross-Platform Unit Pricing, Normalization, and Retry Overhead},
  institution = {BeatAPI},
  year = {2026},
  month = dec,
  type = {Technical report},
  number = {Version 1.1},
  doi = {10.5281/zenodo.24916393}
}
```

[Machine-readable citation](CITATION.cff) · [Licenses](LICENSE). The report and original compilation use CC BY 4.0. Original code uses MIT. Underlying source material retains its own terms.
