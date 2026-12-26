# Price Dispersion and Retry-Adjusted Unit Economics of Multimodal Generative Media APIs (2026)

**Cross-Platform Normalization and Sensitivity Modeling**

**Eric Kang · BeatAPI** · `eric@beatapi.io` · ORCID `0009-0002-6144-6893`

**v2.0 · 2026 Q4 Final Edition** · Data cutoff 26 December 2026

[Release v2026.12.5](https://github.com/BeatAPI/multimodal-api-pricing-benchmark/releases/tag/v2026.12.5) · Version `2.0.0` · [Version DOI 10.5281/zenodo.25661924](https://doi.org/10.5281/zenodo.25661924)

[Read the paper](paper/effective-cost-audit-multimodal-apis-2026.pdf) · [Rate records](data/pricing_snapshot_2026_12.csv) · [Batch costs](data/batch_costs.csv) · [HTML](paper/src/paper.html)

An eight-second product video cost $0.08 to render. Once the producer paid for the product photograph and keyframes and excluded two takes, the bill came to **$0.1455 per retained candidate**. Section 4.3 reconstructs this batch and a multilingual demonstration with a different accounting basis.

| December 25 production archive | Evidence | Generation cost | Editorial outcome |
| --- | --- | --- | --- |
| A · Ten 8 s 720p Muse Video 2 ads with native audio | 21 settled tasks, zero refunds | $0.031460 for the shared photograph + $0.332288 for ten Nano Banana 3 keyframes + $0.80 for ten videos = $1.163748. With an existing photograph, $1.132288. | Take 03 cropped the rim. Take 06 had too many ball impacts. Eight candidates remain. $0.1164 per attempt becomes $0.1455 per retained clip (+25%). |
| B · English, Korean, Japanese and Russian UGC | Six list-price estimates. Debits and refunds unverified. | One $0.022848 image + four voiced 8 s 720p Seedance 2.6 Flash takes at $0.653112 = $2.635296. Reusing the image costs $2.612448 for four takes. | A Russian pronunciation retake raises the estimate to $3.288408, or $0.8221 per language. Video spend rises 25% and the full estimate rises 24.78%. |

**Case A covers production unit cost and offline editorial screening only.** We did not measure live ad spend, click-through rate (CTR), conversion rate, campaign return on investment (ROI) or return on ad spend (ROAS).

Retained clips and language slots are editorial candidates. No native-speaker panel certified the four languages. The ledger excludes labor, editing, distribution and unpriced audio production. Neither case estimates a platform-wide rejection rate.

At a hypothetical 20% rejection probability, **100 attempts** with one photograph cost $11.354340 and yield 80 expected candidates. A target of **100 retained clips** requires 125 attempts on average and an expected $14.1851. Table 9 and Figure 5 cover six scenarios under independent rejection and a fixed mean frame-plus-video cost.

## December catalogue reconciliation

The [BeatAPI](https://beatapi.io) public catalogue returned `checkedAt=2026-12-26` with date precision. The HTTP Date was 15:52:21 GMT. Retrieval completed at **2026-12-26 15:52:23.249950 UTC / 23:52:23.249950 BJT**. [Snapshot metadata](data/beatapi_matched_specs.json) includes the response digests and matched SKU extract. [API documentation](https://beatapi.io/docs) provides billing and lifecycle details.

- The [first December 25 capture](data/catalogue_2026_12_25.json) matches the SHA-256 in v1.4. The [later December 25 capture](data/catalogue_2026_12_25_late.json) already contains all changes seen in the [December 26 capture](data/catalogue_2026_12_26.json). Their group payloads match. The catalogue moved from 146 to 147 groups and 626 to 628 specification rows. All 36 supplementary token rates were unchanged. Two time-based flags changed state with identical rules.
- Gemini Omni 1.2 Flash fell 57.14% across three eight-second tiers. The 720p, 1080p and 4K quotes changed from $0.392000, $0.582400 and $1.170400 to $0.168000, $0.249600 and $0.501600. These are three new single-platform **sample** rows for an existing model. The two new Gemini 3.8 Flash TTS specifications are outside the image/video sample.
- All 77 previously matched SKU prices were unchanged, including Seedance 2.6 and Flash, Muse Video 2 and Image 2, Midjourney V9, Veo 3.1 Lite and Fast, Nano Banana 3 and MiniMax H3. Three existing HappyWan rows now carry their exact SKU IDs. Together with Gemini Omni this yields 83 distinct identifiers across 84 BeatAPI rows. Two Muse reference conditions share the same tariff.
- BeatAPI lists MiniMax H4 as **coming soon**. The snapshot contains no public live rate for H4. We report no price or trial for this model. Three legacy Veo Quality rows are excluded because the endpoint documentation reports retirement. The documented Midjourney V9 Standard and HD generate calls return four images despite the catalogue’s generic label. Language-model pricing is addressed separately in Paper 3, DOI `10.5281/zenodo.25624774`, and the public schedule at `https://beatapi.io/pricing`.

The resulting sample has **294 quotes, 19 model variants, 16 platforms and 86 strata**, including 59 with multiple quotes. The four earlier waves contain 129, 45, 109 and 8 rows. Only BeatAPI was rechecked on December 26. Ten current prices are below their original index baselines, including seven reductions already captured in v1.4. Section 4 distinguishes conditional retry budgets from settled usage. Assumed failure charges do not measure third-party billing outcomes or reliability.

## Reproduction

Python 3.9 or later runs all numerical checks offline using the standard library. Both entry points run the same audit.

```sh
python3 reproduce_audit.py --verify
python3 scripts/reproduce_audit.py --verify
```

The audit checks exact source-unit arithmetic, catalogue hashes and changes, the extracted ledger, all marked numerical values in the paper, the 36-cell budget grid, Veo ledgers and six scale scenarios. Currency is rounded half up only for presentation. An author with the original archive can add `--archive-root PATH`, where PATH contains both dated production folders named in the [provenance manifest](data/batch_provenance.json). This additionally verifies six original file hashes, settlement amounts and input linkage, the ten scene pairs and the priced worksheet rows. Public files omit task identifiers, prompts and private account data. The offline extract cannot independently authenticate the original account or reproduce subjective editorial decisions.

To rebuild the PDF, install STIXGeneral (regular, bold and italic faces), then run the following commands. Chromium checks actual rendered font use, page geometry and external link targets. A local Chrome installation can also be selected with `CHROME_BIN`.

```sh
python3 -m pip install playwright pymupdf
python3 -m playwright install chromium
ZENODO_VERSION_DOI=10.5281/zenodo.25661924 python3 paper/build_paper.py
```

## Citation

Cite version `2.0.0` (v2026.12.5) with DOI `10.5281/zenodo.25661924`. The concept DOI `10.5281/zenodo.24916392` identifies the series. The previous v1.4 edition (`v2026.12.4`) has version DOI `10.5281/zenodo.25619045`.

```bibtex
@techreport{kang2026multimodal,
  author = {Kang, Eric},
  title = {Price Dispersion and Retry-Adjusted Unit Economics of Multimodal Generative Media APIs (2026): Cross-Platform Normalization and Sensitivity Modeling},
  institution = {BeatAPI},
  year = {2026},
  month = dec,
  number = {Version 2.0.0, v2026.12.5, 2026 Q4 Final Edition},
  doi = {10.5281/zenodo.25661924}
}
```

[Machine-readable citation](CITATION.cff) · [Licenses](LICENSE). The authored report and compilation use CC BY 4.0. Original code uses MIT. Underlying sources retain their own terms.
