#!/usr/bin/env bash
# Background run of grading_study.ipynb on the server.
#   bash run_server.sh            start (or continue) the whole study in the background; safe to log out / switch off your computer
#   bash run_server.sh status     progress, running workers, last log lines
#   bash run_server.sh log        follow the log live (Ctrl+C only stops watching, not the run)
#   bash run_server.sh stop       stop the run (finished jobs stay saved; start again to continue)
#   bash run_server.sh analysis   only redo the analysis (tables and figures) from the saved results
#   bash run_server.sh machine 1  this server runs share 1 of 2 (on the other server: machine 2; machine 0 = run everything here)
#   bash run_server.sh pack       zip this server's finished results -> results_pack.zip (to move them to the other server)
#   bash run_server.sh merge results_pack.zip   add the other server's finished results here (then: analysis)
# Optional: GPUS="0,1" bash run_server.sh   -> use only these GPUs (default: all GPUs)
set -uo pipefail
cd "$(dirname "$(readlink -f "$0")")"
DIR="$PWD"
mkdir -p logs results outputs
[ -f .venv/bin/activate ] && source .venv/bin/activate
export THESIS_DIR="$DIR"
export HF_HOME="${HF_HOME:-$DIR/hf_cache}"          # model downloads (about 110 GB in total)
export PYTHONUNBUFFERED=1
if [ -f machine.cfg ]; then read -r MACHINE N_MACHINES < machine.cfg; export MACHINE N_MACHINES; fi
KERNEL="thesis"
jupyter kernelspec list 2>/dev/null | grep -q "^ *$KERNEL " || KERNEL="python3"

running() { [ -f logs/run.pid ] && kill -0 "$(cat logs/run.pid)" 2>/dev/null; }

analysis() {
  echo "[$(date '+%F %T')] analysis started"
  papermill grading_study.ipynb grading_study_results.ipynb -k "$KERNEL" -p ROLE analysis --log-output \
      > logs/analysis.log 2>&1 && echo "[$(date '+%F %T')] analysis finished: grading_study_results.ipynb, outputs/" \
      || echo "[$(date '+%F %T')] analysis stopped with an error, see logs/analysis.log"
  jupyter nbconvert --to html grading_study_results.ipynb >/dev/null 2>&1 || true
}

case "${1:-start}" in
  start)
    if running; then echo "already running (pid $(cat logs/run.pid)); see: bash run_server.sh status"; exit 0; fi
    rm -f logs/run.pid
    setsid nohup bash "$DIR/run_server.sh" _run > logs/run.log 2>&1 < /dev/null &
    sleep 2
    echo "started in the background. You can log out now."
    echo "progress: bash run_server.sh status   |   live log: bash run_server.sh log"
    ;;
  _run)
    echo $$ > logs/run.pid                     # this shell leads its own process group (setsid)
    trap 'rm -f logs/run.pid' EXIT
    if [ -n "${GPUS:-}" ]; then IFS=',' read -ra IDS <<< "$GPUS"; else
      IDS=(); for i in $(seq 0 $(( $(nvidia-smi -L | wc -l) - 1 ))); do IDS+=("$i"); done; fi
    [ ${#IDS[@]} -eq 0 ] && { echo "no GPU found (nvidia-smi -L)"; exit 1; }
    export N_WORKERS=${#IDS[@]}
    echo "[$(date '+%F %T')] starting ${#IDS[@]} worker(s) on GPU(s): ${IDS[*]}"
    for k in "${!IDS[@]}"; do
      CUDA_VISIBLE_DEVICES="${IDS[$k]}" python -u run_worker.py "$k" > "logs/worker_$k.log" 2>&1 &
      sleep 20                                 # workers start one after the other
    done
    wait
    echo "[$(date '+%F %T')] all workers finished"
    analysis
    ;;
  analysis)
    if running; then echo "the study is still running; the analysis runs automatically at the end."; exit 0; fi
    setsid nohup bash "$DIR/run_server.sh" _analysis > logs/run_analysis.log 2>&1 < /dev/null &
    echo "analysis started in the background; when it is done: grading_study_results.ipynb and outputs/ (log: logs/analysis.log)"
    ;;
  _analysis)
    analysis
    ;;
  machine)
    M="${2:-}"; [[ "$M" =~ ^[0-2]$ ]] || { echo "usage: bash run_server.sh machine 1   (or 2; 0 = all jobs on this server)"; exit 1; }
    if [ "$M" = "0" ]; then rm -f machine.cfg; echo "this server runs all jobs"; else echo "$M 2" > machine.cfg
      echo "this server runs share $M of 2. Start (or restart) with: bash run_server.sh"; fi
    running && echo "note: a run is active; stop and start it again so that the new setting is used"
    ;;
  pack)
    python - <<'PY'
import glob, os, zipfile
files = glob.glob("results/*.csv") + [f for f in ["logs/job_times.csv"] if os.path.exists(f)]
with zipfile.ZipFile("results_pack.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in files:
        z.write(f, f.replace("logs/job_times.csv", "results_job_times.csv"))
print(f"results_pack.zip: {len(files)} files. Download it and upload it to the other server, then there: bash run_server.sh merge results_pack.zip")
PY
    ;;
  merge)
    F="${2:-results_pack.zip}"; [ -f "$F" ] || { echo "file not found: $F"; exit 1; }
    python - "$F" <<'PY'
import os, sys, zipfile
new = 0
with zipfile.ZipFile(sys.argv[1]) as z:
    for n in z.namelist():
        if n == "results_job_times.csv":
            continue
        elif n.startswith("results/") and n.endswith(".csv") and "/" not in n[8:]:
            if not os.path.exists(n):
                tmp = n + ".tmpmerge"
                with open(tmp, "wb") as fh:
                    fh.write(z.read(n))
                os.replace(tmp, n); new += 1
    if new and "results_job_times.csv" in z.namelist():        # job times only once (for the time estimate)
        with open("logs/job_times.csv", "ab") as fh:
            fh.write(z.read("results_job_times.csv"))
print(f"{new} new result files added (existing ones were kept). Now: bash run_server.sh analysis")
PY
    ;;
  status)
    [ -f machine.cfg ] && echo "this server: share $MACHINE of $N_MACHINES"
    if running; then echo "RUNNING (pid $(cat logs/run.pid))"; else echo "NOT RUNNING"; fi
    [ -f logs/progress.txt ] && cat logs/progress.txt
    for f in logs/worker_*.log; do [ -f "$f" ] && { echo "--- $f"; tail -n 4 "$f"; }; done
    nvidia-smi --query-gpu=index,name,utilization.gpu,memory.used,memory.total --format=csv,noheader 2>/dev/null
    ;;
  log)
    tail -n 30 -f logs/run.log logs/worker_*.log
    ;;
  stop)
    if running; then kill -TERM -- "-$(cat logs/run.pid)" 2>/dev/null; sleep 3; pkill -f "run_worker.py" 2>/dev/null
      echo "stopped. Finished jobs are saved; 'bash run_server.sh' continues where it stopped."
    else echo "not running"; fi
    rm -f logs/run.pid
    ;;
  *)
    echo "usage: bash run_server.sh [start|status|log|stop|analysis|machine N|pack|merge FILE]"
    ;;
esac
