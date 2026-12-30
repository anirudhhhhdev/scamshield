# Evidence for model 2.3.0 (classifier only, no rules)

## 5-fold cross-validation on the training data (cut-off 0.5, mean ± standard deviation)

| dataset | recall | precision | F1 | false alarms | ROC-AUC |
|---|---|---|---|---|---|
| reported_email | 0.980 ± 0.009 | 0.987 ± 0.003 | 0.984 ± 0.005 | 0.010 ± 0.002 | 0.998 ± 0.001 |
| reported_sms | 0.896 ± 0.006 | 0.987 ± 0.002 | 0.940 ± 0.004 | 0.127 ± 0.020 | 0.957 ± 0.004 |
| synthetic_in | 0.971 ± 0.029 | 0.936 ± 0.033 | 0.953 ± 0.024 | 0.084 ± 0.044 | 0.990 ± 0.009 |
| uci_sms_spam | 0.902 ± 0.021 | 0.921 ± 0.013 | 0.911 ± 0.013 | 0.011 ± 0.002 | 0.989 ± 0.006 |
| ushaar_ai_written | 0.977 ± 0.006 | 0.970 ± 0.007 | 0.973 ± 0.004 | 0.018 ± 0.004 | 0.998 ± 0.001 |

## Test splits (cut-off 0.352, chosen on validation)

### reported_sms_test

```
              precision    recall  f1-score   support

      normal      0.614     0.848     0.712        92
        scam      0.985     0.948     0.966       941

    accuracy                          0.939      1033
   macro avg      0.799     0.898     0.839      1033
weighted avg      0.952     0.939     0.943      1033
```

Confusion matrix (rows: truth normal, scam; columns: predicted normal, scam): [[78, 14], [49, 892]]

### reported_email_test

```
              precision    recall  f1-score   support

      normal      0.992     0.980     0.986       251
        scam      0.975     0.990     0.982       198

    accuracy                          0.984       449
   macro avg      0.984     0.985     0.984       449
weighted avg      0.985     0.984     0.984       449
```

Confusion matrix (rows: truth normal, scam; columns: predicted normal, scam): [[246, 5], [2, 196]]

### uci_test

```
              precision    recall  f1-score   support

      normal      0.993     0.984     0.988       678
        scam      0.892     0.948     0.919        96

    accuracy                          0.979       774
   macro avg      0.942     0.966     0.954       774
weighted avg      0.980     0.979     0.980       774
```

Confusion matrix (rows: truth normal, scam; columns: predicted normal, scam): [[667, 11], [5, 91]]
