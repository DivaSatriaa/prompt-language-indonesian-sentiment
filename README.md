# Prompt Language Effects on Small LLMs for Indonesian Sentiment Classification

Datasets, raw model outputs, supplementary tables, and analysis scripts accompanying the manuscript **"Prompt Language Effects on Small LLMs for Indonesian Sentiment Classification"**.

The study compares Indonesian (`ID`), English (`EN`), and component-level mixed (`CAMP`) prompts for three-class Indonesian sentiment classification across five small open-weight LLMs run locally via Ollama on NusaX-Senti (Indonesian) and SmSA. The analysis scripts work from the archived JSONL logs in `hasil/` and datasets in `data/`. The logs include the prompts as sent and raw model responses; inference runners are not included.

## Models

| Model | Ollama tag | Digest |
|---|---|---|
| Qwen3-4B-Instruct-2507 | `qwen3:4b-instruct-2507-q4_K_M` | `0edcdef34593` |
| Gemma 3 4B | `gemma3:4b` | `68ceab7e468a` |
| Llama 3.2 3B | `llama3.2:3b-instruct-q4_K_M` | `a80c4f17acd5` |
| Llama 3.1 8B | `llama3.1:8b-instruct-q4_K_M` | `46e0c10c039e` |
| Qwen3-8B | `qwen3:8b` | `500a1f067a9f` |

Inference settings: Ollama `0.40.3`, temperature `0`, seed `42`, `num_ctx` `2048`, `num_predict` `10`, no system prompt, and `think: false` for models with thinking mode.

## Setup

Download the [complete research bundle](https://github.com/DivaSatriaa/prompt-language-indonesian-sentiment/releases/tag/v1.1.0) and extract it to get the datasets and archived outputs. Run the commands below from the extracted directory.

```bash
pip install -r requirements.txt
```

## Reproducing the Analysis

```bash
python3 analyze_main.py         # Tables III, V (zero-shot), GEE, determinism, raw output forms, error audit
python3 baseline_supervised.py  # Table IV; SVM learning curve data
python3 analyze_agreement.py    # Language agreement, prediction distributions, majority-vote ensemble
python3 analyze_extended.py     # Tables V (three-shot), VI (Qwen3-8B & SmSA), VII (Indonesian label ablation)
```

Outputs are written to `hasil/main/` and `hasil/extended/`. Precomputed CSV files are included in those directories.
The stratified training draws use fixed seeds, but the SVM solver does not.
Reruns may differ slightly; use the archived learning-curve CSV to reproduce the values reported in the manuscript.

Figure 1 diagrams the experimental workflow. To recreate Figure 2, plot `macro_f1_mean` against `n_label` from `hasil/main/baseline_kurva_belajar_svm.csv`. The `macro_f1_min` and `macro_f1_max` columns give the observed range across draws. The horizontal zero-shot references come from `hasil/main/metrik.csv` (`set=uji400`, `parafrasa=P1`, `kondisi=CAMP`); the published fine-tuned IndoBERT-Large reference is 0.902 (Winata et al.).

## Data

- `data/nusax_senti_id_{train,valid,test}.csv`: Indonesian subset of NusaX-Senti (official splits), from https://github.com/IndoNLP/nusax.
- `data/smsa_test_tanpa_nusax.csv`: SmSA test split from IndoNLU (https://github.com/IndoNLP/indonlu) with 10 texts overlapping NusaX-Senti removed, leaving 490 texts. SHA-256: `3e35ae83711e6d5c05ebc540ab345aca04871d9030b86e67cf21120fa917fb84`.

Both datasets retain their original licenses. Please cite:

- G. I. Winata et al., "NusaX: Multilingual Parallel Sentiment Dataset for 10 Indonesian Local Languages," in *Proc. EACL*, 2023.
- B. Wilie et al., "IndoNLU: Benchmark and Resources for Evaluating Indonesian Natural Language Understanding," in *Proc. AACL-IJCNLP*, 2020.

## Raw Output Logs (`hasil/*.jsonl`)

- `hasil_utama.jsonl`: Main test split (`n = 400`), 4 models, P1 and P2.
- `determinisme.jsonl`: Repeatability audit (`n = 50` per condition), P1.
- `tambahan_urutan_label.jsonl`: Reversed label order (`P3`), 4 models, test split (`n = 400`).
- `tambahan_600.jsonl`: Replication set (`train + valid`, `n = 600`), P1 and P2.
- `tambahan_fewshot.jsonl`: Three-shot prompting (`FS3`), 4 main models, test split (`n = 400`).
- `tambahan_qwen3_8b.jsonl` & `tambahan_qwen3_8b_lengkap.jsonl`: Qwen3-8B across P1, P2, P3, FS3, and SmSA.
- `tambahan_smsa.jsonl`: SmSA generalization set (`n = 490`), 4 main models, P1.
- `tambahan_label_id.jsonl`: Indonesian label ablation (`IDL`), all 5 models, test split (`n = 400`).

Each JSONL line records one model call with fields: `id`, `model`, `digest`, `kondisi` (`ID`/`EN`/`CAMP`), `parafrasa` (`P1`/`P2`/`P3`/`FS3`/`IDL`), `label_benar`, `prediksi`, `valid`, `dipetakan_dari_id`, `prompt`, `keluaran_mentah`, `waktu_detik`, `token_prompt`, `token_keluaran`, `ulang`, and `waktu`. Some logs also include `split`. The nine logs contain 53,150 rows, or 48,350 after deduplicating by model, condition, prompt variant, text ID, and repeat index. The count of 29,400 in `hasil/main/angka_lain.csv` covers only the four logs used by the main analysis.

## License

The analysis scripts are licensed under the [MIT License](LICENSE). The
third-party texts, including copies embedded in the raw prompt logs, retain
their upstream terms:

- [NusaX-Senti](https://github.com/IndoNLP/nusax#license): CC BY-SA for the dataset.
- [SmSA from IndoNLU](https://huggingface.co/datasets/indonlp/indonlu#licensing-information):
  MIT for the benchmark datasets, per the upstream dataset card. This archive
  includes only the test split, with 10 overlapping texts removed.
