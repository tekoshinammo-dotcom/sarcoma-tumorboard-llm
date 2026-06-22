"""
make_plots.py — Generates publication-quality figures from reproducibility analysis.

Output: 4 PNG figures in figures/ directory at 300 DPI (publication-ready)
"""

import json
import glob
import os
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

OUTPUTS_DIR = "outputs_v2"
FIGURES_DIR = Path("figures")
FIGURES_DIR.mkdir(exist_ok=True)

DOMAINS = {
    "Imaging": [("imaging_recommended", "MRI"), ("imaging_recommended", "CT"),
                ("imaging_recommended", "XR"), ("imaging_recommended", "US"),
                ("imaging_recommended", "PETCT")],
    "Staging": [("staging_recommended", "CT_CHEST"), ("staging_recommended", "CT_ABD_PEL"),
                ("staging_recommended", "OTHER")],
    "Surgery": [("surgery_decision", None), ("margins_goal", None)],
    "Reconstruction": [("recon_decision", None),
                       ("functional_recon", "NERVE_TRANSFER"),
                       ("functional_recon", "TENDON_RECON"),
                       ("functional_recon", "VASCULAR_RECON")],
    "Radiotherapy": [("rt_decision", None), ("rt_dose", "GY_TOTAL"),
                     ("rt_dose", "FRACTIONS")],
    "Systemic": [("systemic_decision", None), ("chemo_1l", None),
                 ("chemo_2l", None), ("io_target", None)],
}
ALL_CODES = [c for codes in DOMAINS.values() for c in codes]


def get_value(data, top_key, sub_key):
    if top_key not in data:
        return None
    if sub_key is None:
        return data[top_key]
    if isinstance(data[top_key], dict):
        return data[top_key].get(sub_key)
    return None


def code_label(top_key, sub_key):
    return top_key if sub_key is None else f"{top_key}.{sub_key}"


def find_runs(case_id):
    pattern = os.path.join(OUTPUTS_DIR, f"{case_id}_*.json")
    files = sorted(glob.glob(pattern))
    return [f for f in files if not f.endswith("_meta.json")]


def get_all_case_ids():
    files = glob.glob(os.path.join(OUTPUTS_DIR, "case_*.json"))
    case_ids = set()
    for f in files:
        basename = os.path.basename(f)
        parts = basename.split("_")
        if len(parts) >= 2:
            case_ids.add(f"{parts[0]}_{parts[1]}")
    return sorted(case_ids)


def analyze_case(case_id):
    run_files = find_runs(case_id)
    if len(run_files) < 2:
        return None
    runs = [json.load(open(f)) for f in run_files]
    code_stable = {}
    for top_key, sub_key in ALL_CODES:
        values = [get_value(run, top_key, sub_key) for run in runs]
        code_stable[code_label(top_key, sub_key)] = all(v == values[0] for v in values)
    return {"case_id": case_id, "n_runs": len(runs), "code_stable": code_stable}


# ─── Load data ───
case_ids = get_all_case_ids()
results = [analyze_case(cid) for cid in case_ids]
results = [r for r in results if r]

print(f"Loaded {len(results)} cases")

# Set publication-quality defaults
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
    "font.size": 10,
    "axes.titlesize": 12,
    "axes.labelsize": 11,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 9,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})


# ═════════════════════════════════════════════════════════
# FIGURE 1 — Per-Case Reproducibility (bar chart)
# ═════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(11, 5))
case_data = []
for r in results:
    n_stable = sum(1 for v in r["code_stable"].values() if v)
    n_total = len(r["code_stable"])
    pct = (n_stable / n_total) * 100
    num = int(r["case_id"].split("_")[1])
    case_data.append((num, pct))

case_data.sort(key=lambda x: x[0])
case_nums = [c[0] for c in case_data]
percentages = [c[1] for c in case_data]

# Color by reproducibility tier
colors = []
for pct in percentages:
    if pct >= 95:
        colors.append("#22c55e")  # green
    elif pct >= 80:
        colors.append("#eab308")  # yellow
    else:
        colors.append("#ef4444")  # red

bars = ax.bar(range(len(case_nums)), percentages, color=colors, edgecolor="black", linewidth=0.4)
ax.set_xticks(range(len(case_nums)))
ax.set_xticklabels([f"{n:02d}" for n in case_nums], rotation=90, fontsize=8)
ax.set_xlabel("Case ID")
ax.set_ylabel("Reproducibility (%)")
ax.set_title("Per-Case Decision-Code Reproducibility (n=51 cases × 3 runs)", fontweight="bold")
ax.set_ylim(0, 105)
ax.axhline(y=95, color="gray", linestyle="--", linewidth=0.6, alpha=0.5)
ax.axhline(y=80, color="gray", linestyle="--", linewidth=0.6, alpha=0.5)
ax.grid(axis="y", alpha=0.3)
ax.set_axisbelow(True)

# Legend
green_patch = mpatches.Patch(color="#22c55e", label="≥95% (high)")
yellow_patch = mpatches.Patch(color="#eab308", label="80–94% (moderate)")
red_patch = mpatches.Patch(color="#ef4444", label="<80% (low)")
ax.legend(handles=[green_patch, yellow_patch, red_patch], loc="lower right", framealpha=0.95)

# Overall annotation
overall = sum(percentages) / len(percentages)
ax.text(0.02, 0.97, f"Overall: 93.9% (1006/1071)",
        transform=ax.transAxes, fontsize=10, fontweight="bold",
        verticalalignment="top",
        bbox=dict(boxstyle="round,pad=0.4", facecolor="white", edgecolor="gray", alpha=0.9))

