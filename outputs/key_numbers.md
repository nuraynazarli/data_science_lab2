# Key numbers (2026-12-27 00:57)

Jobs finished: 481 of 970; failed: 0

## Main comparison (11 test sets; trained configurations: mean over seeds)

### Mean over all test sets (11 test sets)

| System | QWK | Exact acc. | Macro-F1 |
|---|---|---|---|
| Qwen3-14B (LLM judge) | 0.682 | 0.450 | 0.562 |
| Phi-4 (LLM judge) | 0.641 | 0.439 | 0.531 |
| Llama-3.2-3B · Zero-shot | 0.455 | 0.284 | 0.364 |
| Phi-4-mini · Zero-shot | 0.498 | 0.332 | 0.431 |
| Qwen3-4B · Zero-shot | 0.454 | 0.347 | 0.430 |
| Llama-3.2-3B · KD from judge | 0.678 | 0.471 | 0.574 |
| Phi-4-mini · KD from judge | 0.691 | 0.490 | 0.590 |
| Qwen3-4B · KD from judge | 0.709 | 0.487 | 0.591 |
| Llama-3.2-3B · FT on human scores | 0.745 | 0.634 | 0.717 |
| Phi-4-mini · FT on human scores | 0.765 | 0.648 | 0.729 |
| Qwen3-4B · FT on human scores | 0.784 | 0.655 | 0.748 |
- Zero-shot: QWK 0.454–0.498 (mean 0.469), exact acc. 0.284–0.347 (mean 0.321)
- KD from judge: QWK 0.678–0.709 (mean 0.693), exact acc. 0.471–0.490 (mean 0.483)
- FT on human scores: QWK 0.745–0.784 (mean 0.765), exact acc. 0.634–0.655 (mean 0.646)

### Mean over 4 main datasets (as Table 1 of the report) (9 test sets)

| System | QWK | Exact acc. | Macro-F1 |
|---|---|---|---|
| Qwen3-14B (LLM judge) | 0.709 | 0.416 | 0.554 |
| Phi-4 (LLM judge) | 0.641 | 0.386 | 0.499 |
| Llama-3.2-3B · Zero-shot | 0.490 | 0.241 | 0.347 |
| Phi-4-mini · Zero-shot | 0.522 | 0.284 | 0.428 |
| Qwen3-4B · Zero-shot | 0.457 | 0.300 | 0.418 |
| Llama-3.2-3B · KD from judge | 0.701 | 0.443 | 0.568 |
| Phi-4-mini · KD from judge | 0.714 | 0.463 | 0.583 |
| Qwen3-4B · KD from judge | 0.731 | 0.457 | 0.583 |
| Llama-3.2-3B · FT on human scores | 0.752 | 0.616 | 0.718 |
| Phi-4-mini · FT on human scores | 0.777 | 0.635 | 0.735 |
| Qwen3-4B · FT on human scores | 0.798 | 0.641 | 0.756 |
- Zero-shot: QWK 0.457–0.522 (mean 0.490), exact acc. 0.241–0.300 (mean 0.275)
- KD from judge: QWK 0.701–0.731 (mean 0.715), exact acc. 0.443–0.463 (mean 0.454)
- FT on human scores: QWK 0.752–0.798 (mean 0.776), exact acc. 0.616–0.641 (mean 0.631)

### Better / same / worse than the main judge (Holm p < 0.05)

- FT on human scores: better 13, same 20, worse 0 (of 33)
- KD from judge: better 1, same 32, worse 0 (of 33)
- Zero-shot: better 0, same 13, worse 20 (of 33)

### Retention (student / judge), mean per dataset

setting           FT on human scores  KD from judge  Zero-shot
Dataset                                                       
EngSAF (EN)                     1.31           1.08       0.71
Mohler (EN)                     1.14           0.98       0.56
SAF (EN)                        1.04           1.00       0.79
SAF-DE (DE)                     1.15           1.05       0.61
SciEntsBank (EN)                1.09           1.02       0.75

### German (SAF-DE)

- Unseen answers, LLM judge: QWK 0.68–0.78
- Unseen answers, Zero-shot: QWK 0.48–0.52
- Unseen answers, KD from judge: QWK 0.77–0.79
- Unseen answers, FT on human scores: QWK 0.87–0.90
- Unseen questions, LLM judge: QWK 0.26–0.47
- Unseen questions, Zero-shot: QWK 0.12–0.43
- Unseen questions, KD from judge: QWK 0.45–0.60
- Unseen questions, FT on human scores: QWK 0.46–0.65

### EngSAF

- Unseen answers, LLM judge: QWK 0.70–0.72
- Unseen answers, Zero-shot: QWK 0.30–0.41
- Unseen answers, KD from judge: QWK 0.66–0.69
- Unseen answers, FT on human scores: QWK 0.81–0.83
- Unseen questions, LLM judge: QWK 0.42–0.57
- Unseen questions, Zero-shot: QWK 0.29–0.46
- Unseen questions, KD from judge: QWK 0.49–0.53
- Unseen questions, FT on human scores: QWK 0.61–0.62

## Statistics

