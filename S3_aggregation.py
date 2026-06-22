"""
SUPPLEMENTARY FILE 4 — Reproducibility Aggregation Script

Manuscript: Schema-enforced LLM framework for sarcoma tumor board
             simulation: a methodology development and reproducibility
             pilot study

File generated: 2026-05-05 11:55:51
SHA-256 hash (first 12 chars): 42f24ee80cb3

This script computes the reproducibility metrics reported in the
main manuscript:

  - Per-case reproducibility (proportion of stable codes across 3 runs)
  - Per-code stability across all 51 cases
  - Per-domain reproducibility aggregated within clinical domains
  - Strict-equality comparison of decision-code values

Outputs:
  - Markdown report (with table formatting)
  - CSV data export (per-case detail; included as S5)
  - Console output for inspection

Usage: python3 aggregate_v2.py [--markdown] [--csv]
"""

"""
aggregate_v2.py — Reproducibility analysis across all sarcoma cases.
"""

import json
import glob
import os
import sys
from datetime import datetime

OUTPUTS_DIR = "outputs_v2"

DOMAINS = {
    "Imaging": [
        ("imaging_recommended", "MRI"),
        ("imaging_recommended", "CT"),
        ("imaging_recommended", "XR"),
        ("imaging_recommended", "US"),
        ("imaging_recommended", "PETCT"),
    ],
    "Staging": [
        ("staging_recommended", "CT_CHEST"),
        ("staging_recommended", "CT_ABD_PEL"),
        ("staging_recommended", "OTHER"),
    ],
    "Surgery": [
        ("surgery_decision", None),
        ("margins_goal", None),
    ],
    "Reconstruction": [
        ("recon_decision", None),
        ("functional_recon", "NERVE_TRANSFER"),
        ("functional_recon", "TENDON_RECON"),
        ("functional_recon", "VASCULAR_RECON"),
    ],
    "Radiotherapy": [
        ("rt_decision", None),
        ("rt_dose", "GY_TOTAL"),
        ("rt_dose", "FRACTIONS"),
    ],
    "Systemic": [
        ("systemic_decision", None),
        ("chemo_1l", None),
        ("chemo_2l", None),
        ("io_target", None),
    ],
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


def find_runs_for_case(case_id):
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
    run_files = find_runs_for_case(case_id)
    if len(run_files) < 2:
        return None
    runs = []
    for f in run_files:
        with open(f) as fp:
            runs.append(json.load(fp))
    code_stable = {}
    code_values = {}
    for top_key, sub_key in ALL_CODES:
        values = [get_value(run, top_key, sub_key) for run in runs]
        all_same = all(v == values[0] for v in values)
        code_stable[code_label(top_key, sub_key)] = all_same
        code_values[code_label(top_key, sub_key)] = values
    return {
        "case_id": case_id,
        "n_runs": len(runs),
        "code_stable": code_stable,
        "code_values": code_values,
    }


def domain_stability(results):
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
        domain_stats[domain] = {
            "stable": n_stable,
            "total": n_total,
            "pct": (n_stable / n_total * 100) if n_total else 0,
        }
    return domain_stats


def main():
    output_md = "--markdown" in sys.argv
    output_csv = "--csv" in sys.argv

    case_ids = get_all_case_ids()
    results = [analyze_case(cid) for cid in case_ids]
    results = [r for r in results if r]

    if not results:
        print("No cases with sufficient runs.")
        return

    print("=" * 73)
    print("SARCOMA TUMOR BOARD LLM — REPRODUCIBILITY ANALYSIS (v2)")
    print("=" * 73)
    print()
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Cases analyzed: {len(results)}")
    print(f"Decision codes per case: {len(ALL_CODES)}")
    total_runs = sum(r["n_runs"] for r in results)
    print(f"Total LLM runs: {total_runs}")
    print()

    print("-" * 73)
    print("PER-CASE REPRODUCIBILITY")
    print("-" * 73)
    print(f"{'Case':<10} {'Runs':<6} {'Stable':<10} {'Reproducibility':<15}")
    print("-" * 73)

    total_stable = 0
    total_codes = 0
    perfect_cases = 0
    for r in results:
        n_stable = sum(1 for v in r["code_stable"].values() if v)
        n_total = len(r["code_stable"])
        pct = (n_stable / n_total) * 100 if n_total else 0
        marker = " ✓" if pct == 100 else ""
        if pct == 100:
            perfect_cases += 1
        print(f"{r['case_id']:<10} {r['n_runs']:<6} {n_stable}/{n_total:<8} {pct:>6.1f}%{marker}")
        total_stable += n_stable
        total_codes += n_total

    overall_pct = (total_stable / total_codes) * 100 if total_codes else 0
    print("-" * 73)
    print(f"{'OVERALL':<10} {'':<6} {total_stable}/{total_codes:<8} {overall_pct:>6.1f}%")
    print()
    print(f"Cases with 100% reproducibility: {perfect_cases}/{len(results)} ({perfect_cases/len(results)*100:.1f}%)")
    print()

    print("-" * 73)
    print("PER-DOMAIN REPRODUCIBILITY")
    print("-" * 73)
    print(f"{'Domain':<20} {'Stable':<12} {'Reproducibility':<15}")
    print("-" * 73)

    domain_stats = domain_stability(results)
    for domain, stats in domain_stats.items():
        print(f"{domain:<20} {stats['stable']}/{stats['total']:<10} {stats['pct']:>6.1f}%")

    print()
    print("-" * 73)
    print("PER-CODE STABILITY (across all cases)")
    print("-" * 73)
    print(f"{'Decision Code':<35} {'Stable':<12} {'Stability':<10}")
    print("-" * 73)

    for top_key, sub_key in ALL_CODES:
        label = code_label(top_key, sub_key)
        n_stable = sum(1 for r in results if r["code_stable"].get(label, False))
        n_cases = len(results)
        pct = (n_stable / n_cases) * 100 if n_cases else 0
        print(f"{label:<35} {n_stable}/{n_cases:<10} {pct:>6.1f}%")

    print()
    print("-" * 73)
    print("INSTABILITY DETAILS (where runs disagreed)")
    print("-" * 73)

    found_any = False
    for r in results:
        for label, stable in r["code_stable"].items():
            if not stable:
                found_any = True
                vals = r["code_values"][label]
                display = []
                for v in vals:
                    s = str(v)
                    if len(s) > 60:
                        s = s[:57] + "..."
                    display.append(s)
                print(f"  {r['case_id']} — {label}:")
                for i, v in enumerate(display):
                    print(f"    Run {i+1}: {v}")
                print()

    if not found_any:
        print("  None — all codes stable across all runs.")

    print("=" * 73)

    if output_md:
        out_path = f"reproducibility_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        with open(out_path, "w") as f:
            f.write(f"# Sarcoma Tumor Board LLM — Reproducibility Report\n\n")
            f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(f"**Cases:** {len(results)} | **Total runs:** {total_runs} | **Codes per case:** {len(ALL_CODES)}\n\n")
            f.write(f"## Headline Result\n\n")
            f.write(f"- Overall reproducibility: **{overall_pct:.1f}%** ({total_stable}/{total_codes} stable code-instances)\n")
            f.write(f"- Cases with 100% reproducibility: **{perfect_cases}/{len(results)}** ({perfect_cases/len(results)*100:.1f}%)\n\n")
            f.write(f"## Per-Domain Reproducibility\n\n")
            f.write(f"| Domain | Stable / Total | Reproducibility |\n")
            f.write(f"|---|---|---|\n")
            for domain, stats in domain_stats.items():
                f.write(f"| {domain} | {stats['stable']}/{stats['total']} | {stats['pct']:.1f}% |\n")
            f.write(f"\n## Per-Case Reproducibility\n\n")
            f.write(f"| Case | Runs | Stable | Reproducibility |\n")
            f.write(f"|---|---|---|---|\n")
            for r in results:
                n_stable = sum(1 for v in r["code_stable"].values() if v)
                n_total = len(r["code_stable"])
                pct = (n_stable / n_total) * 100 if n_total else 0
                f.write(f"| {r['case_id']} | {r['n_runs']} | {n_stable}/{n_total} | {pct:.1f}% |\n")
        print(f"\nMarkdown report saved: {out_path}")

    if output_csv:
        out_path = f"reproducibility_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        with open(out_path, "w") as f:
            headers = ["case_id", "n_runs", "stable_total", "reproducibility_pct"]
            for top_key, sub_key in ALL_CODES:
                headers.append(code_label(top_key, sub_key) + "_stable")
            f.write(",".join(headers) + "\n")
            for r in results:
                n_stable = sum(1 for v in r["code_stable"].values() if v)
                n_total = len(r["code_stable"])
                pct = (n_stable / n_total) * 100 if n_total else 0
                row = [r["case_id"], str(r["n_runs"]), f"{n_stable}/{n_total}", f"{pct:.1f}"]
                for top_key, sub_key in ALL_CODES:
                    label = code_label(top_key, sub_key)
                    row.append("1" if r["code_stable"].get(label, False) else "0")
                f.write(",".join(row) + "\n")
        print(f"CSV data saved: {out_path}")


if __name__ == "__main__":
    main()
