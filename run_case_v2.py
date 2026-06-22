"""
Phase 2 v3 tumor board script — JSON-only output via tool-use enforcement.
Schema v4 with clarified imaging/staging semantics.
"""

import os
import sys
import json
import hashlib
from datetime import datetime
from pathlib import Path
from anthropic import Anthropic

from schema import TumorBoardRecommendation

MODEL = "claude-opus-4-5"
TEMPERATURE = 0.0
MAX_TOKENS = 4000

SYSTEM_PROMPT_PATH = Path("system_prompt_v2.txt")
CASES_DIR = Path("cases")
OUTPUTS_DIR = Path("outputs_v2")


def load_text(path: Path) -> str:
    if not path.exists():
        sys.exit(f"ERROR: file not found: {path}")
    return path.read_text(encoding="utf-8").strip()


def hash_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def build_tool_schema() -> dict:
    return {
        "name": "submit_tumor_board_recommendation",
        "description": (
            "Submit a structured tumor board recommendation. "
            "All fields are mandatory. Use only information from the case text."
        ),
        "input_schema": TumorBoardRecommendation.model_json_schema(),
    }


def render_markdown(rec: TumorBoardRecommendation) -> str:
    md = []
    md.append("# Sarcoma Tumor Board Recommendation\n")

    md.append("## 1) Case Snapshot")
    for b in rec.case_snapshot:
        md.append(f"- {b}")
    md.append("")

    md.append("## 2) Critical Missing Information")
    if rec.critical_missing_information:
        for b in rec.critical_missing_information:
            md.append(f"- {b}")
    else:
        md.append("- No critical gaps identified.")
    md.append("")

    md.append("## 3) Diagnostics & Staging")
    md.append(rec.diagnostics_rationale)
    img = rec.imaging_recommended
    md.append(f"\n**IMAGING_RECOMMENDED:** MRI={img.MRI}, CT={img.CT}, XR={img.XR}, US={img.US}, PETCT={img.PETCT}")
    stg = rec.staging_recommended
    other = stg.OTHER if stg.OTHER else "none"
    md.append(f"**STAGING_RECOMMENDED:** CT_CHEST={stg.CT_CHEST}, CT_ABD_PEL={stg.CT_ABD_PEL}, OTHER={other}\n")

    md.append("## 4) Radiology")
    md.append(rec.radiology_interpretation + "\n")

    md.append("## 5) Pathology")
    md.append(rec.pathology_interpretation + "\n")

    md.append("## 6) Surgical Oncology")
    md.append(rec.surgical_strategy)
    md.append(f"\n**SURGERY:** {rec.surgery_decision}")
    md.append(f"**MARGINS_GOAL:** {rec.margins_goal}\n")

    md.append("## 7) Plastic & Reconstructive Surgery")
    md.append(rec.reconstruction_plan)
    md.append(f"\n**RECON:** {rec.recon_decision}")
    fr = rec.functional_recon
    md.append(f"**FUNCTIONAL_RECON:** NERVE_TRANSFER={fr.NERVE_TRANSFER}, TENDON_RECON={fr.TENDON_RECON}, VASCULAR_RECON={fr.VASCULAR_RECON}\n")

    md.append("## 8) Radiation Oncology")
    md.append(rec.radiation_rationale)
    md.append(f"\n**RT:** {rec.rt_decision}")
    rd = rec.rt_dose
    gy = rd.GY_TOTAL if rd.GY_TOTAL is not None else "null"
    fx = rd.FRACTIONS if rd.FRACTIONS is not None else "null"
    md.append(f"**RT_DOSE:** {gy} Gy / {fx} fractions\n")

    md.append("## 9) Medical Oncology")
    md.append(rec.systemic_rationale)
    md.append(f"\n**SYSTEMIC:** {rec.systemic_decision}")
    md.append(f"**CHEMO_1L:** {rec.chemo_1l}")
    md.append(f"**CHEMO_2L:** {rec.chemo_2l}")
    md.append(f"**IO_TARGET:** {rec.io_target}")

    return "\n".join(md)


def run_case(case_path: Path) -> None:
    system_prompt = load_text(SYSTEM_PROMPT_PATH)
    case_text = load_text(case_path)

    client = Anthropic()
    tool = build_tool_schema()

    print(f"\n→ Sending case '{case_path.name}' to {MODEL} (JSON tool-use)...")

    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        temperature=TEMPERATURE,
        system=system_prompt,
        tools=[tool],
        tool_choice={"type": "tool", "name": tool["name"]},
        messages=[{"role": "user", "content": case_text}],
    )

    tool_use = next((b for b in response.content if b.type == "tool_use"), None)
    if tool_use is None:
        sys.exit("ERROR: model did not return a tool_use block.")

    raw_json = tool_use.input

    try:
        rec = TumorBoardRecommendation(**raw_json)
    except Exception as e:
        print("Validation FAILED:")
        print(json.dumps(raw_json, indent=2, ensure_ascii=False))
        sys.exit(f"\nValidation error: {e}")

    md_text = render_markdown(rec)

    OUTPUTS_DIR.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_name = f"{case_path.stem}_{timestamp}"

    json_path = OUTPUTS_DIR / f"{base_name}.json"
    md_path = OUTPUTS_DIR / f"{base_name}.md"
    meta_path = OUTPUTS_DIR / f"{base_name}_meta.json"

    json_path.write_text(json.dumps(rec.model_dump(), indent=2, ensure_ascii=False), encoding="utf-8")
    md_path.write_text(md_text, encoding="utf-8")

    meta = {
        "case_file": case_path.name,
        "model": MODEL,
        "temperature": TEMPERATURE,
        "max_tokens": MAX_TOKENS,
        "timestamp": timestamp,
        "prompt_hash": hash_text(system_prompt),
        "case_hash": hash_text(case_text),
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
        "stop_reason": response.stop_reason,
        "schema_version": "v4",
    }
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"OK JSON:     {json_path}")
    print(f"OK Markdown: {md_path}")
    print(f"OK Meta:     {meta_path}")
    print(f"   Tokens in/out: {meta['input_tokens']} / {meta['output_tokens']}")
    print("\n" + "=" * 60)
    print(md_text)
    print("=" * 60)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        run_case(Path(sys.argv[1]))
    else:
        case_files = sorted(CASES_DIR.glob("*.txt"))
        if not case_files:
            sys.exit(f"No .txt files found in {CASES_DIR}/")
        for cf in case_files:
            run_case(cf)