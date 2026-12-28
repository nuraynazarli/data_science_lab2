"""Builds the LaTeX tables of the DS Lab II report from the notebook outputs (outputs/*.csv)."""
import sys, os, pandas as pd
OUT, TAB = sys.argv[1], sys.argv[2]
os.makedirs(TAB, exist_ok=True)
rd = lambda f: pd.read_csv(os.path.join(OUT, f + ".csv"))
DS = {"SAF (EN)": "SAF", "Mohler (EN)": "Mohler", "SciEntsBank (EN)": "SciEntsBank", "SAF-DE (DE)": "SAF-DE", "EngSAF (EN)": "EngSAF"}
SP = {"Unseen answers": "UA", "Unseen questions": "UQ", "Unseen domains": "UD"}
ORDER = [("SAF (EN)", "Unseen answers"), ("SAF (EN)", "Unseen questions"), ("Mohler (EN)", "Unseen answers"),
         ("Mohler (EN)", "Unseen questions"), ("SciEntsBank (EN)", "Unseen answers"), ("SciEntsBank (EN)", "Unseen questions"),
         ("SciEntsBank (EN)", "Unseen domains"), ("SAF-DE (DE)", "Unseen answers"), ("SAF-DE (DE)", "Unseen questions"),
         ("EngSAF (EN)", "Unseen answers"), ("EngSAF (EN)", "Unseen questions")]
lab = lambda d, s: f"{DS[d]} {SP[s]}"
f3 = lambda x: "--" if pd.isna(x) else f"{x:.3f}"
def sgn(x):
    return ("$+$" if x >= 0 else "$-$") + f"{abs(x):.3f}"
def save(name, body):
    open(os.path.join(TAB, name + ".tex"), "w").write(body)

# per-test-set QWK of every system (appendix)
m = rd("table_metrics_per_testset")
mean_all = rd("table1_metrics_mean_all").set_index("System").QWK
systems = list(dict.fromkeys(m.System))
short = {s: s.replace(" (LLM judge)", "").replace(" · ", " ").replace("FT on human scores", "FT").replace("KD from judge", "KD").replace("Zero-shot", "ZS") for s in systems}
cols = "l" + "r" * len(ORDER) + "r"
L = [r"\begin{tabular}{" + cols + "}", r"\toprule",
     "System & " + " & ".join(r"\rotatebox{90}{" + lab(d, s) + "}" for d, s in ORDER) + r" & \rotatebox{90}{Mean} \\", r"\midrule"]
for i, sname in enumerate(systems):
    r = m[m.System == sname].set_index(["Dataset", "Split"]).QWK
    vals = [r.get((d, s)) for d, s in ORDER]
    L.append(short[sname] + " & " + " & ".join(f3(v) for v in vals) + f" & \\textbf{{{f3(mean_all[sname])}}} \\\\")
    if i + 1 < len(systems) and sname.split(" · ")[-1] != systems[i + 1].split(" · ")[-1] and ("·" in systems[i + 1]):
        L.append(r"\midrule")
L += [r"\bottomrule", r"\end{tabular}"]
save("per_testset_qwk", "\n".join(L))

# learning curve (Qwen3-4B), unrounded values, with KD and judge
lc = rd("table_learning_curve")
judge = m[m.System == "Qwen3-14B (LLM judge)"].set_index(["Dataset", "Split"]).QWK
B = ["4", "10", "50", "200", "500", "all"]
L = [r"\begin{tabular}{lrrrrrrrr}", r"\toprule",
     r"Test set & 4 & 10 & 50 & 200 & 500 & All & KD & Judge \\", r"\midrule"]
for d, s in ORDER:
    x = lc[(lc.Dataset == d) & (lc.Split == s)]
    ft = x[x.arm == "FT on human scores"].set_index("budget").QWK
    kd = x[(x.arm == "KD from judge") & (x.budget == "all")].QWK.iloc[0]
    j = judge[(d, s)]
    cells = []
    for b in B:
        v = ft[b]
        cells.append(r"\textbf{" + f3(v) + "}" if b == "500" else f3(v))
    L.append(lab(d, s) + " & " + " & ".join(cells) + f" & {f3(kd)} & {f3(j)} \\\\")
L += [r"\bottomrule", r"\end{tabular}"]
save("learning_curve", "\n".join(L))

# 500 answers vs KD and judge (differences)
L = [r"\begin{tabular}{lrrr}", r"\toprule", r"Test set & FT (500) & FT $-$ KD & FT $-$ judge \\", r"\midrule"]
nk = nj = tk = tj = 0
for d, s in ORDER:
    x = lc[(lc.Dataset == d) & (lc.Split == s)]
    ft = x[(x.arm == "FT on human scores") & (x.budget == "500")].QWK.iloc[0]
    kd = x[(x.arm == "KD from judge") & (x.budget == "all")].QWK.iloc[0]
    j = judge[(d, s)]
    L.append(f"{lab(d, s)} & {f3(ft)} & {sgn(ft - kd)} & {sgn(ft - j)} \\\\")
L += [r"\bottomrule", r"\end{tabular}"]
save("budget500", "\n".join(L))

