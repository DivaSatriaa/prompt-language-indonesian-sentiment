"""Supervised baselines on the official NusaX-Senti Indonesian splits.

1. Classical baselines: Naive Bayes, linear SVM, and logistic regression on BoW or TF-IDF
   word unigrams and bigrams; tuned on validation (n = 100), trained on train (n = 500),
   and evaluated once on test (n = 400).
2. Paired comparison of each baseline with each LLM condition (P1) on the test split.
3. SVM learning curve across n = 25..600 labeled texts (20 stratified draws
   for each size below 600, and one fit on the full train + validation pool).

Outputs: hasil/main/baseline_*.csv
"""
import itertools
import json

import numpy as np
import pandas as pd
from scipy.stats import binomtest
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import StratifiedShuffleSplit
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC

OUT = "hasil/main/"
tr, va, te = (pd.read_csv(f"data/nusax_senti_id_{s}.csv") for s in ("train", "valid", "test"))
LAB = ["negative", "neutral", "positive"]


def vec(kind):
    kw = dict(lowercase=True, ngram_range=(1, 2), min_df=1)
    return CountVectorizer(**kw) if kind == "bow" else TfidfVectorizer(sublinear_tf=True, **kw)


def model(name, c):
    if name == "NB":
        return MultinomialNB(alpha=c)
    if name == "SVM":
        return LinearSVC(C=c, max_iter=20000)
    return LogisticRegression(C=c, max_iter=5000)


GRID = {"NB": [0.1, 0.3, 1.0], "SVM": [0.1, 0.3, 1, 3, 10], "LR": [0.3, 1, 3, 10, 30]}
rows, best = [], {}
for name, cs in GRID.items():
    cand = []
    for kind, c in itertools.product(["bow", "tfidf"], cs):
        v = vec(kind)
        X = v.fit_transform(tr.text)
        m = model(name, c).fit(X, tr.label)
        f = f1_score(va.label, m.predict(v.transform(va.text)), average="macro")
        cand.append((f, kind, c))
    f, kind, c = max(cand, key=lambda t: (t[0], t[1] == "tfidf", -t[2]))
    v = vec(kind)
    m = model(name, c).fit(v.fit_transform(tr.text), tr.label)
    pred = m.predict(v.transform(te.text))
    best[name] = pd.Series(pred, index=te.id.astype(str))
    pc = f1_score(te.label, pred, average=None, labels=LAB)
    rows.append(
        dict(
            model=name,
            features=kind,
            C_or_alpha=c,
            dev_macro_f1=round(f, 4),
            test_macro_f1=f1_score(te.label, pred, average="macro"),
            test_acc=accuracy_score(te.label, pred),
            f1_neg=pc[0],
            f1_neu=pc[1],
            f1_pos=pc[2],
        )
    )
res = pd.DataFrame(rows)
res.to_csv(OUT + "baseline_klasik.csv", index=False)
print(res.round(3))

# Paired comparison with LLM P1 conditions on the 400 test texts
recs = [json.loads(l) for l in open("hasil/hasil_utama.jsonl")]
llm = pd.DataFrame(recs)
llm = llm[(llm.parafrasa == "P1") & (llm.ulang == 0)]
gold = te.set_index(te.id.astype(str)).label
rng = np.random.default_rng(2026)


def mf1(y, p):
    return f1_score(y, p, average="macro", labels=LAB)


out = []
for (mod, kon), g in llm.groupby(["model", "kondisi"]):
    g = g.drop_duplicates("id").set_index("id").reindex(gold.index)
    pl = g.prediksi.fillna("invalid").astype(str).values
    for bname, bp in best.items():
        pb = bp.reindex(gold.index).values
        y = gold.values
        cl, cb = pl == y, pb == y
        b, c = int((cl & ~cb).sum()), int((~cl & cb).sum())
        p = binomtest(b, b + c, 0.5).pvalue if b + c else 1.0
        d = mf1(y, pl) - mf1(y, pb)
        boots = []
        for _ in range(2000):
            s = rng.integers(0, len(y), len(y))
            boots.append(mf1(y[s], pl[s]) - mf1(y[s], pb[s]))
        lo, hi = np.percentile(boots, [2.5, 97.5])
        out.append(
            dict(
                model=mod,
                kondisi=kon,
                baseline=bname,
                f1_llm=mf1(y, pl),
                f1_base=mf1(y, pb),
                delta=d,
                ik_bawah=lo,
                ik_atas=hi,
                b=b,
                c=c,
                p_mcnemar=p,
            )
        )
cmp = pd.DataFrame(out)
cmp.to_csv(OUT + "baseline_vs_llm_P1.csv", index=False)
print(cmp.round(3).to_string())

# Learning curve with the selected SVM configuration
svm_row = res[res.model == "SVM"].iloc[0]
pool = pd.concat([tr, va], ignore_index=True)
lc = []
for n in [25, 50, 100, 150, 200, 300, 400, 500, 600]:
    scores = []
    reps = 1 if n == len(pool) else 20
    for r in range(reps):
        if n == len(pool):
            sub = pool
        else:
            sss = StratifiedShuffleSplit(n_splits=1, train_size=n, random_state=r)
            i, _ = next(sss.split(pool.text, pool.label))
            sub = pool.iloc[i]
        v = vec(svm_row.features)
        m = model("SVM", svm_row.C_or_alpha).fit(v.fit_transform(sub.text), sub.label)
        scores.append(mf1(te.label.values, m.predict(v.transform(te.text))))
    lc.append(
        dict(
            n_label=n,
            macro_f1_mean=np.mean(scores),
            macro_f1_min=np.min(scores),
            macro_f1_max=np.max(scores),
            reps=reps,
        )
    )
lc = pd.DataFrame(lc)
lc.to_csv(OUT + "baseline_kurva_belajar_svm.csv", index=False)
print(lc.round(3))
