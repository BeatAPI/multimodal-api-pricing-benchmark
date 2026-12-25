# Price Dispersion and Retry-Adjusted Unit Economics of Multimodal Generative Media APIs (2026): Cross-Platform Normalization and Sensitivity Modeling

**Eric Kang · BeatAPI · ORCID: [0009-0002-6144-6893](https://orcid.org/0009-0002-6144-6893) · 25 December 2026**  
[![Concept DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24916392.svg)](https://doi.org/10.5281/zenodo.24916392)

Preprint v1.4 (`v2026.12.4`, Wave 4 Audit, Version DOI `10.5281/zenodo.25619045`). Supersedes v1.3 (`10.5281/zenodo.25442574`), v1.2 (`10.5281/zenodo.25043406`), and v1.1 (`10.5281/zenodo.24916393`) under Concept DOI `10.5281/zenodo.24916392`.

[Read the technical report](paper/effective-cost-audit-multimodal-apis-2026.pdf)

## Abstract

A procurement decision for a generative media API depends on the cost of delivering a usable asset under a specified workload. Preprint v1.4 reconciles 291 public rate records from 16 retail platforms across 18 named model variants and 83 workload strata (59 with multiple public quotes), adding December 25, 2026 Wave 4 observations for Veo 3.1 Lite and Fast active tiers against Google Cloud Vertex AI, repriced Seedance 2.6 Flash tiers (480p–1080p), and production token-metered Nano Banana 3 estimates. A new empirical modeling section (§4.2) contrasts consumer subscription-credit wrappers (Google Flow) with public-cloud pay-as-you-go (Vertex AI) and refund-backed API gateways (BeatAPI): under parametric retry rates `p ∈ [0%, 50%]`, non-refunded billing amplifies expected unit cost by `1.43×` at `p = 30%`, whereas 100% automatic failure refunds hold the multiplier at `1.00×`. For 10 voiced 8 s 1080p Veo 3.1 clips, BeatAPI totals USD 4.00 vs. Vertex AI USD 9.60 (Fast, −58.3%) and USD 2.50 vs. USD 6.40 (Lite, −60.9%); a two-stage Draft-to-Hero ledger lowers 4-attempt spend from USD 3.84 to USD 0.85 (−77.9%). These results describe published rates and conditional models; runtime reliability, media quality and production invoices require separate observations.

## Reproduce the tables

Run from the repository root with Python 3.9 or later. The audit uses the standard library and runs offline.

```sh
python3 scripts/reproduce_audit.py --verify
```

The program prints every observed stratum, the provider-specific rates, the 36-cell sensitivity grid and all §4.2 Veo 3.1 parametric retry and Draft-to-Hero ledgers. Verification compares every `data-audit` value embedded in `paper/src/paper.html` with values recalculated from `data/pricing_snapshot_2026_12.csv` and validates all 77 matched BeatAPI SKU entries against `data/beatapi_matched_specs.json`. To rebuild the PDF from HTML (optionally stamping a reserved `ZENODO_VERSION_DOI`):

```sh
python3 -m pip install playwright pymupdf
python3 -m playwright install chromium
ZENODO_VERSION_DOI="" python3 paper/build_paper.py
```

## Selected findings (v1.4)

| Fixture or scenario | Result |
| --- | --- |
| Corpus coverage | 291 public rate records · 16 platforms · 18 models · 83 strata (59 multi-quote) |
| Veo 3.1 Active (8 s voiced, 1080p) | Lite: BeatAPI $0.25 vs. Vertex AI $0.64 (−60.9%); Fast: BeatAPI $0.40 vs. Vertex AI $0.96 (−58.3%) |
| Veo 3.1 10-clip 1080p ledger | Fast: $4.00 vs. $9.60 (−58.3%) · Lite: $2.50 vs. $6.40 (−60.9%) |
| Veo 3.1 Draft-to-Hero (3×Lite 720p + 1×Fast 1080p) | BeatAPI $0.85 vs. 4×Vertex Fast $3.84 (−77.9%, saving $2.99) |
| Parametric retry amplification (`p = 30%`) | Non-refunded (`α = 1`): `1.43×` ($1.37 Fast / $0.91 Lite) vs. 100% refund (`α = 0`): `1.00×` ($0.40 / $0.25) |
| Muse Video 2 · 720p, 8 s (0 s / 8 s ref) | 7 / 5 platforms · $0.08–$0.64 (`8.00×`) / $0.08–$1.28 (`16.00×`) |
| Muse Image 2 · default, 1 image | 5 platforms · $0.008–$0.010 · median $0.010 · max/min `1.25×` |
| Seedance 2.6 · 720p, 8 s (0 s / 8 s ref) | 8 / 6 platforms · $1.570248–$3.905280 (`2.49×`) / $1.884960–$8.467200 (`4.49×`) |
| Seedance 2.6 Flash · 720p / 1080p (Dec 25) | BeatAPI $0.653112 (720p, `1.96×`) / $1.313172 (1080p, `1.24×`), plus 480p $0.315005 |
| Midjourney V9 · Standard/HD vs. 4K | Singleton (BeatAPI): $0.085 per 4-image call ($0.02125/img) vs. $0.10 per 1-image 4K call |
| 500 accepted clips (Seedance 2.5 median $1.848960) | Baseline $924.48 → $1181.28 at `t=10%`, `α=0.5`, `c=10%` |

The retry and batch rows are conditional model outputs. The repository contains no measured third-party failure or latency observations. See §4 for the distinction between a capacity-adjusted budget and a ledger-only expectation.

## Data and provenance

[Full price snapshot](data/pricing_snapshot_2026_12.csv) · [Matched public catalogue extract](data/beatapi_matched_specs.json) · [Paper HTML and field dictionary](paper/src/paper.html)

Four dated observation waves are preserved without overwriting prior cross-platform records: 2 December 2026 (Wave 1), 9 December 2026 (Wave 2), 20 December 2026 (Wave 3), and 25 December 2026 (Wave 4). All 77 matched BeatAPI SKUs were cross-checked on 25 December 2026 against the live machine-readable catalogue ([`https://api.beatapi.io/v1/pricing`](https://api.beatapi.io/v1/pricing)), with SHA-256 recorded in `data/beatapi_matched_specs.json`. Companion specifications and references: [`beatapi.io/docs`](https://beatapi.io/docs), [`beatapi.io/veo-3.1-api`](https://beatapi.io/veo-3.1-api), [`beatapi.io/blog/google-flow-api`](https://beatapi.io/blog/google-flow-api), [`beatapi.io/muse-video-2-api`](https://beatapi.io/muse-video-2-api), [`beatapi.io/muse-image-2-api`](https://beatapi.io/muse-image-2-api), [`beatapi.io/seedance-2.6-api`](https://beatapi.io/seedance-2.6-api) and [`beatapi.io/midjourney-api`](https://beatapi.io/midjourney-api).

## Citation

```bibtex
@techreport{kang2026multimodal,
  author = {Kang, Eric},
  title = {Price Dispersion and Retry-Adjusted Unit Economics of Multimodal Generative Media APIs (2026): Cross-Platform Normalization and Sensitivity Modeling},
  institution = {BeatAPI},
  year = {2026},
  month = dec,
  type = {Technical report},
  number = {Version 1.4 (v2026.12.4)},
  doi = {10.5281/zenodo.24916392}
}
```

[Machine-readable citation](CITATION.cff) · [Licenses](LICENSE). The report and original compilation use CC BY 4.0. Original code uses MIT. Underlying source material retains its own terms.