# FT - KD per test set
t = rd("table_FT_vs_KD_per_testset")
L = [r"\begin{tabular}{lrrr}", r"\toprule", r"Test set & $\Delta$ QWK (FT $-$ KD) & 95\% CI & $p$ (Holm) \\", r"\midrule"]
for _, r in t.iterrows():
    d, s = r["Test set"].split(" · ")
    p = "$<$0.001" if r["p (Holm)"] < 0.001 else f"{r['p (Holm)']:.3f}"
    L.append(f"{lab(d, s)} & {sgn(r['Δ QWK (FT − KD)'])} & [{r['CI low']:.3f}, {r['CI high']:.3f}] & {p} \\\\")
L += [r"\bottomrule", r"\end{tabular}"]
save("ft_vs_kd", "\n".join(L))

# model size
z = rd("table_model_size")
L = [r"\begin{tabular}{lrccc}", r"\toprule", r"Model & Params (B) & Zero-shot & KD from judge & FT on human scores \\", r"\midrule"]
for mod, g in z.groupby("Model", sort=False):
    g = g.set_index("Setting")
    c = lambda st: (f"{g.loc[st,'Mean QWK']:.3f} [{g.loc[st,'CI low']:.3f}, {g.loc[st,'CI high']:.3f}]" if st in g.index else "not run")
    L.append(f"{mod} & {g['Params (B)'].iloc[0]:.1f} & {c('Zero-shot')} & {c('KD from judge')} & {c('FT on human scores')} \\\\")
L += [r"\bottomrule", r"\end{tabular}"]
save("model_size", "\n".join(L))

# label distribution (EDA: human labels) and error analysis (all systems)
ld = rd("table_error_label_distribution")
L = [r"\begin{tabular}{lrrr|rrr|rrr}", r"\toprule",
     r" & \multicolumn{3}{c|}{Teachers} & \multicolumn{3}{c|}{Qwen3-14B judge} & \multicolumn{3}{c}{FT students} \\",
     r"Dataset & inc. & part. & corr. & inc. & part. & corr. & inc. & part. & corr. \\", r"\midrule"]
pc = lambda v: f"{100*v:.0f}"
for d in DS:
    row = [DS[d]]
    for sname in ["Human", "Qwen3-14B (LLM judge)", "Students · FT on human scores"]:
        r = ld[(ld.Dataset == d) & (ld.System == sname)].iloc[0]
        row += [pc(r.incorrect), pc(r.partial), pc(r.correct)]
    L.append(" & ".join(row) + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
save("label_distribution", "\n".join(L))

# bias of the judge / KD / FT
eb = rd("table_error_bias")
L = [r"\begin{tabular}{lrrrr}", r"\toprule", r"Test set & Qwen3-14B & Phi-4 & KD students & FT students \\", r"\midrule"]
for d, s in ORDER:
    x = eb[(eb.Dataset == d) & (eb.Split == s)].set_index("System")
    v = [x.loc[k, "bias"] for k in ["Qwen3-14B (LLM judge)", "Phi-4 (LLM judge)", "Students · KD from judge", "Students · FT on human scores"]]
    L.append(lab(d, s) + " & " + " & ".join(sgn(a) for a in v) + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
save("bias", "\n".join(L))

# UA -> UQ gap
g = rd("table_error_ua_uq_gap")
L = [r"\begin{tabular}{lcccc}", r"\toprule", r"Dataset & Zero-shot & LLM judge & KD from judge & FT on human scores \\", r"\midrule"]
for d in DS:
    x = g[g.Dataset == d].set_index("setting")
    c = lambda st: f"{x.loc[st,'Unseen answers']:.2f} $\\rightarrow$ {x.loc[st,'Unseen questions']:.2f}"
    L.append(DS[d] + " & " + " & ".join(c(st) for st in ["Zero-shot", "LLM judge", "KD from judge", "FT on human scores"]) + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
save("ua_uq", "\n".join(L))

# compute cost
cc = rd("table_cost_compute")
L = [r"\begin{tabular}{lrrrr}", r"\toprule", r"System & ms / answer & Peak GPU (GB) & \$ / 1,000 answers & Training (min) \\", r"\midrule"]
for _, r in cc.iterrows():
    tr = "--" if r["train min / run"] == 0 else f"{r['train min / run']:.0f}"
    L.append(f"{short.get(r.System, r.System)} & {r['ms / answer']:.0f} & {r['Peak GPU memory (GB)']:.1f} & {r['$ / 1000 answers']:.4f} & {tr} \\\\")
L += [r"\bottomrule", r"\end{tabular}"]
save("cost_compute", "\n".join(L))
print("tables written to", TAB)

# teachers' grade distribution (EDA)
L = [r"\begin{tabular}{lrrr}", r"\toprule", r"Dataset & Incorrect & Partial & Correct \\", r"\midrule"]
for d in DS:
    r = ld[(ld.Dataset == d) & (ld.System == "Human")].iloc[0]
    L.append(f"{DS[d]} & {pc(r.incorrect)}\\% & {pc(r.partial)}\\% & {pc(r.correct)}\\% \\\\")
L += [r"\bottomrule", r"\end{tabular}"]
save("teacher_labels", "\n".join(L))
