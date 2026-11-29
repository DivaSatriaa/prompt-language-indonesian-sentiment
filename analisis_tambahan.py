"""Additional analyses for the MATRIK version (P1, test split unless stated).
1. Agreement between prompt languages within each model: share of texts with the same label and Cohen's kappa.
2. Distribution of predicted labels per model and condition.
3. Exploratory prompt-language ensemble: majority vote over ID, EN and CAMP for each model (ties -> CAMP),
   on the test split and on the 600 replication texts, with a paired McNemar test against CAMP.
"""
import json, numpy as np, pandas as pd
from sklearn.metrics import f1_score, cohen_kappa_score
from scipy.stats import binomtest

OUT = "hasil/analisis_revisi/"
LAB = ["negative", "neutral", "positive"]

def load(path):
    df = pd.DataFrame([json.loads(l) for l in open(path)])
    df = df[df.get("ulang", 0) == 0] if "ulang" in df else df
    return df.drop_duplicates(["id", "model", "kondisi", "parafrasa"])

main = load("hasil/hasil_utama.jsonl"); rep = load("hasil/tambahan_600.jsonl")
NAMES = {"qwen3:4b-instruct-2507-q4_K_M": "Qwen3-4B", "gemma3:4b": "Gemma 3 4B",
         "llama3.2:3b-instruct-q4_K_M": "Llama 3.2 3B", "llama3.1:8b-instruct-q4_K_M": "Llama 3.1 8B"}

def wide(df, model, var):
    g = df[(df.model == model) & (df.parafrasa == var)]
    w = g.pivot(index="id", columns="kondisi", values="prediksi").fillna("invalid")
    gold = g.drop_duplicates("id").set_index("id").label_benar.reindex(w.index)
    return w, gold

def mf1(y, p): return f1_score(y, p, average="macro", labels=LAB)

agree, dist, ens = [], [], []
for m, name in NAMES.items():
    w, gold = wide(main, m, "P1")
    for a, b in [("ID", "EN"), ("ID", "CAMP"), ("EN", "CAMP")]:
        agree.append(dict(model=name, pair=f"{a}-{b}", same=(w[a] == w[b]).mean(),
                          kappa=cohen_kappa_score(w[a], w[b])))
    for k in ["ID", "EN", "CAMP"]:
        vc = w[k].value_counts()
        dist.append(dict(model=name, kondisi=k, **{l: int(vc.get(l, 0)) for l in LAB + ["invalid"]}))
    for setname, df in [("test400", main), ("rep600", rep)]:
        for var in ["P1", "P2"]:
            w, gold = wide(df, m, var)
            def vote(r):
                vals = [r["ID"], r["EN"], r["CAMP"]]
                for v in set(vals):
                    if vals.count(v) >= 2 and v != "invalid": return v
                return r["CAMP"]
            v = w.apply(vote, axis=1)
            cv, cc = (v == gold), (w["CAMP"] == gold)
            b, c = int((cv & ~cc).sum()), int((~cv & cc).sum())
            ens.append(dict(set=setname, variant=var, model=name, f1_vote=mf1(gold, v), f1_camp=mf1(gold, w["CAMP"]),
                            f1_best_single=max(mf1(gold, w[k]) for k in ["ID", "EN", "CAMP"]),
                            b=b, c=c, p=binomtest(b, b + c, 0.5).pvalue if b + c else 1.0))
pd.DataFrame(agree).to_csv(OUT + "kesepakatan_bahasa_P1.csv", index=False)
pd.DataFrame(dist).to_csv(OUT + "distribusi_prediksi_P1.csv", index=False)
pd.DataFrame(ens).to_csv(OUT + "ensemble_bahasa.csv", index=False)
print(pd.DataFrame(agree).round(3).to_string()); print(pd.DataFrame(dist).to_string()); print(pd.DataFrame(ens).round(3).to_string())
