"""Figure 1: experimental pipeline (redrawn for the MATRIK version)."""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

TOTAL = sys.argv[1] if len(sys.argv) > 1 else "48,350"
plt.rcParams["font.family"] = "DejaVu Sans" if False else "DejaVu Sans"
BOX = [
    (0, 1, "Data", ["NusaX-Senti, Indonesian subset", "test split: 400 texts (main)", "train + valid: 600 texts (replication)", "SmSA test: 490 texts (second dataset)"], False),
    (1, 1, "Prompt conditions", ["ID, EN, CAMP (component level)", "P1, P2, reversed-order P3, three-shot FS3", "label tokens fixed in English", "ablation: ID with Indonesian labels"], True),
    (2, 1, "Local inference (Ollama)", ["Qwen3-4B-Instruct-2507, Qwen3-8B", "Gemma 3 4B", "Llama 3.2 3B, Llama 3.1 8B", "temperature 0, seed 42"], False),
    (2, 0, "Raw outputs", ["one JSONL record per call", f"{TOTAL} calls in total", "incl. 600 repeated calls"], False),
    (1, 0, "Label mapping", ["pre-specified parser", "invalid output = error", "audit of outputs"], False),
    (0, 0, "Metrics and statistics", ["macro-F1, accuracy, per-class F1", "McNemar-Holm, Cochran's Q", "bootstrap CI, GEE interaction", "vs. NB, SVM, LR baselines"], False),
]
W, H, GX, GY = 5.6, 2.9, 0.9, 0.75
fig, ax = plt.subplots(figsize=(20.5, 7.4), dpi=200)
pos = {}
for c, r, title, lines, hi in BOX:
    x, y = c * (W + GX), r * (H + GY)
    pos[(c, r)] = (x, y)
    ax.add_patch(FancyBboxPatch((x, y), W, H, boxstyle="round,pad=0,rounding_size=0.25",
                                fc="#EAF2FB" if hi else "#F7F7F5", ec="#2F74D0" if hi else "#C4C4B8", lw=2.6))
    ax.text(x + W / 2, y + H - 0.48, title, ha="center", va="center", fontsize=21, fontweight="bold", color="#111")
    n = len(lines); y0 = y + (H - 0.95) / 2 + 0.05 + (n - 1) * 0.175
    for i, l in enumerate(lines):
        ax.text(x + W / 2, y0 - i * 0.35, l, ha="center", va="center", fontsize=18, color="#444")
def arrow(a, b):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=22, lw=2.2, color="#888"))
for c in (0, 1):
    x, y = pos[(c, 1)]; arrow((x + W, y + H / 2), (x + W + GX, y + H / 2))
x, y = pos[(2, 1)]; arrow((x + W / 2, y), (x + W / 2, y - GY))
for c in (2, 1):
    x, y = pos[(c, 0)]; arrow((x, y + H / 2), (x - GX, y + H / 2))
ax.set_xlim(-0.15, 3 * W + 2 * GX + 0.15); ax.set_ylim(-0.15, 2 * H + GY + 0.15); ax.axis("off")
plt.subplots_adjust(0, 0, 1, 1)
from pathlib import Path
out = Path(__file__).parent / "gambar"; out.mkdir(exist_ok=True)
plt.savefig(out / "fig1_pipeline.png", dpi=200)
print("ok", TOTAL)
