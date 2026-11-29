"""Figure 4: learning curve of the TF-IDF SVM baseline vs. zero-shot LLMs (CAMP, P1) on the NusaX-Senti test split."""
import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

D = "hasil/analisis_revisi/"
lc = pd.read_csv(D + "baseline_kurva_belajar_svm.csv")
met = pd.read_csv(D + "metrik.csv")
def f1(m, k="CAMP"):
    r = met[(met.set == "uji400") & (met.m == m) & (met.parafrasa == "P1") & (met.kondisi == k)]
    return float(r.macro_f1.iloc[0])

plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 9, "axes.edgecolor": "#b9b8ad",
                     "axes.linewidth": 0.8, "xtick.color": "#4a4a4a", "ytick.color": "#4a4a4a"})
fig, ax = plt.subplots(figsize=(6.3, 3.4), dpi=600)
ax.fill_between(lc.n_label, lc.macro_f1_min, lc.macro_f1_max, color="#9aa0a6", alpha=0.25, lw=0,
                label="SVM, range over 20 draws")
ax.plot(lc.n_label, lc.macro_f1_mean, color="#4a4a4a", lw=2, marker="o", ms=4.5, mec="white", mew=0.8,
        label="SVM (TF-IDF), mean")
lines = [("Qwen3-4B, zero-shot", f1("Qwen3-4B"), "#2a72d4", "-"),
         ("Llama 3.1 8B, zero-shot", f1("Llama3.1-8B"), "#e8743b", "-"),
         ("Gemma 3 4B, zero-shot", f1("Gemma3-4B"), "#19a979", "-"),
         ("IndoBERT-Large fine-tuned on 500 texts (Winata et al.)", 0.902, "#4a4a4a", ":")]
for lab, y, c, ls in lines:
    ax.axhline(y, color=c, lw=1.6, ls=ls, label=f"{lab}: {y:.3f}")
ax.set_xlabel("Number of labeled training texts for the SVM", color="#4a4a4a")
ax.set_ylabel("Macro-F1 on the test split (n = 400)", color="#4a4a4a")
ax.set_xlim(0, 620); ax.set_ylim(0.40, 0.95)
ax.grid(axis="y", color="#e6e5df", lw=0.8); ax.set_axisbelow(True)
for s in ["top", "right"]: ax.spines[s].set_visible(False)
ax.legend(loc="lower right", fontsize=7.2, frameon=False, ncol=1)
fig.tight_layout()
import os; os.makedirs("gambar", exist_ok=True)
fig.savefig("gambar/fig2_kurva.png", dpi=600)
print("ok")