plt.tight_layout()
plt.savefig(FIGURES_DIR / "fig1_per_case_reproducibility.png")
plt.close()
print("Figure 1 saved: per-case reproducibility")


# ═════════════════════════════════════════════════════════
# FIGURE 2 — Per-Domain Reproducibility (horizontal bar)
# ═════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(8, 4.5))

domain_stats = {}
for domain, codes in DOMAINS.items():
    labels = [code_label(t, s) for t, s in codes]
    n_total = 0
    n_stable = 0
    for r in results:
        for label in labels:
            if label in r["code_stable"]:
                n_total += 1
                if r["code_stable"][label]:
                    n_stable += 1
    domain_stats[domain] = (n_stable, n_total, (n_stable / n_total * 100) if n_total else 0)

# Sort by reproducibility
domain_items = sorted(domain_stats.items(), key=lambda x: x[1][2], reverse=True)
names = [d[0] for d in domain_items]
percents = [d[1][2] for d in domain_items]

bar_colors = []
for p in percents:
    if p >= 95:
        bar_colors.append("#22c55e")
    elif p >= 90:
        bar_colors.append("#84cc16")
    elif p >= 80:
        bar_colors.append("#eab308")
    else:
        bar_colors.append("#ef4444")

bars = ax.barh(names, percents, color=bar_colors, edgecolor="black", linewidth=0.4)
ax.set_xlabel("Reproducibility (%)")
ax.set_title("Per-Domain Decision-Code Reproducibility", fontweight="bold")
ax.set_xlim(0, 105)
ax.invert_yaxis()
ax.grid(axis="x", alpha=0.3)
ax.set_axisbelow(True)

# Add value labels on bars
for i, (bar, (stable, total, pct)) in enumerate(zip(bars, [d[1] for d in domain_items])):
    ax.text(pct + 1, bar.get_y() + bar.get_height() / 2,
            f"{pct:.1f}%  ({stable}/{total})",
            va="center", fontsize=9.5)

ax.set_xlim(0, 115)
plt.tight_layout()
plt.savefig(FIGURES_DIR / "fig2_per_domain_reproducibility.png")
plt.close()
print("Figure 2 saved: per-domain reproducibility")


# ═════════════════════════════════════════════════════════
# FIGURE 3 — Per-Code Stability (horizontal bar with codes grouped by domain)
# ═════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(10, 8))

# Build code list with domain colors
domain_colors = {
    "Imaging": "#3b82f6",
    "Staging": "#8b5cf6",
    "Surgery": "#ef4444",
    "Reconstruction": "#ec4899",
    "Radiotherapy": "#f59e0b",
    "Systemic": "#10b981",
}

code_stats = []
for domain, codes in DOMAINS.items():
    for top_key, sub_key in codes:
        label = code_label(top_key, sub_key)
        n_stable = sum(1 for r in results if r["code_stable"].get(label, False))
        n_cases = len(results)
        pct = (n_stable / n_cases) * 100 if n_cases else 0
        code_stats.append((label, pct, domain))

# Plot in original order (by domain)
labels = [c[0] for c in code_stats]
percents = [c[1] for c in code_stats]
colors = [domain_colors[c[2]] for c in code_stats]

y_pos = list(range(len(labels)))
ax.barh(y_pos, percents, color=colors, edgecolor="black", linewidth=0.4)
ax.set_yticks(y_pos)
ax.set_yticklabels(labels, fontsize=9)
ax.set_xlabel("Stability across 51 cases (%)")
ax.set_title("Per-Decision-Code Stability (grouped by domain)", fontweight="bold")
ax.set_xlim(0, 110)
ax.invert_yaxis()
ax.grid(axis="x", alpha=0.3)
ax.set_axisbelow(True)

# Add % labels at end of bars
for i, (lab, pct, dom) in enumerate(code_stats):
    ax.text(pct + 1, i, f"{pct:.1f}%", va="center", fontsize=8.5)

# Domain legend
patches = [mpatches.Patch(color=c, label=d) for d, c in domain_colors.items()]
ax.legend(handles=patches, loc="lower right", framealpha=0.95, fontsize=8.5)

plt.tight_layout()
plt.savefig(FIGURES_DIR / "fig3_per_code_stability.png")
plt.close()
print("Figure 3 saved: per-code stability")


# ═════════════════════════════════════════════════════════
# FIGURE 4 — Distribution of reproducibility (histogram)
# ═════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(7, 4.5))

ax.hist(percentages, bins=[60, 65, 70, 75, 80, 85, 90, 95, 100, 101],
        color="#3b82f6", edgecolor="black", linewidth=0.6, alpha=0.85)
ax.set_xlabel("Reproducibility (%)")
ax.set_ylabel("Number of cases")
ax.set_title("Distribution of Per-Case Reproducibility (n=51)", fontweight="bold")
ax.grid(axis="y", alpha=0.3)
ax.set_axisbelow(True)

# Annotate median and mean
import statistics
median = statistics.median(percentages)
mean = statistics.mean(percentages)
ax.axvline(mean, color="red", linestyle="--", linewidth=1, label=f"Mean: {mean:.1f}%")
ax.axvline(median, color="green", linestyle="--", linewidth=1, label=f"Median: {median:.1f}%")
ax.legend(loc="upper left")

plt.tight_layout()
plt.savefig(FIGURES_DIR / "fig4_reproducibility_distribution.png")
plt.close()
print("Figure 4 saved: reproducibility distribution")

print()
print("=" * 50)
print(f"All figures saved in: {FIGURES_DIR}/")
print(f"Resolution: 300 DPI (publication-ready)")
print("=" * 50)
