"""
Analisis lengkap untuk revisi naskah JNTETI (4 model, varian prompt P1/P2/P3, replikasi 600 teks baru).

Pakai (dari folder penelitian_bahasa_prompt):
    pip install pandas numpy scipy statsmodels openpyxl
    python3 analisis_revisi.py

Masukan (folder hasil/):
    hasil_utama.jsonl            run utama, 400 teks uji, P1 + P2
    determinisme.jsonl           uji ulang 50 teks, P1
    tambahan_urutan_label.jsonl  P3 = P1 dengan urutan label dibalik, 400 teks uji
    tambahan_600.jsonl           600 teks train+valid, P1 + P2 (replikasi; juga digabung jadi 1.000 teks)

Keluaran: hasil/analisis_revisi/ (CSV per tabel, ringkasan.md, TABEL_REVISI.xlsx)
"""
import argparse
import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest, chi2

warnings.filterwarnings("ignore")

LABEL = ["negative", "neutral", "positive"]
KODE = {l: i for i, l in enumerate(LABEL)}          # 3 = tidak valid
KONDISI = ["ID", "EN", "CAMP"]
PASANGAN = [("ID", "EN"), ("ID", "CAMP"), ("EN", "CAMP")]
NAMA = {"qwen3:4b-instruct-2507-q4_K_M": "Qwen3-4B", "gemma3:4b": "Gemma3-4B",
        "llama3.2:3b-instruct-q4_K_M": "Llama3.2-3B", "llama3.1:8b-instruct-q4_K_M": "Llama3.1-8B"}
URUT_MODEL = ["Qwen3-4B", "Gemma3-4B", "Llama3.2-3B", "Llama3.1-8B"]
B = 10000


# ------------------------------------------------------------------ data
def muat(path, split_default="test"):
    rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    d = pd.DataFrame(rows)
    n0 = len(d)
    d = d.drop_duplicates(["model", "kondisi", "parafrasa", "id"]).copy()   # baris dobel (run ganda) dibuang
    if "split" not in d:
        d["split"] = split_default
    d["id"] = d["id"].astype(int)
    d["m"] = d["model"].map(NAMA).fillna(d["model"])
    d["pred"] = d["prediksi"].fillna("invalid")
    d["benar"] = d["pred"] == d["label_benar"]
    return d, n0 - len(d)


def kode(s):
    return np.array([KODE.get(v, 3) for v in s], dtype=np.int8)


# ------------------------------------------------------------------ metrik
def macro_f1(y, p):
    f = []
    for c in range(3):
        tp = np.sum((y == c) & (p == c)); fp = np.sum((y != c) & (p == c)); fn = np.sum((y == c) & (p != c))
        d = 2 * tp + fp + fn
        f.append(2 * tp / d if d else 0.0)
    return float(np.mean(f)), f


def macro_f1_batch(y, p):
    """y, p: array (B, n) kode -> macro-F1 per baris."""
    f = np.zeros(y.shape[0])
    for c in range(3):
        tp = ((y == c) & (p == c)).sum(1); fp = ((y != c) & (p == c)).sum(1); fn = ((y == c) & (p != c)).sum(1)
        d = 2 * tp + fp + fn
        f += np.where(d > 0, 2 * tp / np.maximum(d, 1), 0.0)
    return f / 3


def indeks_bootstrap(n, seed=42):
    return np.random.default_rng(seed).integers(0, n, (B, n))


def holm(ps):
    ps = np.asarray(ps, float); urut = np.argsort(ps); m = len(ps); adj = np.empty(m); mx = 0.0
    for r, i in enumerate(urut):
        mx = max(mx, (m - r) * ps[i]); adj[i] = min(1.0, mx)
    return adj


