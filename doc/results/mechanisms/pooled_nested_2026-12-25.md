# Pooled against fold-wise AUC (LR and XGBoost)

'pooling effect' = pooled out-of-fold AUC minus the mean of the five fold AUCs. Mean (SE clustered by seed).

| model | group | samples | naive CV effect | nested CV effect | distinct settings (nested) |
|---|---|---|---|---|---|
| LR | all | 1080 | -0.0054 (0.0006) | -0.0181 (0.0014) | 2.0 |
| LR | n = 200 | 360 | -0.0074 (0.0008) | -0.0302 (0.0030) | 2.3 |
| LR | n = 500 | 360 | -0.0070 (0.0012) | -0.0170 (0.0020) | 1.8 |
| LR | n = 1000 | 360 | -0.0020 (0.0002) | -0.0069 (0.0008) | 1.8 |
| LR | rate = 0.05 | 360 | -0.0102 (0.0017) | -0.0333 (0.0036) | 2.1 |
| LR | rate = 0.25 | 360 | -0.0033 (0.0005) | -0.0117 (0.0006) | 1.9 |
| LR | rate = 0.5 | 360 | -0.0029 (0.0003) | -0.0092 (0.0006) | 1.9 |
| XGB | all | 1080 | -0.0050 (0.0003) | -0.0089 (0.0007) | 2.5 |
| XGB | n = 200 | 360 | -0.0074 (0.0006) | -0.0098 (0.0009) | 3.1 |
| XGB | n = 500 | 360 | -0.0042 (0.0004) | -0.0093 (0.0010) | 2.3 |
| XGB | n = 1000 | 360 | -0.0032 (0.0002) | -0.0075 (0.0008) | 1.9 |
| XGB | rate = 0.05 | 360 | -0.0073 (0.0005) | -0.0140 (0.0016) | 2.8 |
| XGB | rate = 0.25 | 360 | -0.0043 (0.0004) | -0.0073 (0.0008) | 2.4 |
| XGB | rate = 0.5 | 360 | -0.0033 (0.0002) | -0.0052 (0.0004) | 2.2 |

## Same samples, pooled against fold-wise (seeds 0-9)

LR reproduces the stored main results exactly; XGBoost only approximately (different machine).

```
samples 2160
LR naive_cv reproduce: median |diff| 0.000000, max 0.0000
LR nested_cv reproduce: median |diff| 0.000000, max 0.0000
XGB naive_cv reproduce: median |diff| 0.000907, max 0.1263
XGB nested_cv reproduce: median |diff| 0.002945, max 0.0829
LR
  naive_cv gap, pooled             -0.0052 (0.0037)  SD 0.0510  off>0.05 18.1%
  naive_cv gap, fold-wise          +0.0002 (0.0036)  SD 0.0494  off>0.05 16.2%
  nested_cv gap, pooled            -0.0240 (0.0027)  SD 0.0530  off>0.05 22.8%
  nested_cv gap, fold-wise         -0.0059 (0.0035)  SD 0.0509  off>0.05 16.9%
  tuning effect, pooled            +0.0188 (0.0014)  SD 0.0321  off>0.05 12.1%
  tuning effect, fold-wise         +0.0062 (0.0003)  SD 0.0116  off>0.05 1.9%
  hold-out gap                     -0.0102 (0.0038)  SD 0.0685  off>0.05 30.8%
XGB
  naive_cv gap, pooled             -0.0017 (0.0024)  SD 0.0461  off>0.05 17.5%
  naive_cv gap, fold-wise          +0.0033 (0.0025)  SD 0.0469  off>0.05 18.1%
  nested_cv gap, pooled            -0.0187 (0.0031)  SD 0.0507  off>0.05 24.0%
  nested_cv gap, fold-wise         -0.0099 (0.0029)  SD 0.0510  off>0.05 20.4%
  tuning effect, pooled            +0.0171 (0.0009)  SD 0.0246  off>0.05 9.9%
  tuning effect, fold-wise         +0.0132 (0.0005)  SD 0.0212  off>0.05 6.0%
  hold-out gap                     -0.0157 (0.0035)  SD 0.0759  off>0.05 33.8%
XGB vs LR wrong pooled_naive_cv 31.7
XGB vs LR wrong pooled_nested_cv 31.4
XGB vs LR wrong foldwise_naive_cv 31.0
XGB vs LR wrong foldwise_nested_cv 29.7
XGB vs LR wrong holdout 33.4
```

## TabPFN added: model choice between all three (seeds 0-9)

TabPFN reproduces the stored main results exactly. TabPFN has no tuning, so its nested CV equals its naive CV. Values are % wrong (SE clustered by seed).

```
TabPFN estimator rows: {'naive_cv': 1080}
reproduce TabPFN naive_cv median 0.000000 max 0.0000
reproduce TabPFN nested_cv median 0.000000 max 0.0000
TabPFN gaps
  pooled                             -0.0150 (0.0046)
  fold-wise                          -0.0058 (0.0045)
  pooling effect                     -0.0092 (0.0004)
  hold-out                           -0.0103 (0.0046)
TabPFN truly best % 88.8
('pooled', 'naive_cv') | 3 models 39.6 (2.0) | TabPFN-LR 20.2 (1.1) | TabPFN-XGB 29.4 (3.0) | XGB-LR 31.7 (2.3)
     chosen: {'LR': 16.0, 'XGB': 25.9, 'TabPFN': 58.1}
('pooled', 'nested_cv') | 3 models 24.5 (2.2) | TabPFN-LR 10.0 (0.9) | TabPFN-XGB 17.2 (2.4) | XGB-LR 31.4 (2.1)
     chosen: {'LR': 6.8, 'XGB': 15.7, 'TabPFN': 77.5}
('foldwise', 'naive_cv') | 3 models 34.0 (2.5) | TabPFN-LR 17.4 (1.3) | TabPFN-XGB 23.9 (3.2) | XGB-LR 31.0 (2.3)
     chosen: {'LR': 13.5, 'XGB': 21.5, 'TabPFN': 65.0}
('foldwise', 'nested_cv') | 3 models 23.7 (2.3) | TabPFN-LR 11.6 (0.9) | TabPFN-XGB 15.4 (2.6) | XGB-LR 29.7 (2.0)
     chosen: {'LR': 9.8, 'XGB': 13.5, 'TabPFN': 76.7}
('holdout', '') | 3 models 38.8 (2.1) | TabPFN-LR 19.7 (1.3) | TabPFN-XGB 26.0 (2.4) | XGB-LR 33.4 (1.8)
     chosen: {'LR': 14.9, 'XGB': 22.6, 'TabPFN': 62.5}
pooled nested - naive wrong: -15.0 (0.9) ; nested - holdout: -14.3 (2.1)
foldwise nested - naive wrong: -10.3 (0.8) ; nested - holdout: -15.1 (1.7)
```
