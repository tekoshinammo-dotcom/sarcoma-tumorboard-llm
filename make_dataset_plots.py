import statistics
"""
make_dataset_plots.py — Publication-quality figures of dataset characteristics.

Outputs 4 PNGs at 300 DPI in figures/dataset/:
  fig5_histology.png         — Histological subtype distribution
  fig6_location.png          — Anatomical location distribution  
  fig7_grade_age_sex.png     — Grade + age + sex multipanel
  fig8_dataset_overview.png  — Combined dashboard (optional)
"""

import csv
from collections import Counter
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

CSV_FILE = "dataset_characteristics.csv"
OUTPUT_DIR = Path("figures/dataset")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Publication style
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

# ─── Load data ───
rows = []
with open(CSV_FILE) as f:
    reader = csv.DictReader(f)
    for r in reader:
        rows.append(r)

n_total = len(rows)
print(f"Loaded {n_total} cases")


# ═══════════════════════════════════════════════════════════════
# FIGURE 5 — Histological subtype distribution (horizontal bar)
# ═══════════════════════════════════════════════════════════════
hist_counts = Counter(r["histology"] for r in rows)
items = sorted(hist_counts.items(), key=lambda x: x[1], reverse=True)

fig, ax = plt.subplots(figsize=(9, 6.5))

# Color by sarcoma family
def hist_color(name):
    n = name.lower()
    if "liposarcoma" in n or "lipomat" in n:
        return "#3b82f6"       # blue — liposarcoma family
    if "synovial" in n:
        return "#22c55e"       # green
    if "leiomyosarcoma" in n:
        return "#ef4444"       # red — smooth muscle
    if "rhabdomyosarcoma" in n:
        return "#f97316"       # orange — striated muscle
    if "myxofibrosarcoma" in n or "fibrosarc" in n:
        return "#a855f7"       # purple — fibroblastic
    if "undifferentiated" in n or "pleomorphic" in n:
        return "#ec4899"       # pink — UPS family
    if "dermatofibrosarcoma" in n or "desmoid" in n:
        return "#14b8a6"       # teal — fibrohistiocytic
    if "angiosarcoma" in n:
        return "#dc2626"       # dark red
    if "clear cell" in n or "epithelioid" in n or "alveolar" in n or "round cell" in n:
        return "#6366f1"       # indigo — translocation-associated
    return "#6b7280"           # gray — other/NOS

names = [n for n, c in items]
counts = [c for n, c in items]
colors = [hist_color(n) for n in names]

y_pos = list(range(len(names)))
bars = ax.barh(y_pos, counts, color=colors, edgecolor="black", linewidth=0.4)
ax.set_yticks(y_pos)
ax.set_yticklabels(names, fontsize=9)
ax.set_xlabel(f"Number of cases (n={n_total} total)")
ax.set_title("Histological Subtype Distribution", fontweight="bold")
ax.invert_yaxis()
ax.grid(axis="x", alpha=0.3)
ax.set_axisbelow(True)

# Add count + % labels
for i, (name, cnt) in enumerate(items):
    pct = (cnt / n_total) * 100
    ax.text(cnt + 0.15, i, f"{cnt} ({pct:.1f}%)", va="center", fontsize=8.5)

ax.set_xlim(0, max(counts) * 1.25)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "fig5_histology.png")
plt.close()
print("Figure 5 saved: histology distribution")


# ═══════════════════════════════════════════════════════════════
# FIGURE 6 — Anatomical location distribution (horizontal bar)
# ═══════════════════════════════════════════════════════════════
loc_counts = Counter(r["location"] for r in rows)
items = sorted(loc_counts.items(), key=lambda x: x[1], reverse=True)

fig, ax = plt.subplots(figsize=(8.5, 5))

# Color by region
def loc_color(name):
    n = name.lower()
    if any(x in n for x in ["thigh", "knee", "lower leg", "foot", "hip", "gluteal"]):
        return "#3b82f6"  # blue — lower extremity
    if any(x in n for x in ["shoulder", "upper arm", "forearm", "elbow", "hand", "wrist"]):
        return "#22c55e"  # green — upper extremity
    if any(x in n for x in ["chest", "abdomen", "back", "spine", "retroperitoneum", "pelvis"]):
        return "#f97316"  # orange — trunk/axial
    if any(x in n for x in ["head", "neck", "parotid", "face"]):
        return "#a855f7"  # purple — head & neck
    return "#6b7280"

names = [n for n, c in items]
counts = [c for n, c in items]
colors = [loc_color(n) for n in names]

