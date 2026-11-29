"""
Run tambahan kedua untuk versi MATRIK. Taruh file ini di folder penelitian_bahasa_prompt
(satu folder dengan run_matrik.py, run_tambahan.py, run_eksperimen.py, dan prompts.py).

Dua percobaan (urut prioritas):
  1. label   : ablasi bahasa label. Prompt ID P1 yang sama persis, tetapi kata label diganti
               positif / netral / negatif (di K1 dan di daftar definisi K2).
               400 teks uji x 5 model (4 model utama + qwen3:8b)  -> hasil/tambahan_label_id.jsonl        (2.000 panggilan)
  2. qwen8b  : melengkapi Qwen3-8B supaya tabelnya simetris:
               P3 (urutan label dibalik) dan FS3 (three-shot) di 400 teks uji x 3 kondisi,
               plus SmSA P1 di 490 teks x 3 kondisi            -> hasil/tambahan_qwen3_8b_lengkap.jsonl (3.870 panggilan)

Pakai:
  python3 run_matrik2.py --cek               # tampilkan prompt label-ID + tes 1 panggilan per model
  python3 run_matrik2.py                     # jalankan keduanya berurutan
  python3 run_matrik2.py --tahap label       # hanya ablasi label
  python3 run_matrik2.py --tahap qwen8b      # hanya melengkapi Qwen3-8B
Kalau terhenti, jalankan perintah yang sama lagi: yang sudah selesai dilewati.
Pengaturan inferensi dan aturan parsing SAMA dengan run utama.
"""
import argparse
import re
import sys

try:
    import prompts as PR
    from run_eksperimen import MODEL
    import run_tambahan as RT
    import run_matrik as RM
except Exception as e:  # pragma: no cover
    sys.exit(f"Taruh file ini di folder yang sama dengan run_matrik.py, run_tambahan.py, run_eksperimen.py, prompts.py ({e})")

QWEN8B = RM.QWEN8B
GANTI = [("positive, neutral, atau negative", "positif, netral, atau negatif"),
         ("\n- positive:", "\n- positif:"), ("\n- negative:", "\n- negatif:"), ("\n- neutral:", "\n- netral:")]


def prompt_label_id(teks):
    """Prompt ID P1 yang sama, hanya kata label yang diganti ke bahasa Indonesia."""
    base = PR.buat_prompt("ID", "P1", teks)
    i = base.rfind("\n\nTeks:")
    assert i > 0, "Format K4 ID tidak dikenal"
    kepala, ekor = base[:i], base[i:]
    for a, b in GANTI:
        assert kepala.count(a) == 1, f"Teks {a!r} tidak ditemukan tepat sekali di prompt ID P1. Cek prompts.py."
        kepala = kepala.replace(a, b)
    assert not re.search(r"\b(positive|neutral|negative)\b", kepala), "Masih ada label bahasa Inggris di prompt"
    return kepala + ekor


def buat(kondisi, parafrasa, teks):
    if parafrasa == "IDL":
        assert kondisi == "ID"
        return prompt_label_id(teks)
    if parafrasa == "FS3":
        return RM.prompt_fewshot(kondisi, teks)
    if parafrasa == "P3":
        return RT.template_p3(kondisi).replace("{teks}", teks)
    return PR.buat_prompt(kondisi, parafrasa, teks)


RT.buat = buat


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tahap", choices=["semua", "label", "qwen8b"], default="semua")
    ap.add_argument("--cek", action="store_true")
    a = ap.parse_args()
    RT.OUT.mkdir(exist_ok=True)
    try:
        versi = RT._req("/api/version")["version"]
    except Exception as e:
        sys.exit(f"Ollama tidak bisa dihubungi. Pastikan Ollama sedang jalan. ({e})")
    infos = {}
    for m in list(MODEL) + [QWEN8B]:
        inf = RT.info_model(m)
        if inf is None:
            print(f"[!] Model {m} belum ada di Ollama")
        else:
            infos[m] = inf
    print(f"Ollama {versi} | model tersedia: {', '.join(infos)}")

    uji = RM.muat_csv("nusax_senti_id_test.csv", "test")
    assert len(uji) == 400, f"Data uji {len(uji)} teks, seharusnya 400"

    if a.cek:
        print("\n===== Prompt ablasi label (ID + label Indonesia) =====\n" + prompt_label_id(uji[0]["teks"]))
        for m in infos:
            r = RT.tanya(m, prompt_label_id("Makanannya enak sekali, pelayanannya ramah."), infos[m]["kemampuan"])
            print(f"\nTes {m}: {r['keluaran_mentah']!r} -> {RT.parse(r['keluaran_mentah'])} ({r['waktu_detik']}s)")
        return

    if a.tahap in ("semua", "label"):
        ms = [m for m in list(MODEL) + [QWEN8B] if m in infos]
        tugas = [dict(model=m, kondisi="ID", parafrasa="IDL", **d) for m in ms for d in uji]
        RT.jalankan(tugas, RT.OUT / "tambahan_label_id.jsonl", infos, ms)

    if a.tahap in ("semua", "qwen8b"):
        if QWEN8B not in infos:
            print("\n[lewati] qwen3:8b tidak ada di Ollama.")
            return
        smsa = RM.muat_csv("smsa_test_tanpa_nusax.csv", "smsa_test")
        assert len(smsa) == 490, f"Data SmSA {len(smsa)} teks, seharusnya 490"
        tugas = ([dict(model=QWEN8B, kondisi=k, parafrasa=p, **d) for p in ["P3", "FS3"] for k in PR.KONDISI for d in uji]
                 + [dict(model=QWEN8B, kondisi=k, parafrasa="P1", **d) for k in PR.KONDISI for d in smsa])
        RT.jalankan(tugas, RT.OUT / "tambahan_qwen3_8b_lengkap.jsonl", infos, [QWEN8B])


if __name__ == "__main__":
    main()
