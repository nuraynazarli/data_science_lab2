"""Runs the job part of grading_study.ipynb (everything up to the line '# END OF JOBS') as one worker.
Used by run_server.sh: one worker per GPU. Usage: python run_worker.py WORKER_ID"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
os.chdir(here)
os.environ.setdefault("THESIS_DIR", here)
nb = json.load(open(os.path.join(here, "grading_study.ipynb")))
g = {"__name__": "__main__", "display": print}
for cell in nb["cells"]:
    if cell["cell_type"] != "code":
        continue
    src = "".join(cell["source"])
    if "parameters" in cell.get("metadata", {}).get("tags", []):
        src += f"\nROLE = 'worker'\nWORKER_ID = {int(sys.argv[1]) if len(sys.argv) > 1 else 0}\n"
    src = "\n".join(l for l in src.splitlines() if not l.lstrip().startswith(("!", "%")))
    exec(compile(src, "grading_study.ipynb", "exec"), g)
    if "# END OF JOBS" in src:
        break
