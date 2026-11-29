"""
Run tambahan untuk versi MATRIK. Taruh file ini di folder penelitian_bahasa_prompt
(satu folder dengan run_eksperimen.py, prompts.py, dan run_tambahan.py).

Tiga percobaan (urut prioritas):
  1. fewshot : 3-shot (satu contoh per kelas dari data latih NusaX), P1, 400 teks uji
               x 3 kondisi x 4 model                          -> hasil/tambahan_fewshot.jsonl   (4.800 panggilan)
  2. qwen8b  : Qwen3-8B (qwen3:8b, mode thinking dimatikan), zero-shot, P1 dan P2,
               400 teks uji x 3 kondisi                        -> hasil/tambahan_qwen3_8b.jsonl  (2.400 panggilan)
  3. smsa    : dataset kedua, uji SmSA IndoNLU (490 teks, sudah dibuang yang tumpang tindih dengan NusaX),
               zero-shot P1, x 3 kondisi x 4 model             -> hasil/tambahan_smsa.jsonl      (5.880 panggilan)
               (opsional: tambahkan --model qwen3:8b untuk Qwen3-8B di SmSA, 1.470 panggilan)

Pakai:
  python3 run_matrik.py --cek                  # cek Ollama, model, dan tampilkan 1 prompt few-shot
  python3 run_matrik.py                        # jalankan ketiganya berurutan
  python3 run_matrik.py --tahap fewshot        # hanya satu tahap (fewshot | qwen8b | smsa)
  python3 run_matrik.py --tahap smsa --model qwen3:8b
Kalau terhenti, jalankan perintah yang sama lagi: yang sudah selesai dilewati.
Pengaturan inferensi dan parsing SAMA dengan run utama (diambil dari run_eksperimen.py / prompts.py).
"""
import argparse
import csv
import sys
from pathlib import Path

try:
    import prompts as PR
    from run_eksperimen import MODEL
    import run_tambahan as RT  # pakai fungsi Ollama, parser, dan runner yang sama
except Exception as e:  # pragma: no cover
    sys.exit(f"Taruh file ini di folder yang sama dengan prompts.py, run_eksperimen.py, run_tambahan.py ({e})")

ROOT = Path(__file__).parent
DATA = ROOT / "data"
OUT = ROOT / "hasil"
QWEN8B = "qwen3:8b"

# Tiga contoh few-shot dari split TRAIN NusaX-Senti (dipilih acak, seed 42, satu per kelas, panjang 10-25 kata).
# Urutan contoh mengikuti urutan label di K1 (positive, neutral, negative). Teks uji tidak pernah dipakai sebagai contoh.
CONTOH = [
    ("181", "positive", "Makan bersama dengan para sistah beberapa waktu yang lalu, tempat nyaman, enak buat nongkrong, pelayanan bagus. Dah beberapa kali makan di sini."),
    ("473", "neutral", "Saatnya membuat karya visual 360 derajat dengan samsung! Ikuti langkah mudah di video ini."),
    ("966", "negative", "Saat ini para wisatawan pecinta diving sangat kecewa dengan kondisi teluk ambon yang nampak indah namun sangat kotor"),
]


def prompt_fewshot(kondisi, teks):
    """Prompt zero-shot P1 yang sama persis, lalu 3 contoh disisipkan sebelum teks target,
    memakai pembungkus K4 dari kondisi itu (Teks:/Text:)."""
    base = PR.buat_prompt(kondisi, "P1", teks)
    i = base.rfind("\n\n")
    kepala, ekor = base[:i], base[i + 2:]
    bungkus = ekor.split(":", 1)[0]          # "Teks" atau "Text"
    assert bungkus in ("Teks", "Text"), f"Format K4 tidak dikenal: {ekor[:30]!r}"
    contoh = "\n\n".join(f'{bungkus}: """{t}"""\nLabel: {lab}' for _, lab, t in CONTOH)
    return f"{kepala}\n\n{contoh}\n\n{ekor}"