def tabel_metrik(d, kelompok):
    out = []
    for kunci, g in d.groupby(kelompok):
        g = g.sort_values("id")
        y, p = kode(g["label_benar"]), kode(g["pred"])
        mf, f = macro_f1(y, p)
        ix = indeks_bootstrap(len(y))
        bs = macro_f1_batch(y[ix], p[ix])
        v = p != 3
        out.append(dict(zip(kelompok, kunci)) | {
            "n": len(g), "macro_f1": mf, "ik_bawah": np.percentile(bs, 2.5), "ik_atas": np.percentile(bs, 97.5),
            "akurasi": float((y == p).mean()), "tidak_valid": int((p == 3).sum()),
            "f1_negative": f[0], "f1_neutral": f[1], "f1_positive": f[2],
            "macro_f1_valid_saja": macro_f1(y[v], p[v])[0] if v.any() else np.nan,
            "dipetakan_dari_id": int(g["dipetakan_dari_id"].sum()),
            "token_prompt": g["token_prompt"].mean(), "detik": g["waktu_detik"].mean()})
    return pd.DataFrame(out)


def uji_pasangan(g):
    w = g.pivot(index="id", columns="kondisi", values="pred").sort_index()
    y = kode(g.drop_duplicates("id").set_index("id").loc[w.index, "label_benar"])
    ix = indeks_bootstrap(len(y))
    hasil = []
    for a, b in PASANGAN:
        pa, pb = kode(w[a]), kode(w[b])
        ba, bb = pa == y, pb == y
        n10, n01 = int((ba & ~bb).sum()), int((~ba & bb).sum())
        pv = binomtest(n10, n10 + n01, 0.5).pvalue if n10 + n01 else 1.0
        ds = macro_f1_batch(y[ix], pa[ix]) - macro_f1_batch(y[ix], pb[ix])
        hasil.append({"pasangan": f"{a}-{b}", "delta_akurasi_pp": (ba.mean() - bb.mean()) * 100, "b": n10, "c": n01,
                      "p_mcnemar": pv, "delta_macro_f1": macro_f1(y, pa)[0] - macro_f1(y, pb)[0],
                      "ik_bawah": np.percentile(ds, 2.5), "ik_atas": np.percentile(ds, 97.5)})
    for h, ph in zip(hasil, holm([h["p_mcnemar"] for h in hasil])):
        h["p_holm"] = ph
    return hasil


def cochran_q(g):
    w = g.pivot(index="id", columns="kondisi", values="benar")[KONDISI].astype(int).to_numpy()
    k = 3; C = w.sum(0); R = w.sum(1); N = w.sum()
    q = (k - 1) * (k * np.sum(C ** 2) - N ** 2) / (k * N - np.sum(R ** 2))
    return float(q), float(chi2.sf(q, k - 1))


def gee_interaksi(g):
    import statsmodels.api as sm
    import statsmodels.formula.api as smf
    dd = g[["id", "m", "kondisi", "benar"]].copy()
    dd["benar"] = dd["benar"].astype(int)
    f = "benar ~ C(m, Treatment('Gemma3-4B')) * C(kondisi, Treatment('ID'))"
    r = smf.gee(f, "id", dd, family=sm.families.Binomial(), cov_struct=sm.cov_struct.Exchangeable()).fit()
    nama = [n for n in r.params.index if "]:C(" in n]
    L = np.zeros((len(nama), len(r.params)))
    for i, n in enumerate(nama):
        L[i, list(r.params.index).index(n)] = 1
    wt = r.wald_test(L, scalar=True)
    ci = r.conf_int()
    baris = [{"term": n.replace("C(m, Treatment('Gemma3-4B'))[T.", "").replace("]:C(kondisi, Treatment('ID'))[T.", " x ").rstrip("]"),
              "ROR": float(np.exp(r.params[n])), "ik_bawah": float(np.exp(ci.loc[n, 0])),
              "ik_atas": float(np.exp(ci.loc[n, 1])), "p": float(r.pvalues[n])} for n in nama]
    return float(wt.statistic), int(len(nama)), float(wt.pvalue), baris


