"""
make_overview_figure.py — Didactic overview figure (v4, fixed captions).

Fixes from v3:
  - "n=51 cases" caption no longer overlaps with "de-identified" caption
  - Box 2 (system prompt + schema) is larger so text fits cleanly
  - "Methodological innovation" caption visually clearly tied to Box 2

Output: figures/fig_overview.png (300 DPI, publication-ready)
"""

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from pathlib import Path

OUTPUT_DIR = Path("figures")
OUTPUT_DIR.mkdir(exist_ok=True)

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})

# Color palette
C_INPUT = "#E0F2FE"
C_INPUT_DK = "#0284C7"
C_PROCESS = "#FEF3C7"
C_PROCESS_DK = "#D97706"
C_OUTPUT = "#DCFCE7"
C_OUTPUT_DK = "#16A34A"
C_PROBLEM = "#FEE2E2"
C_PROBLEM_DK = "#DC2626"
C_TEXT = "#1F2937"
C_GRAY = "#9CA3AF"


def box(ax, x, y, w, h, text, color, edge_color,
        fontsize=10, fontweight="normal", italic=False):
    rect = FancyBboxPatch((x, y), w, h,
                          boxstyle="round,pad=0.02,rounding_size=0.05",
                          linewidth=1.8, edgecolor=edge_color,
                          facecolor=color, zorder=2)
    ax.add_patch(rect)
    style = "italic" if italic else "normal"
    ax.text(x + w/2, y + h/2, text, ha="center", va="center",
            fontsize=fontsize, fontweight=fontweight, color=C_TEXT,
            style=style, zorder=3)


def arrow(ax, x1, y1, x2, y2, color=C_GRAY, lw=2):
    arr = FancyArrowPatch((x1, y1), (x2, y2),
                          arrowstyle="-|>", mutation_scale=18,
                          color=color, linewidth=lw, zorder=1)
    ax.add_patch(arr)


# ════════════════════════════════════════════════════════════════
# FIGURE
# ════════════════════════════════════════════════════════════════
fig = plt.figure(figsize=(13, 13))
gs = fig.add_gridspec(2, 1, height_ratios=[1.0, 1.05], hspace=0.30)


# ┌─────────────────────────────────────────────────────────────┐
# │ PANEL A: Horizontal Pipeline                                │
# └─────────────────────────────────────────────────────────────┘
ax = fig.add_subplot(gs[0])
ax.set_xlim(0, 14)
ax.set_ylim(0, 10)
ax.axis("off")
ax.set_title("A.  Schema-enforced LLM pipeline for sarcoma tumor board simulation",
             fontsize=13.5, fontweight="bold", loc="left", pad=12, color=C_TEXT)

# ─── Step 1: Input case ───
box(ax, 0.2, 7.2, 2.6, 1.5,
    "1. Anonymized\nsarcoma case (text)",
    C_INPUT, C_INPUT_DK, fontsize=10.5, fontweight="bold")
# Combined caption (one line, less crowded)
ax.text(1.5, 6.75, "n = 51 cases  ·  de-identified",
        fontsize=8.5, ha="center", color=C_INPUT_DK, fontweight="bold")
ax.text(1.5, 6.4, "(no names, dates, sites)",
        fontsize=8, ha="center", color=C_GRAY, style="italic")

# Arrow 1 → 2
arrow(ax, 2.9, 7.95, 3.55, 7.95, color=C_INPUT_DK, lw=2.4)

# ─── Step 2: System prompt + Schema (BIGGER) ───
box(ax, 3.65, 6.5, 3.8, 2.7,
    "2. System prompt\n(7 prompting techniques)\n\n+\n\nPydantic schema\n(21 codes, 6 domains)",
    C_PROCESS, C_PROCESS_DK, fontsize=10, fontweight="bold")
# Caption directly below box, prominently styled
ax.text(5.55, 6.1, "★ Methodological innovation",
        fontsize=9, ha="center", color=C_PROCESS_DK,
        fontweight="bold", style="italic")

# Arrow 2 → 3
arrow(ax, 7.55, 7.95, 8.2, 7.95, color=C_PROCESS_DK, lw=2.4)

# ─── Step 3: LLM ───
box(ax, 8.3, 7.2, 2.6, 1.5,
    "3. Claude Opus 4.5\nTool-use API\n(temperature 0.0)",
    C_PROCESS, C_PROCESS_DK, fontsize=10, fontweight="bold")