def buat(kondisi, parafrasa, teks):
    if parafrasa == "FS3":
        return prompt_fewshot(kondisi, teks)
    return PR.buat_prompt(kondisi, parafrasa, teks)


RT.buat = buat  # runner di run_tambahan memanggil buat(); arahkan ke versi ini


def muat_csv(nama, split):
    path = DATA / nama
    if not path.exists():
        sys.exit(f"File {path} tidak ada. Salin folder data/ dari paket ini ke sini.")
    with open(path, encoding="utf-8", newline="") as f:
        return [{"id": r["id"], "teks": r["text"], "label": r["label"], "split": split} for r in csv.DictReader(f)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tahap", choices=["semua", "fewshot", "qwen8b", "smsa"], default="semua")
    ap.add_argument("--model", help="batasi ke satu model (tag Ollama)")
    ap.add_argument("--cek", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    try:
        versi = RT._req("/api/version")["version"]
    except Exception as e:
        sys.exit(f"Ollama tidak bisa dihubungi. Pastikan Ollama sedang jalan. ({e})")

    semua_model = list(MODEL) + [QWEN8B]
    infos = {}
    for m in semua_model:
        inf = RT.info_model(m)
        if inf is None:
            print(f"[!] Model {m} belum ada di Ollama" + (" -> jalankan: ollama pull qwen3:8b" if m == QWEN8B else ""))
        else:
            infos[m] = inf
    print(f"Ollama {versi} | model tersedia: {', '.join(infos)}")

    uji = muat_csv("nusax_senti_id_test.csv", "test")
    assert len(uji) == 400, f"Data uji {len(uji)} teks, seharusnya 400"
    contoh_ids = {c[0] for c in CONTOH}
    assert not contoh_ids & {d["id"] for d in uji}, "Contoh few-shot tidak boleh berasal dari data uji"

    if a.cek:
        print("\n===== Contoh prompt few-shot (CAMP) =====\n" + prompt_fewshot("CAMP", uji[0]["teks"]))
        for m in infos:
            r = RT.tanya(m, prompt_fewshot("ID", "Makanannya enak sekali, pelayanannya ramah."), infos[m]["kemampuan"])
            print(f"\nTes {m}: {r['keluaran_mentah']!r} -> {RT.parse(r['keluaran_mentah'])} ({r['waktu_detik']}s)")
        return

    def pilih(daftar):
        if a.model:
            return [a.model] if a.model in infos else []
        return [m for m in daftar if m in infos]

    if a.tahap in ("semua", "fewshot"):
        ms = pilih(list(MODEL))
        tugas = [dict(model=m, kondisi=k, parafrasa="FS3", **d) for m in ms for k in PR.KONDISI for d in uji]
        RT.jalankan(tugas, OUT / "tambahan_fewshot.jsonl", infos, ms)

    if a.tahap in ("semua", "qwen8b"):
        if QWEN8B not in infos:
            print("\n[lewati] qwen3:8b belum di-pull.")
        else:
            tugas = [dict(model=QWEN8B, kondisi=k, parafrasa=p, **d) for p in ["P1", "P2"] for k in PR.KONDISI for d in uji]
            RT.jalankan(tugas, OUT / "tambahan_qwen3_8b.jsonl", infos, [QWEN8B])

    if a.tahap in ("semua", "smsa"):
        smsa = muat_csv("smsa_test_tanpa_nusax.csv", "smsa_test")
        assert len(smsa) == 490, f"Data SmSA {len(smsa)} teks, seharusnya 490"
        ms = pilih(list(MODEL))
        tugas = [dict(model=m, kondisi=k, parafrasa="P1", **d) for m in ms for k in PR.KONDISI for d in smsa]
        RT.jalankan(tugas, OUT / "tambahan_smsa.jsonl", infos, ms)


if __name__ == "__main__":
    main()
