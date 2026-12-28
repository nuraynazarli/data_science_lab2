# Small Language Models as Short-Answer Graders

Code, results and report for the DS Lab II project *"Small Language Models as Short-Answer Graders: Fine-Tuning on Teacher Scores versus Distillation from an LLM Judge"* (Nuray Nazarli, ELTE; supervisors Arafat Md Easin and Prof. Enamul Hoque Prince).

The study compares three ways to grade short student answers with small language models (SLMs):

| Setting | What the SLM learns from |
|---|---|
| Zero-shot | nothing (prompt only) |
| KD from judge (DS Lab I method) | grades of an LLM judge (Qwen3-14B) |
| FT on teacher scores (advanced method) | teacher scores |

- **Students:** Llama-3.2-3B-Instruct, Phi-4-mini-instruct, Qwen3-4B (size study: Qwen3 0.6B, 1.7B, 4B, 8B)
- **Judges:** Qwen3-14B (main judge, teacher for KD), Phi-4
- **Datasets:** SAF, Mohler, SciEntsBank, SAF-DE (German), EngSAF; 11 test sets (unseen answers, unseen questions, unseen domains)
- **Training:** QLoRA (4-bit, LoRA rank 16, alpha 32), 2 epochs, effective batch 16, 5 seeds (42–46)
- **Statistics:** question-level cluster bootstrap (B = 1000), Holm correction, mixed-effects model, dataset-level sign-flip test

**Main result:** FT on teacher scores beats KD by +0.072 QWK on average (95% CI 0.046–0.098, mixed-effects model, p < 0.001). With 500 teacher-graded answers, Qwen3-4B with FT scores above the 14B judge on 9 of 11 test sets.

## Repository layout

```
grading_study.ipynb     the whole study: data, prompts, training, grading, analysis
requirements.txt        Python packages (exact versions of the run)
setup_server.sh         one-time set-up: Python 3.12 venv (via uv), PyTorch for the GPU, packages
run_server.sh           runs the notebook in the background and manages the run
run_worker.py           one worker per GPU (called by run_server.sh)
data/engsaf/            place for the EngSAF files (not included, see below)
outputs/                result tables (CSV) and key_numbers.md of the reported run (figures: report/figures/)
report/                 LaTeX source of the final report (Overleaf project)
  scripts/gen_tables.py builds report/tables/*.tex from outputs/*.csv
```

## Environment

- NVIDIA GPU with at least 16 GB (the reported run used one V100 16 GB in fp16; on GPUs with bf16 support the notebook switches to bf16 automatically)
- About 150 GB of free disk (models about 110 GB)
- Internet access to huggingface.co (models and the public datasets)
- Software of the reported run: Python 3.12, PyTorch 2.14 (CUDA 12.6), Transformers 5.27.1, PEFT 0.22.0, bitsandbytes 0.51.0, Accelerate 1.16.0, Datasets 5.2.0

## How to reproduce

1. **EngSAF data.** EngSAF is licensed for academic use only and is not redistributed here. Obtain it from its authors and copy `train.csv`, `val.csv`, `unseen_answers.csv` and `unseen_question.csv` into `data/engsaf/`. The other four datasets are downloaded automatically.
2. **Set up (once):**
   ```bash
   bash setup_server.sh          # ends with "OK: the environment works"
   ```
3. **Run the study in the background:**
   ```bash
   bash run_server.sh            # start or continue; safe to log out
   bash run_server.sh status     # progress and last log lines
   bash run_server.sh log        # follow the log
   bash run_server.sh stop       # stop; finished jobs are kept
   ```
   Every finished job is saved as one CSV in `results/`, so a stopped run continues where it stopped. When all jobs are done, the analysis runs automatically.
4. **Analysis only** (tables and figures from the saved results, also while a run is still going):
   ```bash
   bash run_server.sh analysis   # writes grading_study_results.ipynb/.html and outputs/
   ```
5. **Report tables** from the outputs:
   ```bash
   python report/scripts/gen_tables.py outputs report/tables
   ```
   Then compile `report/main.tex` with pdfLaTeX (or upload the `report/` folder to Overleaf).

All settings (models, datasets, seeds, budgets, phases, cost assumptions) are in the `CONFIG` cell of the notebook. Every number used in the report is written to `outputs/key_numbers.md`.

## State of the reported run

481 of 970 planned jobs finished, none failed. Complete: main comparison with 5 seeds, learning curve for FT on all datasets, same-budget comparison for SAF (KD and hybrid below the full budget with 2 of 5 seeds), model size 0.6B–4B and 8B zero-shot. Not yet run: same-budget comparison on the other four datasets, Qwen3-8B with KD and FT, QLoRA vs LoRA. The cost analysis uses an assumed 30 s of teacher time per answer (`HUMAN_SEC_PER_ANSWER` in the notebook).

## Data licences

SAF and SAF-DE (Filighera et al., 2022), Mohler (Mohler et al., 2011), SciEntsBank (Dzikovska et al., 2013) and EngSAF (Aggarwal et al., 2024) keep their own licences. This repository contains only aggregate results, no answer texts from any dataset.
