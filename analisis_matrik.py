"""
Analisis tiga run tambahan versi MATRIK (few-shot, Qwen3-8B, SmSA) dengan statistik yang sama
seperti analisis_revisi.py (macro-F1, bootstrap 10.000, McNemar eksak + Holm, Cochran's Q).

Pakai (dari folder penelitian_bahasa_prompt, setelah analisis_revisi.py ada di folder yang sama):
    python3 analisis_matrik.py
Masukan: hasil/hasil_utama.jsonl, hasil/tambahan_fewshot.jsonl, hasil/tambahan_qwen3_8b.jsonl, hasil/tambahan_smsa.jsonl
Keluaran: hasil/analisis_matrik/*.csv
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest

import analisis_revisi as A

A.NAMA["qwen3:8b"] = "Qwen3-8B"
H = Path(__file__).parent / "hasil"
OUT = H / "analisis_matrik"


def muat(nama):
    d = pd.DataFrame([json.loads(l) for l in open(H / nama, encoding="utf-8") if l.strip()])
    d = d.drop_duplicates(["model", "kondisi", "parafrasa", "id", "ulang"] if "ulang" in d else ["model", "kondisi", "parafrasa", "id"])
    if "ulang" in d:
        d = d[d["ulang"].fillna(0) == 0]
    d["id"] = d["id"].astype(str)
    d["m"] = d["model"].map(A.NAMA).fillna(d["model"])
    d["pred"] = d["prediksi"].fillna("invalid")
    d["benar"] = d["pred"] == d["label_benar"]
    return d


def metrik(d, kel):
    out = []
    for kunci, g in d.groupby(kel):
        g = g.sort_values("id")
        y, p = A.kode(g["label_benar"]), A.kode(g["pred"])
        mf, f = A.macro_f1(y, p)
        bs = A.macro_f1_batch(y[A.indeks_bootstrap(len(y))], p[A.indeks_bootstrap(len(y))])
        v = p != 3
        out.append(dict(zip(kel, kunci)) | {
            "n": len(g), "macro_f1": mf, "ik_bawah": np.percentile(bs, 2.5), "ik_atas": np.percentile(bs, 97.5),
            "akurasi": float((y == p).mean()), "tidak_valid": int((p == 3).sum()),
            "f1_negative": f[0], "f1_neutral": f[1], "f1_positive": f[2],
            "macro_f1_valid_saja": A.macro_f1(y[v], p[v])[0] if v.any() else np.nan,
            "pred_negative": int((p == 0).sum()), "pred_neutral": int((p == 1).sum()), "pred_positive": int((p == 2).sum()),
            "token_prompt": g["token_prompt"].mean(), "detik": g["waktu_detik"].mean()})
    return pd.DataFrame(out)


def banding(ya, pa, pb):
    """a minus b, paired: McNemar eksak pada benar/salah + bootstrap 95% CI untuk selisih macro-F1."""
    ba, bb = pa == ya, pb == ya
    n10, n01 = int((ba & ~bb).sum()), int((~ba & bb).sum())
    pv = binomtest(n10, n10 + n01, 0.5).pvalue if n10 + n01 else 1.0
    ix = A.indeks_bootstrap(len(ya))
    ds = A.macro_f1_batch(ya[ix], pa[ix]) - A.macro_f1_batch(ya[ix], pb[ix])
    return {"delta_macro_f1": A.macro_f1(ya, pa)[0] - A.macro_f1(ya, pb)[0], "ik_bawah": np.percentile(ds, 2.5),
            "ik_atas": np.percentile(ds, 97.5), "delta_akurasi_pp": (ba.mean() - bb.mean()) * 100,
            "b": n10, "c": n01, "p_mcnemar": pv}


def vektor(g, ids):
    s = g.set_index("id").loc[ids]
    return A.kode(s["label_benar"]), A.kode(s["pred"])


def antar_bahasa(d, kel):
    rows = []
    for kunci, g in d.groupby(kel):
        ids = sorted(set(g["id"]))
        hs = []
        for a, b in A.PASANGAN:
            ya, pa = vektor(g[g.kondisi == a], ids); _, pb = vektor(g[g.kondisi == b], ids)
            hs.append(dict(zip(kel, kunci)) | {"pasangan": f"{a}-{b}"} | banding(ya, pa, pb))
        for h, p in zip(hs, A.holm([h["p_mcnemar"] for h in hs])):
            h["p_holm"] = p
        gg = g.copy(); gg["id"] = pd.factorize(gg["id"])[0]
        q, pq = A.cochran_q(gg)
        for h in hs:
            h["cochran_q"], h["p_cochran"] = q, pq
        rows += hs
    return pd.DataFrame(rows)


def main():
    OUT.mkdir(exist_ok=True)
    U = muat("hasil_utama.jsonl"); U = U[U.parafrasa == "P1"]
    FS = muat("tambahan_fewshot.jsonl"); Q8 = muat("tambahan_qwen3_8b.jsonl"); SM = muat("tambahan_smsa.jsonl")
    for nama, d, n in [("fewshot", FS, 400), ("qwen8b", Q8, 400), ("smsa", SM, 490)]:
        c = d.groupby(["m", "kondisi", "parafrasa"]).size()
        assert (c == n).all(), f"{nama}: jumlah baris per sel tidak {n}"
    dig = U.groupby("m")["digest"].first()
    for m, g in FS.groupby("m"):
        assert g["digest"].iloc[0] == dig[m], f"digest {m} few-shot beda dengan run utama"
    for m, g in SM.groupby("m"):
        assert g["digest"].iloc[0] == dig[m], f"digest {m} SmSA beda dengan run utama"

    kel = ["m", "parafrasa", "kondisi"]
    # 1. few-shot
    metrik(FS, kel).to_csv(OUT / "fewshot_metrik.csv", index=False)
    antar_bahasa(FS, ["m", "parafrasa"]).to_csv(OUT / "fewshot_antar_bahasa.csv", index=False)
    rows = []
    for m in A.URUT_MODEL:
        hs = []
        for k in A.KONDISI:
            g1, g0 = FS[(FS.m == m) & (FS.kondisi == k)], U[(U.m == m) & (U.kondisi == k)]
            ids = sorted(set(g1.id))
            y, p1 = vektor(g1, ids); _, p0 = vektor(g0, ids)
            hs.append({"m": m, "kondisi": k} | banding(y, p1, p0))
        for h, p in zip(hs, A.holm([h["p_mcnemar"] for h in hs])):
            h["p_holm"] = p
        rows += hs
    pd.DataFrame(rows).to_csv(OUT / "fewshot_vs_zeroshot_P1.csv", index=False)
    # bentuk keluaran tidak valid few-shot
    inv = FS[~FS.valid].copy()
    inv["bentuk"] = np.select([inv.keluaran_mentah.str.strip().eq("n"),
                               inv.keluaran_mentah.str.lstrip().str.startswith("- positive"),
                               inv.keluaran_mentah.str.startswith("positive\nneutral\nnegative")],
                              ["huruf n saja", "mengulang daftar label K2", "mengulang tiga label lalu label"], "lainnya")
    inv.groupby(["m", "kondisi", "bentuk"]).size().rename("n").reset_index().to_csv(OUT / "fewshot_bentuk_tidak_valid.csv", index=False)

    # 2. Qwen3-8B
    metrik(Q8, kel).to_csv(OUT / "qwen8b_metrik.csv", index=False)
    antar_bahasa(Q8, ["m", "parafrasa"]).to_csv(OUT / "qwen8b_antar_bahasa.csv", index=False)
    U2 = muat("hasil_utama.jsonl")
    rows = []
    for pf in ["P1", "P2"]:
        hs = []
        for k in A.KONDISI:
            g8, g4 = Q8[(Q8.parafrasa == pf) & (Q8.kondisi == k)], U2[(U2.m == "Qwen3-4B") & (U2.parafrasa == pf) & (U2.kondisi == k)]
            ids = sorted(set(g8.id)); y, p8 = vektor(g8, ids); _, p4 = vektor(g4, ids)
            hs.append({"parafrasa": pf, "kondisi": k} | banding(y, p8, p4))
        for h, p in zip(hs, A.holm([h["p_mcnemar"] for h in hs])):
            h["p_holm"] = p
        rows += hs
    pd.DataFrame(rows).to_csv(OUT / "qwen8b_vs_qwen4b.csv", index=False)
    # kesepakatan label antar bahasa (Qwen3-8B P1)
    w = Q8[Q8.parafrasa == "P1"].pivot(index="id", columns="kondisi", values="pred")
    pd.DataFrame([{"pasangan": f"{a}-{b}", "sama": float((w[a] == w[b]).mean())} for a, b in A.PASANGAN]).to_csv(OUT / "qwen8b_kesepakatan_P1.csv", index=False)

    # 3. SmSA
    metrik(SM, kel).to_csv(OUT / "smsa_metrik.csv", index=False)
    antar_bahasa(SM, ["m", "parafrasa"]).to_csv(OUT / "smsa_antar_bahasa.csv", index=False)
    # 5. Qwen3-8B lengkap (P3, FS3, SmSA) dan ablasi bahasa label (IDL)
    QL = muat("tambahan_qwen3_8b_lengkap.jsonl")
    assert len(QL) == 3870 and (QL.digest == Q8.digest.iloc[0]).all()
    Q8all = pd.concat([Q8, QL[QL.split == "test"]])
    metrik(Q8all, kel).to_csv(OUT / "qwen8b_semua_metrik.csv", index=False)
    antar_bahasa(Q8all, ["m", "parafrasa"]).to_csv(OUT / "qwen8b_semua_antar_bahasa.csv", index=False)
    Q8s = QL[QL.split == "smsa_test"]
    metrik(Q8s, kel).to_csv(OUT / "qwen8b_smsa_metrik.csv", index=False)
    antar_bahasa(Q8s, ["m", "parafrasa"]).to_csv(OUT / "qwen8b_smsa_antar_bahasa.csv", index=False)
    hs = []
    for k in A.KONDISI:
        g1, g0 = Q8all[(Q8all.parafrasa == "FS3") & (Q8all.kondisi == k)], Q8all[(Q8all.parafrasa == "P1") & (Q8all.kondisi == k)]
        ids = sorted(set(g1.id)); y, p1 = vektor(g1, ids); _, p0 = vektor(g0, ids)
        hs.append({"m": "Qwen3-8B", "kondisi": k} | banding(y, p1, p0))
    for h, pp in zip(hs, A.holm([h["p_mcnemar"] for h in hs])):
        h["p_holm"] = pp
    pd.DataFrame(hs).to_csv(OUT / "qwen8b_fewshot_vs_zeroshot_P1.csv", index=False)

    L = muat("tambahan_label_id.jsonl")
    assert len(L) == 2000
    metrik(L, kel).to_csv(OUT / "label_id_metrik.csv", index=False)
    Z = pd.concat([U, Q8[Q8.parafrasa == "P1"]])  # zero-shot P1 dengan label Inggris
    rows = []
    for m in A.URUT_MODEL + ["Qwen3-8B"]:
        gL = L[L.m == m]; ids = sorted(set(gL.id)); y, pL = vektor(gL, ids)
        hs = []
        for k in A.KONDISI:
            _, pk = vektor(Z[(Z.m == m) & (Z.kondisi == k)], ids)
            hs.append({"m": m, "pembanding": k} | banding(y, pL, pk))
        for h, pp in zip(hs, A.holm([h["p_mcnemar"] for h in hs])):
            h["p_holm"] = pp
        rows += hs
    pd.DataFrame(rows).to_csv(OUT / "label_id_vs_P1.csv", index=False)
    inv = L[~L.valid]
    inv.groupby(["m", "label_benar"]).size().rename("n").reset_index().to_csv(OUT / "label_id_n_per_kelas.csv", index=False)

    # 4. interaksi bahasa x model (GEE, sama dengan run utama) untuk few-shot dan SmSA
    rows = []
    for nama, d in [("fewshot", FS), ("smsa", SM)]:
        g = d.copy(); g["id"] = pd.factorize(g["id"])[0]
        w, df, pw, baris = A.gee_interaksi(g)
        rows += [{"data": nama, "wald": w, "df": df, "p_wald": pw} | b for b in baris]
    pd.DataFrame(rows).to_csv(OUT / "gee_interaksi_fewshot_smsa.csv", index=False)
    print("Selesai ->", OUT)


if __name__ == "__main__":
    main()