ax.text(9.6, 6.75, "schema validated application-side",
        fontsize=8, ha="center", color=C_GRAY, style="italic")
ax.text(9.6, 6.4, "(Pydantic, after response)",
        fontsize=8, ha="center", color=C_GRAY, style="italic")

# Arrow 3 → 4
arrow(ax, 11.0, 7.95, 11.65, 7.95, color=C_PROCESS_DK, lw=2.4)

# ─── Step 4: Structured output ───
box(ax, 11.75, 7.2, 2.0, 1.5,
    "4. Structured\nJSON output",
    C_OUTPUT, C_OUTPUT_DK, fontsize=10.5, fontweight="bold")
ax.text(12.75, 6.75, "21 decision codes",
        fontsize=8.5, ha="center", color=C_OUTPUT_DK, fontweight="bold")

# Sample JSON below step 4
sample_codes = (
    "surgery_decision: wide_excision\n"
    "margins_goal: R0_intended\n"
    "rt_decision: adjuvant\n"
    "systemic_decision: no"
)
ax.text(12.75, 5.4, sample_codes,
        fontsize=7.8, ha="center", va="center",
        color=C_OUTPUT_DK, family="monospace",
        bbox=dict(boxstyle="round,pad=0.4", facecolor="white",
                  edgecolor=C_OUTPUT_DK, linewidth=1.2))

# ─── Reproducibility section header ───
ax.text(7.0, 4.0,
        "Each case processed 3 times under identical input",
        fontsize=11, ha="center", color=C_TEXT, fontweight="bold")

# Three run boxes
for i, x_run in enumerate([3.5, 6.5, 9.5]):
    box(ax, x_run, 2.4, 1.5, 1.0,
        f"Run {i+1}",
        C_OUTPUT, C_OUTPUT_DK, fontsize=10.5, fontweight="bold")

# Vertical dashed line from output box down to runs level
ax.plot([12.75, 12.75], [7.2, 2.9], color=C_GRAY, lw=1.2, ls="--", zorder=1)
# Horizontal dashed line from output column to leftmost run
ax.plot([12.75, 3.5 + 0.75], [2.9, 2.9],
        color=C_GRAY, lw=1.2, ls="--", zorder=1)
# Drop-down arrows from horizontal line to each run
for x_run in [3.5, 6.5, 9.5]:
    arrow(ax, x_run + 0.75, 2.9, x_run + 0.75, 3.45,
          color=C_GRAY, lw=1.2)

# Compare arrow
arrow(ax, 7.0, 2.3, 7.0, 1.85, color=C_OUTPUT_DK, lw=2.2)

# Compare box
box(ax, 3.5, 0.4, 7.0, 1.4,
    "Compare 21 decision codes across all 3 runs\n"
    "Reproducibility = % of codes identical in every run",
    C_OUTPUT, C_OUTPUT_DK, fontsize=10.5, fontweight="bold")

# Result highlight box
box(ax, 11.0, 0.4, 2.9, 1.4,
    "Result\n94.0% reproducibility\n(51 cases, 154 runs)",
    "#FFFDF5", C_OUTPUT_DK, fontsize=10, fontweight="bold")


# ┌─────────────────────────────────────────────────────────────┐
# │ PANEL B: Without vs. With schema enforcement                │
# └─────────────────────────────────────────────────────────────┘
ax = fig.add_subplot(gs[1])
ax.set_xlim(0, 14)
ax.set_ylim(0, 10)
ax.axis("off")
ax.set_title("B.  Why schema enforcement matters: free-text vs. structured output",
             fontsize=13.5, fontweight="bold", loc="left", pad=12, color=C_TEXT)


# ─── LEFT SIDE: WITHOUT schema enforcement ───
ax.text(3.5, 9.2, "WITHOUT schema enforcement",
        fontsize=12, fontweight="bold", ha="center", color=C_PROBLEM_DK)
ax.text(3.5, 8.75, "(typical free-text LLM output)",
        fontsize=9, ha="center", color=C_GRAY, style="italic")

# Free-text problem box
box(ax, 0.5, 3.4, 6.0, 5.0, "", C_PROBLEM, C_PROBLEM_DK)