y_pos = list(range(len(names)))
bars = ax.barh(y_pos, counts, color=colors, edgecolor="black", linewidth=0.4)
ax.set_yticks(y_pos)
ax.set_yticklabels(names, fontsize=9.5)
ax.set_xlabel(f"Number of cases (n={n_total} total)")
ax.set_title("Anatomical Location Distribution", fontweight="bold")
ax.invert_yaxis()
ax.grid(axis="x", alpha=0.3)
ax.set_axisbelow(True)

for i, (name, cnt) in enumerate(items):
    pct = (cnt / n_total) * 100
    ax.text(cnt + 0.2, i, f"{cnt} ({pct:.1f}%)", va="center", fontsize=8.5)

ax.set_xlim(0, max(counts) * 1.3)

# Legend
patches_list = [
    mpatches.Patch(color="#3b82f6", label="Lower extremity"),
    mpatches.Patch(color="#22c55e", label="Upper extremity"),
    mpatches.Patch(color="#f97316", label="Trunk / axial"),
    mpatches.Patch(color="#a855f7", label="Head & neck"),
]
ax.legend(handles=patches_list, loc="lower right", framealpha=0.95, fontsize=9)

plt.tight_layout()
plt.savefig(OUTPUT_DIR / "fig6_location.png")
plt.close()
print("Figure 6 saved: location distribution")


# ═══════════════════════════════════════════════════════════════
# FIGURE 7 — Multipanel: Grade + Age + Sex
# ═══════════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 3, figsize=(13, 4))

# --- Panel 1: Grade ---
ax = axes[0]
grade_counts = Counter(r["grade"] for r in rows)
grade_order = ["G1 / low-grade", "G2 / intermediate", "G3 / high-grade", "Not specified"]
grade_data = [(g, grade_counts.get(g, 0)) for g in grade_order if grade_counts.get(g, 0) > 0]

names = [g.split(" /")[0] for g, c in grade_data]
counts = [c for g, c in grade_data]
colors_grade = ["#22c55e", "#eab308", "#ef4444", "#9ca3af"][:len(names)]

bars = ax.bar(names, counts, color=colors_grade, edgecolor="black", linewidth=0.4)
ax.set_ylabel("Number of cases")
ax.set_title("Tumor Grade", fontweight="bold")
ax.grid(axis="y", alpha=0.3)
ax.set_axisbelow(True)
for bar, cnt in zip(bars, counts):
    pct = (cnt / n_total) * 100
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.4,
            f"{cnt}\n({pct:.1f}%)", ha="center", fontsize=9, fontweight="bold")
ax.set_ylim(0, max(counts) * 1.25)

# --- Panel 2: Age distribution (histogram) ---
ax = axes[1]
ages = [int(r["age"]) for r in rows if r["age"] and r["age"] != ""]
ax.hist(ages, bins=[20, 30, 40, 50, 60, 70, 80, 90, 100],
        color="#3b82f6", edgecolor="black", linewidth=0.6, alpha=0.85)
ax.set_xlabel("Age (years)")
ax.set_ylabel("Number of cases")
ax.set_title(f"Age Distribution (n={len(ages)})", fontweight="bold")
ax.grid(axis="y", alpha=0.3)
ax.set_axisbelow(True)
median_age = statistics.median(ages)
mean_age = sum(ages) / len(ages)
ax.axvline(median_age, color="red", linestyle="--", linewidth=1, label=f"Median: {median_age:g}y")
ax.axvline(mean_age, color="darkblue", linestyle=":", linewidth=1, label=f"Mean: {mean_age:.1f}y")
ax.legend(loc="upper left", fontsize=8.5)

# --- Panel 3: Sex distribution ---
ax = axes[2]
sex_counts = Counter(r["sex"] for r in rows if r["sex"] and r["sex"] != "")
sex_order = ["Female", "Male"]
sex_data = [(s, sex_counts.get(s, 0)) for s in sex_order]

names = [s for s, c in sex_data]
counts = [c for s, c in sex_data]
colors_sex = ["#ec4899", "#3b82f6"]

bars = ax.bar(names, counts, color=colors_sex, edgecolor="black", linewidth=0.4)
ax.set_ylabel("Number of cases")
ax.set_title(f"Sex Distribution (n={sum(counts)})", fontweight="bold")
ax.grid(axis="y", alpha=0.3)
ax.set_axisbelow(True)
for bar, cnt in zip(bars, counts):
    pct = (cnt / n_total) * 100
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
            f"{cnt}\n({pct:.1f}%)", ha="center", fontsize=10, fontweight="bold")
ax.set_ylim(0, max(counts) * 1.25)

plt.tight_layout()
plt.savefig(OUTPUT_DIR / "fig7_grade_age_sex.png")
plt.close()
print("Figure 7 saved: grade + age + sex multipanel")


