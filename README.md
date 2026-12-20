# Price Dispersion and Retry-Adjusted Unit Economics of Multimodal Generative Media APIs (2026): Cross-Platform Normalization and Sensitivity Modeling

**Eric Kang · BeatAPI · ORCID: [0009-0002-6144-6893](https://orcid.org/0009-0002-6144-6893) · 20 December 2026**  
[![Concept DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24916392.svg)](https://doi.org/10.5281/zenodo.24916392)

Preprint v1.3 (`v2026.12.3`). Supersedes v1.2 (`10.5281/zenodo.25043406`) and v1.1 (`10.5281/zenodo.24916393`) under Concept DOI `10.5281/zenodo.24916392`.

[Read the technical report](paper/effective-cost-audit-multimodal-apis-2026.pdf)

## Abstract

A procurement decision for a generative media API depends on the cost of delivering a usable asset under a specified workload. Preprint v1.3 reconciles 283 public rate records from 15 retail platforms across 17 named model variants and 78 workload strata (57 with multiple public quotes). Video comparisons hold output duration at eight seconds and separate reference duration, resolution tier and published audio state. Image comparisons distinguish single-image outputs from multi-image batch calls (such as 4-image grids versus 1-image 4K endpoints). Across the December 2026 corpus, list-price max/min ratios range from 1.25× (Muse Image 2) and 1.33×–1.48× (PixVerse V7) to 2.42×–2.49× (reference-free Seedance 2.5 and Seedance 2.6 at 720p), 4.14×–5.25× (reference-assisted Seedance 2.5 and 2.6), and 8.00×–16.00× (Muse Video 2 at 720p without and with 8 s reference video). A parameterised sensitivity audit anchored to the vendor-neutral cross-platform median for reference-free Seedance 2.5 720p (USD 1.848960) shows that 500 accepted clips rise from USD 924.48 at baseline to USD 1181.28 under 10% technical loss, a half-charge coefficient and 10% creative retakes. These results describe published rates and conditional budgets. Platform reliability, media quality and production invoices require separate observations.

## Reproduce the tables

Run from the repository root with Python 3.9 or later. The audit uses the standard library and runs offline.

```sh
python3 scripts/reproduce_audit.py --verify
```

The program prints every observed stratum, the provider-specific rates and the full sensitivity grid. Verification compares every `data-audit` value embedded in `paper/src/paper.html` with values recalculated from `data/pricing_snapshot_2026_12.csv` and validates all 72 matched BeatAPI SKU entries against `data/beatapi_matched_specs.json`. To rebuild the PDF from HTML:

```sh
python3 -m pip install playwright pymupdf
python3 -m playwright install chromium
python3 paper/build_paper.py
```

## Selected findings (v1.3)

| Fixture or scenario | Result |
| --- | --- |
| Corpus coverage | 283 public rate records · 15 platforms · 17 models · 78 strata (57 multi-quote) |
| Muse Video 2 · 720p, 8 s, 0 s ref | 7 platforms · USD 0.080000–0.640000 · median 0.640000 · max/min 8.00× |
| Muse Video 2 · 720p, 8 s, 8 s ref | 5 platforms · USD 0.080000–1.280000 · median 1.280000 · max/min 16.00× |
| Muse Image 2 · default, 1 image | 5 platforms · USD 0.008000–0.010000 · median 0.010000 · max/min 1.25× |
| Seedance 2.6 · 720p, 8 s, 0 s / 8 s ref | 8 / 6 platforms · USD 1.570248–3.905280 (2.49×) / 1.884960–8.467200 (4.49×) |
| Seedance 2.6 Flash · 720p, 8 s, 0 s / 8 s ref | 6 / 4 platforms · USD 0.680000–1.280000 (1.88×) / 0.800000–3.387200 (4.23×) |
| PixVerse V7 · 720p, 8 s, 0 s ref | 6 platforms · USD 0.539904–0.720000 · median 0.568880 · max/min 1.33× |
| Midjourney V9 · Standard/HD vs 4K | Singleton (BeatAPI): USD 0.085000 per 4-image call ($0.02125/img) vs USD 0.100000 per 1-image 4K call |
| 500 accepted clips (median USD 1.848960) | Baseline USD 924.48 → USD 1181.28 at t=10%, α=0.5, c=10% |

The last row is a conditional model output. The repository contains no measured third-party failure or latency observations. See §4 for the distinction between a capacity-adjusted budget and a ledger-only expectation.

## Data and provenance

[Full price snapshot](data/pricing_snapshot_2026_12.csv) · [Matched public catalogue extract](data/beatapi_matched_specs.json) · [Paper HTML and field dictionary](paper/src/paper.html)

Three dated observation waves are preserved without overwriting prior records: 2 December 2026 (initial 9-platform baseline), 9 December 2026 (Nano Banana 3 and HappyWan), and 20 December 2026 (Muse Video 2, Muse Image 2, Seedance 2.6, Seedance 2.6 Flash, PixVerse V7 and Midjourney V9). All 72 matched BeatAPI SKUs were cross-checked on 20 December 2026 against the live machine-readable catalogue ([`https://api.beatapi.io/v1/pricing`](https://api.beatapi.io/v1/pricing)), with SHA-256 recorded in `data/beatapi_matched_specs.json`. Companion endpoint specifications are documented at [`beatapi.io/muse-video-2-api`](https://beatapi.io/muse-video-2-api), [`beatapi.io/muse-image-2-api`](https://beatapi.io/muse-image-2-api), [`beatapi.io/seedance-2.6-api`](https://beatapi.io/seedance-2.6-api) and [`beatapi.io/midjourney-api`](https://beatapi.io/midjourney-api).

## Citation

```bibtex
@techreport{kang2026multimodal,
  author = {Kang, Eric},
  title = {Price Dispersion and Retry-Adjusted Unit Economics of Multimodal Generative Media APIs (2026): Cross-Platform Normalization and Sensitivity Modeling},
  institution = {BeatAPI},
  year = {2026},
  month = dec,
  type = {Technical report},
  number = {Version 1.3 (v2026.12.3)},
  doi = {10.5281/zenodo.24916392}
}
```

[Machine-readable citation](CITATION.cff) · [Licenses](LICENSE). The report and original compilation use CC BY 4.0. Original code uses MIT. Underlying source material retains its own terms.