# Render text lines inside box
problem_lines = [
    ("Recommendation:", "header"),
    ("", "spacer"),
    ("\u201CPer ESMO 2024 guidelines, this patient", "problem"),
    ("should receive doxorubicin + ifosfamide.", "normal"),
    ("5-year survival is approximately 65%.", "problem"),
    ("", "spacer"),
    ("Surveillance Plan:", "problem"),
    ("Follow-up every 3 months...", "normal"),
    ("", "spacer"),
    ("Clinical Trial:", "problem"),
    ("Consider NCT0123456 (STRASS-2)...\u201D", "problem"),
]

y_start = 8.0
for i, (line, kind) in enumerate(problem_lines):
    y_pos = y_start - i * 0.4
    color = C_TEXT if kind == "normal" else C_PROBLEM_DK
    fw = "bold" if kind in ("header", "problem") else "normal"
    if line:
        ax.text(3.5, y_pos, line, fontsize=9, ha="center",
                color=color, fontweight=fw)

# Problem list below the box
problems_list = [
    "Fabricated guideline reference",
    "Made-up survival statistic",
    "Unauthorized section invented",
    "Invented clinical trial citation",
]
y_problem = 2.9
for i, p in enumerate(problems_list):
    ax.text(0.8, y_problem - i*0.35, "X",
            fontsize=10, color=C_PROBLEM_DK, fontweight="bold")
    ax.text(1.2, y_problem - i*0.35, p,
            fontsize=9.5, ha="left", color=C_PROBLEM_DK,
            fontweight="bold")

# Summary banner
ax.text(3.5, 0.85,
        "HALLUCINATIONS + LOW REPRODUCIBILITY",
        fontsize=10.5, ha="center", fontweight="bold",
        color=C_PROBLEM_DK,
        bbox=dict(boxstyle="round,pad=0.4", facecolor=C_PROBLEM,
                  edgecolor=C_PROBLEM_DK, linewidth=1.5))


# ─── RIGHT SIDE: WITH schema enforcement ───
ax.text(10.5, 9.2, "WITH schema enforcement",
        fontsize=12, fontweight="bold", ha="center", color=C_OUTPUT_DK)
ax.text(10.5, 8.75, "(this study)",
        fontsize=9, ha="center", color=C_GRAY, style="italic")

# JSON box
box(ax, 7.5, 3.4, 6.0, 5.0, "", C_OUTPUT, C_OUTPUT_DK)

schema_text = (
    "{\n"
    '  "surgery_decision": "wide_excision",\n'
    '  "margins_goal": "R0_intended",\n'
    '  "recon_decision": "local_flap",\n'
    '  "rt_decision": "adjuvant",\n'
    '  "rt_dose": {\n'
    '    "GY_TOTAL": 60,\n'
    '    "FRACTIONS": 30\n'
    '  },\n'
    '  "systemic_decision": "no",\n'
    '  "chemo_1l": "none",\n'
    '  "imaging_recommended": {\n'
    '    "MRI": true,\n'
    '    "CT": true,\n'
    '    "PETCT": false\n'
    '  }\n'
    "}"
)
ax.text(10.5, 5.9, schema_text,
        fontsize=8.5, ha="center", va="center",
        family="monospace", color=C_OUTPUT_DK)

# Benefits list
benefits_list = [
    "Only allowed values (controlled vocabulary)",
    "No invented guidelines possible",
    "Type constraints checked automatically",
    "Conditional logic specified in the prompt",
]
y_benefit = 2.9
for i, b in enumerate(benefits_list):
    ax.text(7.8, y_benefit - i*0.35, "+",
            fontsize=12, color=C_OUTPUT_DK, fontweight="bold")
    ax.text(8.15, y_benefit - i*0.35, b,
            fontsize=9.5, ha="left", color=C_OUTPUT_DK,
            fontweight="bold")

# Summary banner
ax.text(10.5, 0.85,
        "94.0% REPRODUCIBLE · NO H1–H3 INSTANCES DETECTED",
        fontsize=10.5, ha="center", fontweight="bold",
        color=C_OUTPUT_DK,
        bbox=dict(boxstyle="round,pad=0.4", facecolor=C_OUTPUT,
                  edgecolor=C_OUTPUT_DK, linewidth=1.5))


# ────────────────────────────────────────────────────────────────
# Save
# ────────────────────────────────────────────────────────────────
output_file = OUTPUT_DIR / "fig_overview.png"
plt.savefig(output_file, bbox_inches="tight", facecolor="white", pad_inches=0.4)
plt.close()
print(f"Overview figure saved: {output_file}")
print(f"Resolution: 300 DPI, publication-ready")
print(f"\nOpen with: open {output_file}")