# ═══════════════════════════════════════════════════════════════
# FIGURE 8 — Dataset overview dashboard (combined)
# ═══════════════════════════════════════════════════════════════
fig = plt.figure(figsize=(13, 9))
gs = fig.add_gridspec(2, 2, hspace=0.38, wspace=0.30,
                      left=0.07, right=0.96, top=0.94, bottom=0.07)

# Top-left: Top 10 histologies
ax1 = fig.add_subplot(gs[0, 0])
hist_top = Counter(r["histology"] for r in rows).most_common(10)
names1 = [n for n, c in hist_top]
counts1 = [c for n, c in hist_top]
colors1 = [hist_color(n) for n in names1]
y1 = list(range(len(names1)))
ax1.barh(y1, counts1, color=colors1, edgecolor="black", linewidth=0.4)
ax1.set_yticks(y1)
ax1.set_yticklabels([n if len(n) < 35 else n[:32]+"..." for n in names1], fontsize=8.5)
ax1.set_xlabel("Cases (n)")
ax1.set_title("Top 10 Histological Subtypes", fontweight="bold", fontsize=11.5)
ax1.invert_yaxis()
ax1.grid(axis="x", alpha=0.3)
ax1.set_axisbelow(True)

# Top-right: Top 8 locations
ax2 = fig.add_subplot(gs[0, 1])
loc_top = Counter(r["location"] for r in rows).most_common(8)
names2 = [n for n, c in loc_top]
counts2 = [c for n, c in loc_top]
colors2 = [loc_color(n) for n in names2]
y2 = list(range(len(names2)))
ax2.barh(y2, counts2, color=colors2, edgecolor="black", linewidth=0.4)
ax2.set_yticks(y2)
ax2.set_yticklabels(names2, fontsize=9)
ax2.set_xlabel("Cases (n)")
ax2.set_title("Top 8 Anatomical Locations", fontweight="bold", fontsize=11.5)
ax2.invert_yaxis()
ax2.grid(axis="x", alpha=0.3)
ax2.set_axisbelow(True)

# Bottom-left: Grade
ax3 = fig.add_subplot(gs[1, 0])
grade_counts = Counter(r["grade"] for r in rows)
grade_order = ["G1 / low-grade", "G2 / intermediate", "G3 / high-grade", "Not specified"]
grade_data = [(g.split(" /")[0], grade_counts.get(g, 0)) for g in grade_order if grade_counts.get(g, 0) > 0]
names3 = [g for g, c in grade_data]
counts3 = [c for g, c in grade_data]
colors3 = ["#22c55e", "#eab308", "#ef4444", "#9ca3af"][:len(names3)]
bars = ax3.bar(names3, counts3, color=colors3, edgecolor="black", linewidth=0.4)
ax3.set_ylabel("Cases (n)")
ax3.set_title("Tumor Grade", fontweight="bold", fontsize=11.5)
ax3.grid(axis="y", alpha=0.3)
ax3.set_axisbelow(True)
for bar, cnt in zip(bars, counts3):
    pct = (cnt / n_total) * 100
    ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.4,
             f"{cnt} ({pct:.1f}%)", ha="center", fontsize=9, fontweight="bold")
ax3.set_ylim(0, max(counts3) * 1.20)

# Bottom-right: Age histogram
ax4 = fig.add_subplot(gs[1, 1])
ages = [int(r["age"]) for r in rows if r["age"] and r["age"] != ""]
ax4.hist(ages, bins=[20, 30, 40, 50, 60, 70, 80, 90, 100],
         color="#3b82f6", edgecolor="black", linewidth=0.6, alpha=0.85)
ax4.set_xlabel("Age (years)")
ax4.set_ylabel("Cases (n)")
ax4.set_title(f"Age Distribution (n={len(ages)})", fontweight="bold", fontsize=11.5)
ax4.grid(axis="y", alpha=0.3)
ax4.set_axisbelow(True)
median_age = statistics.median(ages)
ax4.axvline(median_age, color="red", linestyle="--", linewidth=1.2, label=f"Median: {median_age:g}y")
ax4.legend(loc="upper left", fontsize=9)

fig.suptitle(f"Sarcoma Pilot Dataset — Demographic & Clinicopathological Overview (n={n_total})",
             fontsize=13.5, fontweight="bold", y=0.985)
plt.savefig(OUTPUT_DIR / "fig8_dataset_overview.png")
plt.close()
print("Figure 8 saved: dataset overview dashboard")

print()
print("=" * 50)
print(f"All figures saved in: {OUTPUT_DIR}/")
print("=" * 50)
