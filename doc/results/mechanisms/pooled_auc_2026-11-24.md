# Pooled against fold-wise AUC of 5-fold CV (plain LR, C = 1)

1080 samples (3 rules x 3 rates x 3 sample sizes x seeds, no noise columns). 'pooling effect' = pooled out-of-fold AUC minus the mean of the five fold AUCs; 'pooled error' and 'fold-wise error' = each estimate minus the mean true AUC of the five fold models. Mean (SE).

| group | samples | pooling effect | pooled error | fold-wise error |
|---|---|---|---|---|
| all | 1080 | -0.0044 (0.0002) | -0.0069 (0.0014) | -0.0026 (0.0014) |
| n = 200 | 360 | -0.0068 (0.0005) | -0.0081 (0.0035) | -0.0014 (0.0035) |
| n = 500 | 360 | -0.0038 (0.0003) | -0.0085 (0.0017) | -0.0047 (0.0017) |
| n = 1000 | 360 | -0.0025 (0.0001) | -0.0041 (0.0011) | -0.0016 (0.0011) |
| rate = 0.05 | 360 | -0.0065 (0.0004) | -0.0119 (0.0034) | -0.0054 (0.0035) |
| rate = 0.25 | 360 | -0.0034 (0.0003) | -0.0055 (0.0016) | -0.0020 (0.0016) |
| rate = 0.5 | 360 | -0.0031 (0.0002) | -0.0034 (0.0014) | -0.0003 (0.0014) |
