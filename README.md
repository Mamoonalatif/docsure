# DocSure

![DocSure, with its mascot Raseed](docs/banner.svg)

[![CI](https://github.com/Mamoonalatif/docsure/actions/workflows/ci.yml/badge.svg)](https://github.com/Mamoonalatif/docsure/actions/workflows/ci.yml)

A receipt reader that knows when it is unsure. It extracts total, subtotal, tax, service and discount,
checks them against each other, and either auto-approves the document or puts it in a review queue.

## Screenshots

![Upload page with a stats bar and two read receipts](docs/review-queue.png)

`docsure serve` with two made-up receipts. The second one's numbers do not add up, so it goes to review.

## Problem

Extraction errors on financial documents are costly and silent. The useful question is not only "what is the
total?" but "which documents can I skip checking, at a stated error rate?"

## Architecture

```mermaid
flowchart LR
  I[Receipt photo] --> A[OCR, plain view]
  I --> B[OCR, enhanced view]
  A --> R[Learned amount ranker]
  B --> R
  A --> K[Keyword rules]
  R --> S[Constraint solver and repair]
  S --> C[Trust scorer]
  K --> C
  C --> T{score >= calibrated threshold}
  T -- yes --> M{total adds up?}
  M -- yes or unknown --> OK[Auto-approve]
  M -- no --> Q
  T -- no --> Q[Review queue]
```

## Method

1. **OCR.** RapidOCR (PaddleOCR models on ONNX Runtime, CPU) reads two versions of the image.
2. **Two extractors.** A keyword parser, and gradient-boosted trees that score every amount on the receipt
   for each field (the keyword parser's choice is one of their inputs, so the two are not fully independent).
   Models are stored as JSON, not pickle.
3. **Repair.** The solver chooses field values that maximise reading probability plus a reward for satisfying
   `total = subtotal + tax + service - discount` and `line items = subtotal`. It may change one digit
   (common OCR confusions, or a dropped trailing zero) at a cost. If two different repairs are equally good,
   it repairs nothing.
4. **Trust score.** Logistic regression over reading confidence, agreement between views and extractors, and
   which arithmetic checks passed.
5. **Threshold.** Two guarantees, both assuming future receipts are exchangeable with the calibration ones:
   - Learn-then-Test with exact binomial bounds: with probability 90%, the error rate *among auto-approved*
     documents is at most the target.
   - Conformal risk control: on average, the share of *all* documents that are both approved and wrong is at
     most the target.
6. **Hard rule.** A receipt whose `subtotal + tax + service - discount` does not equal the total is never
   auto-approved, whatever its score. Thresholds are calibrated with this rule in place.

## Prior work

This is our variant of known ideas, not a new method.

- B. Gurram, *Valid Per-Field Selective Risk Control for Document Extraction*,
  [arXiv 2608.14639](https://arxiv.org/abs/2608.14639): per-field risk control, evaluated on CORD with LLM
  extractors, using Learn-then-Test with exact binomial tails. DocSure differs in deciding per document, using
  local OCR, and using arithmetic to repair readings.
- A. Angelopoulos, S. Bates, A. Fisch, L. Lei, T. Schuster, *Conformal Risk Control*,
  [arXiv 2208.02814](https://arxiv.org/abs/2208.02814).

## Data

[CORD v2](https://github.com/clovaai/cord), 1,000 Indonesian receipts, licensed CC BY 4.0. Not redistributed
here; `docsure download` fetches it.

## Run it

Python 3.10 to 3.12. OCR of all receipts took roughly an hour on a 12-thread laptop CPU.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[ocr,web,dev]"
pytest
docsure download
docsure unpack --delete-raw
docsure ocr --delete-images
docsure eval --save-model
docsure extract receipt.jpg
docsure serve
```

The steps resume if interrupted, so re-run any of them. On Linux or macOS activate with `. .venv/bin/activate`. `serve` listens on 127.0.0.1 only.

## Results

Reproduce with the commands above; full tables in [results/results.md](results/results.md).
1,000 receipts: 500 train the amount ranker, 469 others are split 20 times into 30% to fit the trust score,
35% to calibrate and 35% to test (31 were dropped as duplicate photos or had no labelled total).
A receipt counts as wrong if total, subtotal or tax is wrong. Values are mean ± standard deviation.

| method | document accuracy | AURC (lower is better) | auto-approved, wrong-and-approved <= 5% | auto-approved, wrong-and-approved <= 10% |
|---|---|---|---|---|
| baseline: model confidence | 0.742 | 0.113 ± 0.020 | 0.44 | 0.63 |
| baseline: arithmetic check only | 0.742 | 0.103 ± 0.016 | 0.03 | 0.67 |
| **DocSure** | **0.768** | **0.060 ± 0.011** | **0.68** | **0.77** |
| without joint solving | 0.739 | 0.063 ± 0.009 | 0.69 | 0.76 |
| without agreement features | 0.768 | 0.063 ± 0.012 | 0.67 | 0.75 |
| without arithmetic features | 0.768 | 0.069 ± 0.017 | 0.65 | 0.76 |
| without the mismatch rule | 0.768 | 0.059 ± 0.012 | 0.67 | 0.78 |

The last two columns use conformal risk control. The measured wrong-and-approved shares stayed under each
target on average (DocSure: 4.1% and 8.3%). "Without arithmetic features" still applies the mismatch rule.

Under the stricter guarantee on error *among auto-approved* receipts:

| target | DocSure share approved | measured error | splits that certified anything | splits over target |
|---|---|---|---|---|
| 5% | 0.18 ± 0.21 | 2.5% | 9/20 | 1/20 |
| 10% | 0.42 ± 0.26 | 3.2% | 19/20 | 0/20 |
| 20% | 0.77 ± 0.18 | 13.3% | 19/20 | 1/20 |

### What this shows

- DocSure ranks receipts by trustworthiness better than both baselines, on all 20 splits against model
  confidence.
- **The one-digit repair does not help.** It changed one receipt out of 469 and that one was still wrong.
- **Joint solving buys about 3 points of accuracy** (45 receipts fixed, 31 broken) **but no clear gain in
  what can be approved.** Under the 10% selective target the version without it approves more (0.60 against
  0.42).
- Agreement features add little. Arithmetic features matter most of the three, mainly in AURC.
- **The mismatch rule makes little measurable difference** (0.68 against 0.67 approved at 5%, 0.77 against
  0.78 at 10%). It is there so that a receipt that visibly does not add up is always seen by a person.
- A 5% guarantee on error among approved receipts is not practical with about 160 calibration receipts:
  more than half the splits could not certify anything.
- The arithmetic check alone is a strong baseline at loose targets: at 20% it approves 67% with 6.5% error.

### How the design changed

The first run used a logistic-regression ranker and read 55% of receipts correctly. After seeing that, I
added context features and switched to boosted trees, choosing between them using only the 500 training
receipts (400 to fit, 100 to compare). The evaluation receipts had already been seen once, in aggregate. The mismatch rule was added later, after a
demo receipt that did not add up was auto-approved; the table shows the result with and without it.

## Licence

MIT. See [LICENSE](LICENSE).
