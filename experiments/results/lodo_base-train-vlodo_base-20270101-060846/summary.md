# lodo_base

reported-sms-email plus AI-written Indian messages by another author (ushaar_ai_written), to teach the model what genuine bank, tax and courier messages look like.

Sizes: {'train': 21955, 'val': 3754, 'ushaar_all': 5644, 'n_features': 32000}

Threshold for each model chosen on the validation split; test metrics at that threshold.

## Test set `ushaar_all`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| logreg_cal | 0.486 | 0.987 | 0.651 | 0.9004 | 0.8418 | 0.1923 | 0.2286 | 0.275 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.555 R=0.977 F1=0.708; flag=Scam P=0.650 R=0.942 F1=0.769; verdicts {'Safe': 1949, 'Suspicious': 651, 'Scam': 3044}; abstention {'abstained': 2027, 'coverage': 0.6409, 'model_accuracy_on_covered': 0.6055}

## Operating points (chosen on val)

```
{
  "model_threshold": 0.2747,
  "suspicious_score": 42,
  "scam_score": 60,
  "uncertain_band": {
    "low": 0.0,
    "high": 0.5747
  }
}
```

