Extractor trained on 500 receipts; 469 others split 20 times into fit 30% / calibrate 35% / test 35%.

| method | document accuracy | AURC (lower is better) |
|---|---|---|
| baseline: model confidence | 0.742 ± 0.020 | 0.113 ± 0.020 |
| baseline: arithmetic check only | 0.742 ± 0.020 | 0.103 ± 0.016 |
| docsure (full) | 0.768 ± 0.031 | 0.060 ± 0.011 |
| ablation: no joint solving | 0.739 ± 0.022 | 0.063 ± 0.009 |
| ablation: no agreement | 0.768 ± 0.031 | 0.063 ± 0.012 |
| ablation: no arithmetic features | 0.768 ± 0.031 | 0.069 ± 0.017 |
| ablation: no mismatch rule | 0.768 ± 0.031 | 0.059 ± 0.012 |

Target error among auto-approved <= 5% (Learn-then-Test, delta=0.1):

| method | share auto-approved | error among approved | runs approving any | runs over target |
|---|---|---|---|---|
| baseline: model confidence | 0.014 ± 0.062 | 0.106 ± 0.000 | 1/20 | 1/20 |
| baseline: arithmetic check only | 0.000 ± 0.000 | n/a | 0/20 | 0/20 |
| docsure (full) | 0.175 ± 0.207 | 0.025 ± 0.021 | 9/20 | 1/20 |
| ablation: no joint solving | 0.299 ± 0.195 | 0.016 ± 0.014 | 15/20 | 0/20 |
| ablation: no agreement | 0.185 ± 0.188 | 0.022 ± 0.019 | 10/20 | 2/20 |
| ablation: no arithmetic features | 0.130 ± 0.229 | 0.038 ± 0.014 | 5/20 | 2/20 |
| ablation: no mismatch rule | 0.177 ± 0.209 | 0.028 ± 0.023 | 9/20 | 2/20 |

Target wrong-and-approved share of all documents <= 5% (conformal risk control):

| method | share auto-approved | wrong and approved |
|---|---|---|
| baseline: model confidence | 0.439 ± 0.067 | 0.037 ± 0.016 |
| baseline: arithmetic check only | 0.032 ± 0.140 | 0.002 ± 0.009 |
| docsure (full) | 0.678 ± 0.079 | 0.041 ± 0.018 |
| ablation: no joint solving | 0.691 ± 0.047 | 0.033 ± 0.016 |
| ablation: no agreement | 0.671 ± 0.059 | 0.038 ± 0.017 |
| ablation: no arithmetic features | 0.655 ± 0.092 | 0.039 ± 0.020 |
| ablation: no mismatch rule | 0.668 ± 0.112 | 0.042 ± 0.020 |

Target error among auto-approved <= 10% (Learn-then-Test, delta=0.1):

| method | share auto-approved | error among approved | runs approving any | runs over target |
|---|---|---|---|---|
| baseline: model confidence | 0.077 ± 0.114 | 0.057 ± 0.043 | 8/20 | 1/20 |
| baseline: arithmetic check only | 0.000 ± 0.000 | n/a | 0/20 | 0/20 |
| docsure (full) | 0.419 ± 0.257 | 0.032 ± 0.035 | 19/20 | 0/20 |
| ablation: no joint solving | 0.597 ± 0.133 | 0.035 ± 0.027 | 20/20 | 0/20 |
| ablation: no agreement | 0.513 ± 0.162 | 0.034 ± 0.024 | 20/20 | 0/20 |
| ablation: no arithmetic features | 0.294 ± 0.307 | 0.043 ± 0.029 | 11/20 | 0/20 |
| ablation: no mismatch rule | 0.403 ± 0.260 | 0.034 ± 0.035 | 19/20 | 0/20 |

Target wrong-and-approved share of all documents <= 10% (conformal risk control):

| method | share auto-approved | wrong and approved |
|---|---|---|
| baseline: model confidence | 0.625 ± 0.044 | 0.074 ± 0.021 |
| baseline: arithmetic check only | 0.667 ± 0.020 | 0.044 ± 0.012 |
| docsure (full) | 0.767 ± 0.032 | 0.083 ± 0.027 |
| ablation: no joint solving | 0.765 ± 0.033 | 0.078 ± 0.023 |
| ablation: no agreement | 0.750 ± 0.053 | 0.079 ± 0.026 |
| ablation: no arithmetic features | 0.764 ± 0.029 | 0.082 ± 0.027 |
| ablation: no mismatch rule | 0.776 ± 0.053 | 0.083 ± 0.031 |

Target error among auto-approved <= 20% (Learn-then-Test, delta=0.1):

| method | share auto-approved | error among approved | runs approving any | runs over target |
|---|---|---|---|---|
| baseline: model confidence | 0.248 ± 0.299 | 0.118 ± 0.041 | 9/20 | 0/20 |
| baseline: arithmetic check only | 0.667 ± 0.020 | 0.065 ± 0.018 | 20/20 | 0/20 |
| docsure (full) | 0.765 ± 0.179 | 0.133 ± 0.038 | 19/20 | 1/20 |
| ablation: no joint solving | 0.787 ± 0.028 | 0.127 ± 0.027 | 20/20 | 0/20 |
| ablation: no agreement | 0.795 ± 0.051 | 0.134 ± 0.036 | 20/20 | 1/20 |
| ablation: no arithmetic features | 0.437 ± 0.396 | 0.127 ± 0.040 | 11/20 | 1/20 |
| ablation: no mismatch rule | 0.777 ± 0.186 | 0.128 ± 0.039 | 19/20 | 1/20 |

Target wrong-and-approved share of all documents <= 20% (conformal risk control):

| method | share auto-approved | wrong and approved |
|---|---|---|
| baseline: model confidence | 0.871 ± 0.038 | 0.170 ± 0.024 |
| baseline: arithmetic check only | 0.667 ± 0.020 | 0.044 ± 0.012 |
| docsure (full) | 0.895 ± 0.022 | 0.172 ± 0.033 |
| ablation: no joint solving | 0.873 ± 0.031 | 0.183 ± 0.029 |
| ablation: no agreement | 0.893 ± 0.024 | 0.171 ± 0.035 |
| ablation: no arithmetic features | 0.892 ± 0.025 | 0.172 ± 0.030 |
| ablation: no mismatch rule | 0.919 ± 0.035 | 0.172 ± 0.042 |

Repair: {"documents with a repaired digit": 1, "repaired and correct": 0, "fixed by joint solving": 45, "broken by joint solving": 31}