- Comparison: FT on human scores − KD from judge; pairs (test set × student): 33; pairs with Δ > 0: 32; test sets: 11; test sets: CI > 0: 10; test sets: CI < 0: 0; mean Δ QWK: 0.07196; CI low (bootstrap): 0.0623; CI high (bootstrap): 0.09101; p (bootstrap): 1.18e-23; mixed model Δ: 0.07196; mixed CI low: 0.04627; mixed CI high: 0.09765; p (mixed model): 4.005e-08; model: mixed model; datasets: 5; datasets with Δ > 0: 5; p (dataset sign-flip): 0.0625
- Comparison: KD from judge − Zero-shot; pairs (test set × student): 33; pairs with Δ > 0: 32; test sets: 11; test sets: CI > 0: 11; test sets: CI < 0: 0; mean Δ QWK: 0.2237; CI low (bootstrap): 0.1941; CI high (bootstrap): 0.248; p (bootstrap): 6.908e-55; mixed model Δ: 0.2237; mixed CI low: 0.1805; mixed CI high: 0.2669; p (mixed model): 3.392e-24; model: mixed model; datasets: 5; datasets with Δ > 0: 5; p (dataset sign-flip): 0.0625
- Comparison: KD from judge − LLM judge; pairs (test set × student): 33; pairs with Δ > 0: 16; test sets: 11; test sets: CI > 0: 1; test sets: CI < 0: 2; mean Δ QWK: 0.01066; CI low (bootstrap): -0.002048; CI high (bootstrap): 0.03566; p (bootstrap): 0.2816; mixed model Δ: 0.01066; mixed CI low: -0.01245; mixed CI high: 0.03377; p (mixed model): 0.3659; model: mixed model; datasets: 5; datasets with Δ > 0: 4; p (dataset sign-flip): 0.1875
- Comparison: FT on human scores − LLM judge; pairs (test set × student): 33; pairs with Δ > 0: 32; test sets: 11; test sets: CI > 0: 8; test sets: CI < 0: 0; mean Δ QWK: 0.08263; CI low (bootstrap): 0.06698; CI high (bootstrap): 0.12; p (bootstrap): 1.522e-09; mixed model Δ: 0.08263; mixed CI low: 0.05216; mixed CI high: 0.1131; p (mixed model): 1.059e-07; model: mixed model; datasets: 5; datasets with Δ > 0: 5; p (dataset sign-flip): 0.0625
- Comparison: per question: FT vs. KD error (descriptive); questions FT better: 300; questions KD better: 98; p (sign test): 6.369e-25
- Comparison: Friedman, all systems (descriptive); test sets: 11; statistic: 85.6; p: 3.969e-14

## Learning curve (see table_same_budget.csv and table_crossover_budget.csv)

 Student  Dataset            Split FT ≥ KD from budget FT significantly > KD from budget  budgets tested
Qwen3-4B SAF (EN)   Unseen answers   200 (200 answers)                 500 (500 answers)               7
Qwen3-4B SAF (EN) Unseen questions  all (1700 answers)                all (1700 answers)               7

## Cost

Human grading: 30 s per answer (ASSUMED (30 s per answer; measure it, see above)), $20/h; GPU $0.35/h

- Llama-3.2-3B · Zero-shot: $0.0056 per 1000 answers, 58 ms per answer
- Phi-4-mini · Zero-shot: $0.0068 per 1000 answers, 70 ms per answer
- Qwen3-4B · Zero-shot: $0.0084 per 1000 answers, 86 ms per answer
- Llama-3.2-3B · KD from judge: $0.0157 per 1000 answers, 161 ms per answer
- Phi-4-mini · KD from judge: $0.0163 per 1000 answers, 167 ms per answer
- Phi-4-mini · FT on human scores: $0.0170 per 1000 answers, 175 ms per answer
- Llama-3.2-3B · FT on human scores: $0.0172 per 1000 answers, 177 ms per answer
- Qwen3-4B · KD from judge: $0.0233 per 1000 answers, 240 ms per answer
- Qwen3-4B · FT on human scores: $0.0248 per 1000 answers, 256 ms per answer
- Phi-4 (LLM judge): $0.1067 per 1000 answers, 1097 ms per answer
- Qwen3-14B (LLM judge): $0.1218 per 1000 answers, 1253 ms per answer

Total cost (all datasets):
                     Strategy  human-graded answers  human $  compute $ (one-off)  one-off $  $ per new answer    QWK  break-even vs judge (answers)
               LLM judge only                 264.2  44.0333               0.0000    44.0333            0.0001 0.6821                            NaN
                   KD student                 264.2  44.0333               0.4091    44.4424            0.0000 0.6928                      3955.4201
FT student (all human grades)                1659.4 276.5667               0.1991   276.7658            0.0000 0.7647                   2278641.7680

Total cost (datasets with a learning curve):
                        Strategy  human-graded answers  human $  compute $ (one-off)  one-off $  $ per new answer    QWK  break-even vs judge (answers)
                  LLM judge only                 104.0  17.3333               0.0000    17.3333            0.0001 0.6821                            NaN
                      KD student                 104.0  17.3333               0.4142    17.7476            0.0000 0.6928                      4004.9609
   FT student (all human grades)                1700.0 283.3333               0.1991   283.5324            0.0000 0.7647                   2606307.9537
FT student, smallest budget ≥ KD                 500.0  83.3333               0.0586    83.3919            0.0000 0.8543                    646767.5726

