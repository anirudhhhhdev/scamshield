# lodo_pairs

reported-sms-email plus AI-written Indian messages by another author (ushaar_ai_written), to teach the model what genuine bank, tax and courier messages look like.

Sizes: {'train': 23684, 'val': 3927, 'ushaar_all': 5644, 'n_features': 32000}

Threshold for each model chosen on the validation split; test metrics at that threshold.

## Test set `ushaar_all`

| model | P | R | F1 | ROC-AUC | PR-AUC | Brier | ECE | thr |
|---|---|---|---|---|---|---|---|---|
| logreg_cal | 0.543 | 0.975 | 0.697 | 0.9185 | 0.8724 | 0.1759 | 0.214 | 0.362 |

Full system (logreg_cal + rules): flag≥Suspicious P=0.574 R=0.976 F1=0.723; flag=Scam P=0.688 R=0.934 F1=0.792; verdicts {'Safe': 2074, 'Suspicious': 717, 'Scam': 2853}; abstention {'abstained': 1828, 'coverage': 0.6761, 'model_accuracy_on_covered': 0.7144}

## Operating points (chosen on val)

```
{
  "model_threshold": 0.3619,
  "suspicious_score": 41,
  "scam_score": 62,
  "uncertain_band": {
    "low": 0.0619,
    "high": 0.6619
  }
}
```

