Extractor trained on 500 receipts; 469 others split 20 times into fit 30% / calibrate 35% / test 35%.

| method | document accuracy | AURC (lower is better) |
|---|---|---|
| baseline: model confidence | 0.742 ± 0.020 | 0.113 ± 0.020 |
| baseline: arithmetic check only | 0.742 ± 0.020 | 0.103 ± 0.016 |
| docsure (full) | 0.768 ± 0.031 | 0.059 ± 0.012 |
| ablation: no joint solving | 0.739 ± 0.022 | 0.060 ± 0.011 |
| ablation: no agreement | 0.768 ± 0.031 | 0.062 ± 0.012 |
| ablation: no arithmetic features | 0.768 ± 0.031 | 0.071 ± 0.018 |

Target error among auto-approved <= 5% (Learn-then-Test, delta=0.1):

| method | share auto-approved | error among approved | runs approving any | runs over target |
|---|---|---|---|---|
| baseline: model confidence | 0.014 ± 0.062 | 0.106 ± 0.000 | 1/20 | 1/20 |
| baseline: arithmetic check only | 0.000 ± 0.000 | n/a | 0/20 | 0/20 |
| docsure (full) | 0.177 ± 0.209 | 0.028 ± 0.023 | 9/20 | 2/20 |
| ablation: no joint solving | 0.267 ± 0.171 | 0.013 ± 0.016 | 15/20 | 1/20 |
| ablation: no agreement | 0.185 ± 0.188 | 0.022 ± 0.019 | 10/20 | 2/20 |
| ablation: no arithmetic features | 0.098 ± 0.207 | 0.052 ± 0.022 | 4/20 | 2/20 |

Target wrong-and-approved share of all documents <= 5% (conformal risk control):

| method | share auto-approved | wrong and approved |
|---|---|---|
| baseline: model confidence | 0.439 ± 0.067 | 0.037 ± 0.016 |
| baseline: arithmetic check only | 0.032 ± 0.140 | 0.002 ± 0.009 |
| docsure (full) | 0.668 ± 0.112 | 0.042 ± 0.020 |
| ablation: no joint solving | 0.654 ± 0.085 | 0.038 ± 0.019 |
| ablation: no agreement | 0.650 ± 0.088 | 0.042 ± 0.016 |
| ablation: no arithmetic features | 0.644 ± 0.089 | 0.040 ± 0.020 |

Target error among auto-approved <= 10% (Learn-then-Test, delta=0.1):

| method | share auto-approved | error among approved | runs approving any | runs over target |
|---|---|---|---|---|
| baseline: model confidence | 0.077 ± 0.114 | 0.057 ± 0.043 | 8/20 | 1/20 |
| baseline: arithmetic check only | 0.000 ± 0.000 | n/a | 0/20 | 0/20 |
| docsure (full) | 0.403 ± 0.260 | 0.034 ± 0.035 | 19/20 | 0/20 |
| ablation: no joint solving | 0.505 ± 0.170 | 0.042 ± 0.028 | 20/20 | 0/20 |
| ablation: no agreement | 0.502 ± 0.175 | 0.037 ± 0.025 | 20/20 | 0/20 |
| ablation: no arithmetic features | 0.225 ± 0.243 | 0.034 ± 0.030 | 11/20 | 1/20 |

Target wrong-and-approved share of all documents <= 10% (conformal risk control):

| method | share auto-approved | wrong and approved |
|---|---|---|
| baseline: model confidence | 0.625 ± 0.044 | 0.074 ± 0.021 |
| baseline: arithmetic check only | 0.667 ± 0.020 | 0.044 ± 0.012 |
| docsure (full) | 0.776 ± 0.053 | 0.083 ± 0.031 |
| ablation: no joint solving | 0.783 ± 0.038 | 0.074 ± 0.017 |
| ablation: no agreement | 0.754 ± 0.056 | 0.074 ± 0.027 |
| ablation: no arithmetic features | 0.776 ± 0.054 | 0.080 ± 0.030 |

Target error among auto-approved <= 20% (Learn-then-Test, delta=0.1):

| method | share auto-approved | error among approved | runs approving any | runs over target |
|---|---|---|---|---|
| baseline: model confidence | 0.248 ± 0.299 | 0.118 ± 0.041 | 9/20 | 0/20 |
| baseline: arithmetic check only | 0.667 ± 0.020 | 0.065 ± 0.018 | 20/20 | 0/20 |
| docsure (full) | 0.777 ± 0.186 | 0.128 ± 0.039 | 19/20 | 1/20 |
| ablation: no joint solving | 0.829 ± 0.036 | 0.122 ± 0.022 | 20/20 | 0/20 |
| ablation: no agreement | 0.806 ± 0.055 | 0.129 ± 0.038 | 20/20 | 1/20 |
| ablation: no arithmetic features | 0.441 ± 0.404 | 0.123 ± 0.044 | 11/20 | 1/20 |

Target wrong-and-approved share of all documents <= 20% (conformal risk control):

| method | share auto-approved | wrong and approved |
|---|---|---|
| baseline: model confidence | 0.871 ± 0.038 | 0.170 ± 0.024 |
| baseline: arithmetic check only | 0.667 ± 0.020 | 0.044 ± 0.012 |
| docsure (full) | 0.919 ± 0.035 | 0.172 ± 0.042 |
| ablation: no joint solving | 0.903 ± 0.032 | 0.166 ± 0.025 |
| ablation: no agreement | 0.914 ± 0.040 | 0.168 ± 0.044 |
| ablation: no arithmetic features | 0.916 ± 0.032 | 0.171 ± 0.043 |

Repair: {"documents with a repaired digit": 1, "repaired and correct": 0, "fixed by joint solving": 45, "broken by joint solving": 31}