def konfusi(d):
    out = []
    for (m, pf, k), g in d.groupby(["m", "parafrasa", "kondisi"]):
        for asli in LABEL:
            gg = g[g["label_benar"] == asli]
            out.append({"m": m, "parafrasa": pf, "kondisi": k, "label_asli": asli,
                        **{f"pred_{c}": int((gg["pred"] == c).sum()) for c in LABEL + ["invalid"]}})
    return pd.DataFrame(out)


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="hasil")
    args = ap.parse_args()
    H = Path(args.dir)
    OUT = H / "analisis_revisi"; OUT.mkdir(parents=True, exist_ok=True)
    md = ["# Ringkasan analisis revisi\n"]

    utama, du = muat(H / "hasil_utama.jsonl")
    p3, d3 = muat(H / "tambahan_urutan_label.jsonl")
    ekstra, de = muat(H / "tambahan_600.jsonl")
    det, dd = muat(H / "determinisme.jsonl")
    md.append(f"Baris dobel dibuang: utama {du}, P3 {d3}, 600 teks {de}, determinisme {dd}\n")
    uji = pd.concat([utama, p3], ignore_index=True)          # 400 teks uji, P1/P2/P3
    for (m, pf, k), g in uji.groupby(["m", "parafrasa", "kondisi"]):
        assert len(g) == 400, (m, pf, k, len(g))
    tiga = [m for m in ekstra["m"].unique()]
    seribu = pd.concat([utama[utama["m"].isin(tiga)], ekstra], ignore_index=True)
    for (m, pf, k), g in seribu.groupby(["m", "parafrasa", "kondisi"]):
        assert len(g) == 1000, (m, pf, k, len(g))

    # 1. metrik
    mt = tabel_metrik(uji, ["m", "parafrasa", "kondisi"]); mt["set"] = "uji400"
    m1 = tabel_metrik(seribu, ["m", "parafrasa", "kondisi"]); m1["set"] = "gabungan1000"
    me = tabel_metrik(ekstra, ["m", "parafrasa", "kondisi"]); me["set"] = "baru600"
    metrik = pd.concat([mt, m1, me], ignore_index=True)
    metrik.to_csv(OUT / "metrik.csv", index=False)

    # 2. uji berpasangan + Cochran
    ps, cq = [], []
    for nama_set, data in (("uji400", uji), ("baru600", ekstra), ("gabungan1000", seribu)):
        for (m, pf), g in data.groupby(["m", "parafrasa"]):
            q, pq = cochran_q(g)
            cq.append({"set": nama_set, "m": m, "parafrasa": pf, "Q": q, "p": pq})
            for h in uji_pasangan(g):
                ps.append({"set": nama_set, "m": m, "parafrasa": pf, **h})
    ps = pd.DataFrame(ps); cq = pd.DataFrame(cq)
    # perbedaan stabil: Holm < 0,05 dan IK tidak memuat 0 di P1, arah sama di P2
    stabil = []
    for (s, m, pr), g in ps.groupby(["set", "m", "pasangan"]):
        a = g[g["parafrasa"] == "P1"].iloc[0]; b = g[g["parafrasa"] == "P2"].iloc[0]
        ok = a["p_holm"] < 0.05 and (a["ik_bawah"] > 0 or a["ik_atas"] < 0) and np.sign(a["delta_macro_f1"]) == np.sign(b["delta_macro_f1"])
        stabil.append({"set": s, "m": m, "pasangan": pr, "stabil_P1_P2": bool(ok)})
    ps = ps.merge(pd.DataFrame(stabil), on=["set", "m", "pasangan"], how="left")
    ps.to_csv(OUT / "uji_berpasangan.csv", index=False); cq.to_csv(OUT / "cochran.csv", index=False)

    # 3. P3 dibanding P1 per kondisi (urutan label)
    po = []
    for m in uji["m"].unique():
        hasil = []
        for k in KONDISI:
            a = uji[(uji["m"] == m) & (uji["parafrasa"] == "P3") & (uji["kondisi"] == k)].set_index("id").sort_index()
            b = uji[(uji["m"] == m) & (uji["parafrasa"] == "P1") & (uji["kondisi"] == k)].set_index("id").loc[a.index]
            y = kode(a["label_benar"]); pa, pb = kode(a["pred"]), kode(b["pred"])
            n10, n01 = int(((pa == y) & (pb != y)).sum()), int(((pa != y) & (pb == y)).sum())
            ix = indeks_bootstrap(len(y))
            ds = macro_f1_batch(y[ix], pa[ix]) - macro_f1_batch(y[ix], pb[ix])
            hasil.append({"m": m, "kondisi": k, "delta_macro_f1_P3_min_P1": macro_f1(y, pa)[0] - macro_f1(y, pb)[0],
                          "ik_bawah": np.percentile(ds, 2.5), "ik_atas": np.percentile(ds, 97.5), "b": n10, "c": n01,
                          "p_mcnemar": binomtest(n10, n10 + n01, 0.5).pvalue if n10 + n01 else 1.0,
                          "prediksi_positive_P1": int((b["pred"] == "positive").sum()),
                          "prediksi_positive_P3": int((a["pred"] == "positive").sum())})
        for h, ph in zip(hasil, holm([h["p_mcnemar"] for h in hasil])):
            h["p_holm"] = ph
        po += hasil
    po = pd.DataFrame(po); po.to_csv(OUT / "urutan_label_P3_vs_P1.csv", index=False)

    # 4. interaksi bahasa x model (GEE), per varian prompt
    gl = []
    for pf in ["P1", "P2", "P3"]:
        try:
            stat, df_, pv, baris = gee_interaksi(uji[uji["parafrasa"] == pf])
            gl += [{"parafrasa": pf, "wald_chi2": stat, "df": df_, "p_wald": pv, **b} for b in baris]
        except Exception as e:
            md.append(f"GEE {pf} gagal: {e}\n")
    gl = pd.DataFrame(gl); gl.to_csv(OUT / "gee_interaksi.csv", index=False)

    # 5. determinisme
    j = det.merge(utama, on=["m", "kondisi", "parafrasa", "id"], suffixes=("_ulang", ""))
    dt = j.groupby("m").apply(lambda g: pd.Series({"n": len(g), "identik_pct": (g["keluaran_mentah_ulang"] == g["keluaran_mentah"]).mean() * 100})).reset_index()
    dt.to_csv(OUT / "determinisme.csv", index=False)

    # 6. konfusi
    kf = konfusi(uji); kf.to_csv(OUT / "konfusi.csv", index=False)

    # 7. Llama 3.2: jawaban 'n' dan pembacaan post hoc 'n' -> neutral
    ln = []
    for pf in ["P1", "P2", "P3"]:
        g = uji[(uji["m"] == "Llama3.2-3B") & (uji["parafrasa"] == pf) & (uji["kondisi"] == "ID")]
        inv = g[g["pred"] == "invalid"]
        y = kode(g["label_benar"]); p_n = kode(g["pred"].replace("invalid", "neutral"))
        ln.append({"parafrasa": pf, "jumlah_invalid": len(inv), "isi_invalid": ", ".join(sorted(inv["keluaran_mentah"].unique())),
                   "invalid_per_label": inv["label_benar"].value_counts().to_dict(), "macro_f1_jika_n_neutral": macro_f1(y, p_n)[0]})
    pd.DataFrame(ln).to_csv(OUT / "llama32_jawaban_n.csv", index=False)

    # 7b. tumpang tindih: teks yang dijawab 'n' (ID) vs teks yang dilabeli neutral di prompt EN
    ov = []
    for pf in ["P1", "P2", "P3"]:
        a = uji[(uji["m"] == "Llama3.2-3B") & (uji["parafrasa"] == pf) & (uji["kondisi"] == "ID")].set_index("id")
        b = uji[(uji["m"] == "Llama3.2-3B") & (uji["parafrasa"] == pf) & (uji["kondisi"] == "EN")].set_index("id")
        n_id, en_neu = set(a.index[a["pred"] == "invalid"]), set(b.index[b["pred"] == "neutral"])
        ov.append({"parafrasa": pf, "jawaban_n_ID": len(n_id), "neutral_di_EN": len(en_neu), "irisan": len(n_id & en_neu)})
    pd.DataFrame(ov).to_csv(OUT / "llama32_n_vs_neutral_EN.csv", index=False)

    # 8. bentuk keluaran mentah (setelah huruf kecil + trim), semua panggilan
    semua = pd.concat([utama.assign(run="utama"), p3.assign(run="P3"), ekstra.assign(run="600"), det.assign(run="determinisme")])
    semua["bentuk"] = semua["keluaran_mentah"].str.strip().str.lower()
    bentuk = semua.groupby(["m", "bentuk"]).size().rename("jumlah").reset_index()
    bentuk.to_csv(OUT / "bentuk_keluaran.csv", index=False)

    # 9. selisih CAMP terhadap kondisi terbaik per model x varian
    cb = []
    for nama_set, mtab in (("uji400", mt), ("baru600", me), ("gabungan1000", m1)):
        for (m, pf), g in mtab.groupby(["m", "parafrasa"]):
            g = g.set_index("kondisi"); terbaik = g["macro_f1"].idxmax()
            baris = {"set": nama_set, "m": m, "parafrasa": pf, "terbaik": terbaik,
                     "selisih_terbaik_min_CAMP": g.loc[terbaik, "macro_f1"] - g.loc["CAMP", "macro_f1"]}
            if terbaik != "CAMP":
                x = ps[(ps["set"] == nama_set) & (ps["m"] == m) & (ps["parafrasa"] == pf) & (ps["pasangan"] == f"{terbaik}-CAMP")].iloc[0]
                baris |= {"ik_bawah": x["ik_bawah"], "ik_atas": x["ik_atas"], "p_holm": x["p_holm"]}
            cb.append(baris)
    pd.DataFrame(cb).to_csv(OUT / "camp_vs_terbaik.csv", index=False)

    # 10. teks yang salah di ketiga prompt (P1) untuk Qwen3-4B dan Gemma3-4B (+ Llama3.1-8B), untuk dicek manual
    p1 = utama[utama["parafrasa"] == "P1"]
    def salah_semua(m):
        w = p1[p1["m"] == m].pivot(index="id", columns="kondisi", values="benar")
        return set(w.index[~w.any(axis=1)])
    sb = sorted(salah_semua("Qwen3-4B") & salah_semua("Gemma3-4B"))
    l31 = salah_semua("Llama3.1-8B") if "Llama3.1-8B" in set(p1["m"]) else set()
    info = p1[(p1["m"] == "Qwen3-4B") & (p1["kondisi"] == "ID")].set_index("id")
    teks = info["prompt"].str.split('"""').str[1]
    pr = {m: p1[(p1["m"] == m)].pivot(index="id", columns="kondisi", values="pred") for m in ["Qwen3-4B", "Gemma3-4B"]}
    pd.DataFrame([{"id": i, "label_asli": info.loc[i, "label_benar"], "teks": teks.loc[i],
                   "qwen_ID_EN_CAMP": "/".join(pr["Qwen3-4B"].loc[i, KONDISI]),
                   "gemma_ID_EN_CAMP": "/".join(pr["Gemma3-4B"].loc[i, KONDISI]),
                   "juga_salah_llama31": i in l31, "kelompok_manual": ""} for i in sb]).to_csv(OUT / "salah_bersama_P1.csv", index=False)

    # 11. angka deskriptif lain yang dipakai di naskah
    lain = []
    lain.append({"butir": "jumlah panggilan total (semua file, tanpa baris dobel)", "nilai": len(semua)})
    lain.append({"butir": "total waktu inferensi (jam)", "nilai": round(semua["waktu_detik"].sum() / 3600, 2)})
    for m, v in utama.groupby("m")["waktu_detik"].mean().items():
        lain.append({"butir": f"rata-rata detik per panggilan, {m}, uji P1+P2", "nilai": round(v, 2)})
    for nama_set, d in (("uji", utama), ("600 baru", ekstra)):
        t = d.drop_duplicates("id")["prompt"].str.split('"""').str[1]
        n = t.str.split().str.len()
        lain.append({"butir": f"panjang teks {nama_set}: rata-rata kata", "nilai": round(n.mean(), 1)})
        lain.append({"butir": f"panjang teks {nama_set}: maksimum kata", "nilai": int(n.max())})
    y = kode(utama.drop_duplicates("id")["label_benar"])
    lain.append({"butir": "baseline kelas mayoritas (negative), akurasi uji", "nilai": round(float((y == 0).mean()), 4)})
    lain.append({"butir": "baseline kelas mayoritas (negative), macro-F1 uji", "nilai": round(macro_f1(y, np.zeros_like(y))[0], 3)})
    lain = pd.DataFrame(lain); lain.to_csv(OUT / "angka_lain.csv", index=False)

    # ---------------------------------------------- ringkasan
    f3 = lambda x: f"{x:.3f}"
    md.append("\n## Macro-F1, 400 teks uji\n\n| Model | Varian | ID | EN | CAMP | Tidak valid ID/EN/CAMP |\n|---|---|---|---|---|---|\n")
    for m in URUT_MODEL:
        for pf in ["P1", "P2", "P3"]:
            r = mt[(mt["m"] == m) & (mt["parafrasa"] == pf)].set_index("kondisi")
            if len(r) == 3:
                md.append(f"| {m} | {pf} | " + " | ".join(f"{f3(r.loc[k, 'macro_f1'])} [{f3(r.loc[k, 'ik_bawah'])}, {f3(r.loc[k, 'ik_atas'])}]" for k in KONDISI)
                          + " | " + "/".join(str(int(r.loc[k, "tidak_valid"])) for k in KONDISI) + " |\n")
    md.append("\n## Uji berpasangan (selisih macro-F1 [IK 95%], p Holm)\n\n| Set | Model | Varian | ID-EN | ID-CAMP | EN-CAMP |\n|---|---|---|---|---|---|\n")
    for (s, m, pf), g in ps.groupby(["set", "m", "parafrasa"], sort=False):
        g = g.set_index("pasangan")
        md.append(f"| {s} | {m} | {pf} | " + " | ".join(
            f"{g.loc[p, 'delta_macro_f1']:+.3f} [{g.loc[p, 'ik_bawah']:+.3f}, {g.loc[p, 'ik_atas']:+.3f}], {g.loc[p, 'p_holm']:.3f}"
            for p in ["ID-EN", "ID-CAMP", "EN-CAMP"]) + " |\n")
    md.append("\n## Cochran's Q\n\n" + cq.round(4).to_string(index=False) + "\n")
    md.append("\n## P3 (urutan label dibalik) dibanding P1\n\n" + po.round(4).to_string(index=False) + "\n")
    if len(gl):
        md.append("\n## Interaksi bahasa x model (GEE)\n\n" + gl.round(4).to_string(index=False) + "\n")
    md.append("\n## Determinisme\n\n" + dt.round(1).to_string(index=False) + "\n")
    md.append("\n## Llama 3.2: jawaban tidak valid di prompt ID\n\n" + pd.DataFrame(ln).round(3).to_string(index=False) + "\n")
    md.append("\n## Angka lain\n\n" + lain.to_string(index=False) + "\n")
    md.append("\n## CAMP dibanding kondisi terbaik\n\n" + pd.DataFrame(cb).round(3).to_string(index=False) + "\n")
    md.append("\n## Bentuk keluaran mentah\n\n" + bentuk.to_string(index=False) + "\n")
    md.append("\n## Llama 3.2: jawaban n (ID) vs neutral (EN)\n\n" + pd.DataFrame(ov).to_string(index=False) + "\n")
    md.append("\n## Macro-F1, 600 teks baru (train + valid)\n\n" + me[["m", "parafrasa", "kondisi", "macro_f1", "ik_bawah", "ik_atas", "akurasi", "tidak_valid"]].round(3).to_string(index=False) + "\n")
    md.append("\n## Macro-F1, 1.000 teks (400 uji + 600 baru)\n\n" + m1[["m", "parafrasa", "kondisi", "macro_f1", "ik_bawah", "ik_atas", "akurasi", "tidak_valid"]].round(3).to_string(index=False) + "\n")
    (OUT / "ringkasan.md").write_text("".join(md), encoding="utf-8")
    try:
        with pd.ExcelWriter(OUT / "TABEL_REVISI.xlsx") as xw:
            for nama, t in (("metrik", metrik), ("uji_berpasangan", ps), ("cochran", cq), ("P3_vs_P1", po),
                            ("gee", gl), ("determinisme", dt), ("konfusi", kf), ("camp_vs_terbaik", pd.DataFrame(cb)),
                            ("bentuk_keluaran", bentuk)):
                t.to_excel(xw, sheet_name=nama, index=False)
    except Exception as e:
        print("Excel tidak dibuat:", e)
    print("".join(md))
    print(f"\nSemua file ada di {OUT}")


if __name__ == "__main__":
    main()
