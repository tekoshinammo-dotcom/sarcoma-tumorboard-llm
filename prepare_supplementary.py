"""
prepare_supplementary.py — Bundles all supplementary material for journal submission.

Creates 5 files in supplementary/ directory:
  S1_system_prompt.txt     — Full system prompt (schema v4) with metadata header
  S2_schema.py             — Pydantic schema source code
  S3_anonymization.py      — Anonymization script + audit log structure description
  S4_aggregation.py        — Reproducibility analysis script
  S5_per_case_reproducibility.csv — Detailed per-case results

Each file gets a descriptive header explaining its purpose for reviewers.
"""

import shutil
import hashlib
from pathlib import Path
from datetime import datetime

SUPP_DIR = Path("supplementary")
SUPP_DIR.mkdir(exist_ok=True)


def file_hash(filepath):
    """Compute SHA-256 hash, return first 12 hex chars."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        h.update(f.read())
    return h.hexdigest()[:12]


def add_header(content, header_text, target_path):
    """Prepend a comment header to a file."""
    if target_path.suffix == ".py":
        comment_block = f'"""\n{header_text}\n"""\n\n'
    else:
        comment_block = f"{header_text}\n\n{'=' * 70}\n\n"
    
    with open(target_path, "w", encoding="utf-8") as f:
        f.write(comment_block + content)


# ─── S1: System Prompt ─────────────────────────────────────────
src = Path("system_prompt_v2.txt")
dest = SUPP_DIR / "S1_system_prompt_v4.txt"

if src.exists():
    with open(src, "r", encoding="utf-8") as f:
        prompt_content = f.read()
    
    src_hash = file_hash(src)
    header = (
        f"SUPPLEMENTARY FILE 1\n"
        f"System Prompt — Schema v4 (final version used in this study)\n\n"
        f"Manuscript: Schema-enforced LLM framework for sarcoma tumor board\n"
        f"             simulation: a methodology development and reproducibility\n"
        f"             pilot study\n\n"
        f"File generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"SHA-256 hash (first 12 chars): {src_hash}\n"
        f"Source character count: {len(prompt_content)}\n\n"
        f"This is the exact system prompt text used by Anthropic Claude Opus 4.5\n"
        f"(temperature 0.0, max_tokens 4000) for all 154 LLM runs reported in\n"
        f"the manuscript. The prompt combines seven prompting techniques:\n"
        f"role prompting, rule-based prompting, negative prompting, schema-\n"
        f"constrained output, few-shot semantic anchoring, conditional logic\n"
        f"encoding, and controlled vocabulary."
    )
    add_header(prompt_content, header, dest)
    print(f"✅ S1: {dest} (hash: {src_hash})")
else:
    print(f"⚠️  S1: source not found ({src}) — skipped")


# ─── S2: Pydantic Schema ───────────────────────────────────────
src = Path("schema.py")
dest = SUPP_DIR / "S2_schema_v4.py"

if src.exists():
    with open(src, "r", encoding="utf-8") as f:
        schema_content = f.read()
    
    src_hash = file_hash(src)
    header = (
        f"SUPPLEMENTARY FILE 2 — Pydantic Schema Source Code (Schema v4)\n\n"
        f"Manuscript: Schema-enforced LLM framework for sarcoma tumor board\n"
        f"             simulation: a methodology development and reproducibility\n"
        f"             pilot study\n\n"
        f"File generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"SHA-256 hash (first 12 chars): {src_hash}\n"
        f"Pydantic version: 2.13.3\n"
        f"Python version: 3.13\n\n"
        f"This file defines all 21 decision codes across 9 clinical domains\n"
        f"(see Table 1 in the main manuscript). Strict Literal types enforce\n"
        f"controlled vocabularies; the schema is validated by Anthropic's\n"
        f"tool-use API at the inference layer.\n\n"
        f"Conditional logic constraints (e.g., systemic_decision='no' forces\n"
        f"chemo_1l='none') are enforced via Pydantic field_validators."
    )
    add_header(schema_content, header, dest)
    print(f"✅ S2: {dest} (hash: {src_hash})")
else:
    print(f"⚠️  S2: source not found ({src}) — skipped")


# ─── S3: Anonymization Script ──────────────────────────────────
src = Path("anonymize_cases.py")
dest = SUPP_DIR / "S3_anonymization.py"

if src.exists():
    with open(src, "r", encoding="utf-8") as f:
        anon_content = f.read()
    
    src_hash = file_hash(src)
    header = (
        f"SUPPLEMENTARY FILE 3 — Anonymization Script\n\n"
        f"Manuscript: Schema-enforced LLM framework for sarcoma tumor board\n"
        f"             simulation: a methodology development and reproducibility\n"
        f"             pilot study\n\n"
        f"File generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"SHA-256 hash (first 12 chars): {src_hash}\n\n"
        f"This script processes raw clinical case texts and produces fully\n"
        f"de-identified versions for LLM submission. Substitutions performed:\n\n"
        f"  - Patient names → removed\n"
        f"  - Dates of birth → removed (only age/sex retained)\n"
        f"  - Specific calendar dates → [DATE] placeholder\n"
        f"  - Standalone years → [YEAR] placeholder\n"
        f"  - Hospital names → generic descriptor\n"
        f"  - Named clinical personnel → generic role descriptor\n\n"
        f"The script writes a per-case audit log documenting all substitutions.\n"
        f"After automated processing, every case file was manually reviewed for\n"
        f"residual identifiers prior to inclusion in the LLM run.\n\n"
        f"Source case data remain at the institution due to data protection\n"
        f"requirements. Aggregated, anonymized case texts may be shared with\n"
        f"reviewers upon request, subject to institutional data sharing policy."
    )
    add_header(anon_content, header, dest)
    print(f"✅ S3: {dest} (hash: {src_hash})")
else:
    print(f"⚠️  S3: source not found ({src}) — skipped")


# ─── S4: Aggregation Script ────────────────────────────────────
src = Path("aggregate_v2.py")
dest = SUPP_DIR / "S4_aggregation.py"

if src.exists():
    with open(src, "r", encoding="utf-8") as f:
        agg_content = f.read()
    
    src_hash = file_hash(src)
    header = (
        f"SUPPLEMENTARY FILE 4 — Reproducibility Aggregation Script\n\n"
        f"Manuscript: Schema-enforced LLM framework for sarcoma tumor board\n"
        f"             simulation: a methodology development and reproducibility\n"
        f"             pilot study\n\n"
        f"File generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"SHA-256 hash (first 12 chars): {src_hash}\n\n"
        f"This script computes the reproducibility metrics reported in the\n"
        f"main manuscript:\n\n"
        f"  - Per-case reproducibility (proportion of stable codes across 3 runs)\n"
        f"  - Per-code stability across all 51 cases\n"
        f"  - Per-domain reproducibility aggregated within clinical domains\n"
        f"  - Strict-equality comparison of decision-code values\n\n"
        f"Outputs:\n"
        f"  - Markdown report (with table formatting)\n"
        f"  - CSV data export (per-case detail; included as S5)\n"
        f"  - Console output for inspection\n\n"
        f"Usage: python3 aggregate_v2.py [--markdown] [--csv]"
    )
    add_header(agg_content, header, dest)
    print(f"✅ S4: {dest} (hash: {src_hash})")
else:
    print(f"⚠️  S4: source not found ({src}) — skipped")


# ─── S5: Per-case Reproducibility Detail (CSV) ─────────────────
# Find the most recent CSV
csv_files = sorted(Path(".").glob("reproducibility_data_*.csv"))
if csv_files:
    src = csv_files[-1]
    dest = SUPP_DIR / "S5_per_case_reproducibility.csv"
    shutil.copy(src, dest)
    
    # CSV doesn't take comment headers, so we add a separate readme
    readme_dest = SUPP_DIR / "S5_per_case_reproducibility_README.txt"
    src_hash = file_hash(src)
    with open(readme_dest, "w", encoding="utf-8") as f:
        f.write(
            f"SUPPLEMENTARY FILE 5 — Per-Case Reproducibility Detail (CSV)\n\n"
            f"Manuscript: Schema-enforced LLM framework for sarcoma tumor board\n"
            f"             simulation: a methodology development and reproducibility\n"
            f"             pilot study\n\n"
            f"File generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"Source file: {src.name}\n"
            f"SHA-256 hash (first 12 chars): {src_hash}\n\n"
            f"COLUMNS:\n"
            f"  case_id            — anonymized case identifier (case_01 to case_51)\n"
            f"  n_runs             — number of LLM runs per case (typically 3)\n"
            f"  stable_total       — number of stable codes / total codes\n"
            f"  reproducibility_pct — per-case reproducibility percentage\n"
            f"  [code]_stable      — 1 if code stable across all runs, 0 otherwise\n"
            f"                       (one column per decision code, 21 total)\n\n"
            f"This file enables independent reanalysis of all reproducibility\n"
            f"metrics reported in the manuscript and generation of additional\n"
            f"figures or analyses.\n"
        )
    print(f"✅ S5: {dest} (with README)")
    print(f"      ({src_hash})")
else:
    print(f"⚠️  S5: no reproducibility CSV found — skipped")


# ─── Manifest file ────────────────────────────────────────────
manifest_dest = SUPP_DIR / "MANIFEST.txt"
with open(manifest_dest, "w", encoding="utf-8") as f:
    f.write(
        f"SUPPLEMENTARY MATERIAL MANIFEST\n"
        f"{'=' * 70}\n\n"
        f"Manuscript: Schema-enforced LLM framework for sarcoma tumor board\n"
        f"             simulation: a methodology development and reproducibility\n"
        f"             pilot study\n\n"
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        f"FILES IN THIS BUNDLE:\n\n"
        f"  S1_system_prompt_v4.txt       — Final system prompt text\n"
        f"  S2_schema_v4.py               — Pydantic schema source code\n"
        f"  S3_anonymization.py           — De-identification script\n"
        f"  S4_aggregation.py             — Reproducibility analysis script\n"
        f"  S5_per_case_reproducibility.csv — Detailed per-case results\n"
        f"  S5_per_case_reproducibility_README.txt — Column documentation\n\n"
        f"REPRODUCIBILITY:\n\n"
        f"All files include SHA-256 hashes of source. The exact LLM model\n"
        f"(claude-opus-4-5) and inference parameters (temperature 0.0, max\n"
        f"tokens 4000) are documented in S1 and in each per-run output file.\n\n"
        f"Source case data remain at the institution due to data protection\n"
        f"requirements; aggregated reproducibility data are reported in the\n"
        f"manuscript and in S5.\n"
    )
print(f"✅ Manifest: {manifest_dest}")


# ─── Summary ──────────────────────────────────────────────────
print()
print("=" * 60)
print("Supplementary material prepared in: supplementary/")
print("=" * 60)
print()
print("Next steps:")
print("  1. Review supplementary/ folder contents")
print("  2. Optionally: convert .py and .txt files to PDF for upload")
print("  3. Upload all 6 files (S1-S5 + README) at JMIR submission")
