# Prompt Language Effects on Small LLMs for Indonesian Sentiment Classification

Code, data, and raw model outputs for the article:

> D. Satria and M. A. Muslim, "Prompt Language Effects on Small LLMs for Indonesian Sentiment Classification," *MATRIK: Jurnal Manajemen, Teknik Informatika, dan Rekayasa Komputer* (under review).

The study compares Indonesian (ID), English (EN), and component-level mixed (CAMP) prompts for three-class Indonesian sentiment classification. It uses five small open LLMs run locally with Ollama on NusaX-Senti (Indonesian) and SmSA. Every number in the article can be recomputed from the JSONL logs in `hasil/`.

## Models

| Model | Ollama tag | Digest |
|---|---|---|
| Qwen3-4B-Instruct-2507 | `qwen3:4b-instruct-2507-q4_K_M` | 0edcdef34593 |
| Gemma 3 4B | `gemma3:4b` | 68ceab7e468a |
| Llama 3.2 3B | `llama3.2:3b-instruct-q4_K_M` | a80c4f17acd5 |
| Llama 3.1 8B | `llama3.1:8b-instruct-q4_K_M` | 46e0c10c039e |
| Qwen3-8B | `qwen3:8b` | 500a1f067a9f |

Inference settings: Ollama 0.40.3, temperature 0, seed 42, `num_ctx` 2048, `num_predict` 10, no system prompt, `think: false` for models with a thinking capability.

## Setup

```bash
pip install -r requirements.txt
ollama pull qwen3:4b-instruct-2507-q4_K_M
ollama pull gemma3:4b
ollama pull llama3.2:3b-instruct-q4_K_M
ollama pull llama3.1:8b-instruct-q4_K_M
ollama pull qwen3:8b
```

## Re-running the experiments (optional)

The logs in `hasil/` are the ones used in the article. Re-running is needed only to reproduce them. Every runner skips calls that are already in its output file, so an interrupted run can be resumed with the same command.

| Script | What it runs | Output |
|---|---|---|
| `run_eksperimen.py` | Main comparison: P1 and P2 on the test split, determinism check | `hasil/hasil_utama.jsonl`, `hasil/determinisme.jsonl` |
| `run_tambahan.py` | Reversed label order (P3); 600 train+valid texts | `hasil/tambahan_urutan_label.jsonl`, `hasil/tambahan_600.jsonl` |
| `run_matrik.py` | Three-shot (FS3); Qwen3-8B P1/P2; SmSA | `hasil/tambahan_fewshot.jsonl`, `hasil/tambahan_qwen3_8b.jsonl`, `hasil/tambahan_smsa.jsonl` |
| `run_matrik2.py` | ID prompt with Indonesian labels (IDL); Qwen3-8B P3, FS3, SmSA | `hasil/tambahan_label_id.jsonl`, `hasil/tambahan_qwen3_8b_lengkap.jsonl` |

`run_tambahan.py`, `run_matrik.py`, and `run_matrik2.py` have a `--cek` flag that prints the prompts and makes one test call per model. All prompt texts are defined in `prompts.py`.

## Reproducing the tables and figures

```bash
python3 analisis_revisi.py      # Tables 5, 7, 8; confusion matrices; GEE, determinism, output forms
python3 baseline_supervised.py  # Table 6; SVM learning curve
python3 analisis_tambahan.py    # agreement between prompt languages, ensemble, prediction distribution
python3 analisis_matrik.py      # Tables 9-11 (few-shot, Qwen3-8B, SmSA, label ablation)
python3 buat_gambar1_pipeline.py
python3 buat_gambar4_kurva.py   # Figure 2 (learning curve)
```

The results are written as CSV files to `hasil/analisis_revisi/` and `hasil/analisis_matrik/`. Copies of the CSV files used in the article are already included.

## Data

- `data/nusax_senti_id_{train,valid,test}.csv`: the Indonesian subset of NusaX-Senti (official splits), from https://github.com/IndoNLP/nusax.
- `data/smsa_test_tanpa_nusax.csv`: the SmSA test set from IndoNLU (https://github.com/IndoNLP/indonlu) with 10 texts removed because they overlap with NusaX-Senti, leaving 490 texts. SHA-256: `3e35ae83711e6d5c05ebc540ab345aca04871d9030b86e67cf21120fa917fb84`.

Both datasets keep their original licenses. If you use them, please cite:

- G. I. Winata et al., "NusaX: Multilingual Parallel Sentiment Dataset for 10 Indonesian Local Languages," in *Proc. EACL*, 2023.
- B. Wilie et al., "IndoNLU: Benchmark and Resources for Evaluating Indonesian Natural Language Understanding," in *Proc. AACL-IJCNLP*, 2020.

## JSONL record format

Each line holds one model call with these fields:

- `id`, `split`, `model`, `digest`, `kondisi` (ID/EN/CAMP), `parafrasa` (P1/P2/P3/FS3/IDL)
- `label_benar` (gold label), `prediksi`, `valid`, `dipetakan_dari_id` (whether the answer was an Indonesian label form)
- `prompt`, `keluaran_mentah` (raw output), `waktu_detik`, `token_prompt`, `token_keluaran`, `waktu`

## License

The code is released under the MIT License. The datasets keep their original licenses.
