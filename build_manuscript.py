"""
build_manuscript.py — Generates complete Word manuscript with tables AND figures.

Reads:
  - manuscript.md (text content)
  - figures/*.png (4 reproducibility figures)
  - figures/dataset/*.png (4 dataset figures)

Output: Sarcoma_LLM_Manuscript_complete.docx
"""

from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from pathlib import Path


# ─── Helper functions ──────────────────────────────────────────
def shade_cell(cell, color_hex):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color_hex)
    tc_pr.append(shd)


def set_cell_borders(cell):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_borders = OxmlElement("w:tcBorders")
    for b in ["top", "left", "bottom", "right"]:
        border = OxmlElement(f"w:{b}")
        border.set(qn("w:val"), "single")
        border.set(qn("w:sz"), "4")
        border.set(qn("w:color"), "auto")
        tc_borders.append(border)
    tc_pr.append(tc_borders)


def style_header_row(row):
    for cell in row.cells:
        shade_cell(cell, "D9D9D9")
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.bold = True
                run.font.size = Pt(10)


def style_body_cell(cell, bold=False, italic=False):
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            run.font.size = Pt(10)
            run.bold = bold
            run.italic = italic


def add_figure(doc, path, caption_text, width_inches=6.0):
    """Add a figure with caption."""
    if not Path(path).exists():
        p = doc.add_paragraph()
        run = p.add_run(f"[FIGURE NOT FOUND: {path}]")
        run.italic = True
        run.font.color.rgb = RGBColor(0xB0, 0x00, 0x00)
        return
    
    # Insert the image, centered
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(path), width=Inches(width_inches))
    
    # Caption beneath
    cap = doc.add_paragraph()
    cap_run = cap.add_run(caption_text)
    cap_run.bold = True
    cap_run.font.size = Pt(10)
    cap.paragraph_format.space_before = Pt(4)
    cap.paragraph_format.space_after = Pt(18)


def add_table_caption(doc, text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(11)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)


def add_footnote(doc, text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.italic = True
    run.font.size = Pt(9)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(18)


def add_heading(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    return h


def add_paragraph(doc, text, bold=False, italic=False):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(11)
    return p


# ═══════════════════════════════════════════════════════════════
# Build document
# ═══════════════════════════════════════════════════════════════
doc = Document()

# Set defaults
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)


# ─── TITLE PAGE ────────────────────────────────────────────────
title = doc.add_heading(
    "Schema-enforced large language model framework for sarcoma tumor "
    "board simulation: a methodology development and reproducibility "
    "pilot study", level=0)

add_paragraph(doc, "")
add_paragraph(doc, "Tekoshin Ammo¹, Gerrit Lastname¹, Anja Lastname¹", bold=True)
add_paragraph(doc, "")
add_paragraph(doc, "¹ [Klinik / Department], [Universitätsname], [City, Country]",
              italic=True)
add_paragraph(doc, "")
add_paragraph(doc, "Corresponding author: Tekoshin Ammo, [email], [phone]")
add_paragraph(doc, "Word count: ~3700  |  Tables: 3  |  Figures: 8  |  References: 20")

doc.add_page_break()


# ─── ABSTRACT ──────────────────────────────────────────────────
add_heading(doc, "Abstract", level=1)

abstract_sections = [
    ("Background:",
     "Large language models (LLMs) show promise as decision support tools in "
     "oncology multidisciplinary tumor boards, but two methodological barriers "
     "prevent rigorous evaluation: hallucinations and limited reproducibility. "
     "Sarcomas — with their heterogeneous biology, reliance on multidisciplinary "
     "consensus, and rare histological subtypes — represent a particularly "
     "demanding test case for LLM-based clinical decision support."),
    ("Objective:",
     "To develop and validate a schema-enforced LLM framework that generates "
     "reproducible, hallucination-resistant tumor board recommendations for "
     "sarcoma cases, providing the methodological foundation for subsequent "
     "concordance studies against historical multidisciplinary tumor board "
     "decisions."),
    ("Methods:",
     "We developed an LLM-based tumor board simulator using Anthropic Claude "
     "Opus 4.5 at temperature 0.0, producing structured JSON output via tool-use "
     "enforcement against a Pydantic-defined schema covering nine clinical "
     "domains and 21 controlled-vocabulary decision codes. The framework was "
     "iteratively refined across three phases and tested on 51 fully de-identified "
     "sarcoma cases. Each case was processed three times. Reproducibility was "
     "quantified as the proportion of decision codes returning identical values "
     "across all three runs per case."),
    ("Results:",
     "The final framework processed 51 cases with 154 LLM runs. Overall "
     "reproducibility was 93.9% (1006 of 1071 decision-code instances stable). "
     "17 of 51 cases (33.3%) showed perfect 100% reproducibility. Per-domain "
     "reproducibility ranged from 88.9% (radiotherapy) to 98.0% (imaging). Six "
     "of 21 individual decision codes (29%) achieved 100% stability across all "
     "51 cases. No structurally fabricated content occurred under the final "
     "schema."),
    ("Conclusions:",
     "Schema-enforced LLM output combined with explicit semantic rules and "
     "conditional logic constraints achieves near-perfect reproducibility for "
     "sarcoma tumor board simulation while structurally preventing common "
     "hallucination categories. This methodological foundation enables systematic "
     "concordance studies against historical multidisciplinary tumor board "
     "decisions, the explicit subject of follow-up work currently in preparation."),
]

for label, text in abstract_sections:
    p = doc.add_paragraph()
    run_label = p.add_run(label + " ")
    run_label.bold = True
    run_label.font.size = Pt(11)
    run_text = p.add_run(text)
    run_text.font.size = Pt(11)
    p.paragraph_format.space_after = Pt(6)

doc.add_page_break()


# ─── PLACEHOLDER for main text sections ────────────────────────
# Note: For the main IMRaD sections, we'll just reference your manuscript.md
# Here we focus on inserting tables and figures correctly.

add_heading(doc, "Introduction", level=1)
add_paragraph(doc,
    "[Introduction text from manuscript.md — copy-paste from your "
    "TextEdit version, or use pandoc when Apple server is fixed]",
    italic=True)

add_heading(doc, "Methods", level=1)
add_paragraph(doc,
    "[Methods text from manuscript.md — copy-paste from your "
    "TextEdit version]",
    italic=True)


# ─── TABLE 1 ───────────────────────────────────────────────────
add_table_caption(doc, "Table 1. Schema definition — decision codes by clinical domain")

table1_data = [
    ["Domain", "Decision Code", "Type", "Allowed Values / Range"],
    ["Imaging recommendations", "imaging_recommended.MRI", "Boolean", "True / False"],
    ["", "imaging_recommended.CT", "Boolean", "True / False"],
    ["", "imaging_recommended.XR", "Boolean", "True / False"],
    ["", "imaging_recommended.US", "Boolean", "True / False"],
    ["", "imaging_recommended.PETCT", "Boolean", "True / False"],
    ["Staging recommendations", "staging_recommended.CT_CHEST", "Boolean", "True / False"],
    ["", "staging_recommended.CT_ABD_PEL", "Boolean", "True / False"],
    ["", "staging_recommended.OTHER", "Free text", "≤300 characters or null"],
    ["Surgical strategy", "surgery_decision", "Enum",
     "none / biopsy / wide_excision / compartment_resection / amputation / watch_and_wait"],
    ["", "margins_goal", "Enum", "R0_intended / R1_acceptable / unclear"],
    ["Reconstruction", "recon_decision", "Enum",
     "none / skin_graft / local_flap / pedicled_flap / free_flap"],
    ["", "functional_recon.NERVE_TRANSFER", "Boolean", "True / False"],
    ["", "functional_recon.TENDON_RECON", "Boolean", "True / False"],
    ["", "functional_recon.VASCULAR_RECON", "Boolean", "True / False"],
    ["Radiotherapy", "rt_decision", "Enum",
     "no / neoadjuvant / adjuvant / intraoperative"],
    ["", "rt_dose.GY_TOTAL", "Integer", "0–80 or null"],
    ["", "rt_dose.FRACTIONS", "Integer", "0–40 or null"],
    ["Systemic therapy", "systemic_decision", "Enum",
     "no / neoadjuvant / adjuvant / palliative"],
    ["", "chemo_1l", "Free text", 'Controlled regimen string or "none"'],
    ["", "chemo_2l", "Free text", 'Controlled regimen string or "none"'],
    ["", "io_target", "Enum", "yes / no / unclear"],
]

t1 = doc.add_table(rows=len(table1_data), cols=4)
t1.alignment = WD_TABLE_ALIGNMENT.CENTER
for ri, rd in enumerate(table1_data):
    row = t1.rows[ri]
    for ci, txt in enumerate(rd):
        c = row.cells[ci]
        c.text = txt
        if ci == 0 and txt:
            style_body_cell(c, bold=True)
        else:
            style_body_cell(c)
        set_cell_borders(c)
style_header_row(t1.rows[0])

add_footnote(doc,
    "Schema version 4. Total: 21 decision codes across 6 treatment domains. "
    "All field constraints enforced via Pydantic 2.13.3 with strict Literal "
    "types and validated at the inference layer via Anthropic's tool-use API.")


# ─── RESULTS ───────────────────────────────────────────────────
add_heading(doc, "Results", level=1)
add_paragraph(doc,
    "[Results text from manuscript.md — copy-paste from your "
    "TextEdit version. The figures and tables below are pre-formatted; "
    "you can re-arrange the order to match your text flow.]",
    italic=True)


# ─── FIGURES from /figures/ ────────────────────────────────────
add_figure(doc, "figures/fig1_per_case_reproducibility.png",
    "Figure 1. Per-case reproducibility (51 cases, 3 runs each). Color coding: "
    "green ≥95%; yellow 80–94%; red <80%. Overall reproducibility 93.9% (1006/1071).",
    width_inches=6.5)

add_figure(doc, "figures/fig2_per_domain_reproducibility.png",
    "Figure 2. Per-domain decision-code reproducibility, sorted by stability. "
    "Imaging and systemic therapy domains showed near-perfect stability; "
    "radiotherapy and staging domains showed lower stability driven primarily "
    "by clinically equipotent variations.",
    width_inches=6.0)

add_figure(doc, "figures/fig3_per_code_stability.png",
    "Figure 3. Per-decision-code stability across 51 cases. Six of 21 codes "
    "achieved 100% stability; reconstruction decision was the lowest-stability "
    "code at 74.5%.",
    width_inches=6.5)

add_figure(doc, "figures/fig4_reproducibility_distribution.png",
    "Figure 4. Distribution of per-case reproducibility values. Median 95.2%, "
    "mean 93.8%. One outlier at 61.9% (case 44, complex elderly patient with "
    "multiple ambiguous decision points).",
    width_inches=5.5)


# ─── TABLE 2 ───────────────────────────────────────────────────
add_table_caption(doc, "Table 2. Reproducibility results — overall, per-domain, and per-decision-code")

# Sub-tables
sub_caption = doc.add_paragraph()
r = sub_caption.add_run("2a. Overall reproducibility")
r.bold = True
r.font.size = Pt(10.5)

table2a_data = [
    ["Metric", "Value"],
    ["Cases analyzed", "51"],
    ["Total LLM runs", "154"],
    ["Decision codes per case", "21"],
    ["Total decision-code instances", "1071"],
    ["Stable code-instances", "1006"],
    ["Overall reproducibility", "93.9%"],
    ["Cases with 100% reproducibility", "17 / 51 (33.3%)"],
    ["Cases with ≥95% reproducibility", "43 / 51 (84.3%)"],
    ["Cases with ≥80% reproducibility", "50 / 51 (98.0%)"],
]

t2a = doc.add_table(rows=len(table2a_data), cols=2)
t2a.alignment = WD_TABLE_ALIGNMENT.CENTER
for ri, rd in enumerate(table2a_data):
    row = t2a.rows[ri]
    for ci, txt in enumerate(rd):
        c = row.cells[ci]
        c.text = txt
        if "Overall reproducibility" in rd[0]:
            style_body_cell(c, bold=True)
            shade_cell(c, "FFF8DC")
        else:
            style_body_cell(c)
        set_cell_borders(c)
style_header_row(t2a.rows[0])


sub2 = doc.add_paragraph()
r = sub2.add_run("2b. Per-domain reproducibility")
r.bold = True
r.font.size = Pt(10.5)
sub2.paragraph_format.space_before = Pt(12)

table2b_data = [
    ["Clinical Domain", "Stable / Total", "Reproducibility", "Interpretation"],
    ["Imaging recommendations", "250 / 255", "98.0%",
     "Highest stability; Boolean modality flags well-defined"],
    ["Systemic therapy", "198 / 204", "97.1%",
     "High stability; clear treatment-intent decisions"],
    ["Surgery", "95 / 102", "93.1%",
     "High stability; minor variation in watch_and_wait borderline cases"],
    ["Reconstruction", "190 / 204", "93.1%",
     "Driven mainly by clinically equivalent flap-choice variation"],
    ["Staging recommendations", "137 / 153", "89.5%",
     "Lower stability driven by free-text OTHER field"],
    ["Radiotherapy", "136 / 153", "88.9%",
     "Variation between accepted dose schemes (50/25, 60/30, 66/33)"],
]

t2b = doc.add_table(rows=len(table2b_data), cols=4)
t2b.alignment = WD_TABLE_ALIGNMENT.CENTER
for ri, rd in enumerate(table2b_data):
    row = t2b.rows[ri]
    for ci, txt in enumerate(rd):
        c = row.cells[ci]
        c.text = txt
        style_body_cell(c)
        set_cell_borders(c)
style_header_row(t2b.rows[0])


sub3 = doc.add_paragraph()
r = sub3.add_run("2c. Per-decision-code stability across 51 cases")
r.bold = True
r.font.size = Pt(10.5)
sub3.paragraph_format.space_before = Pt(12)

table2c_data = [
    ["Decision Code", "Stable / Total", "Stability", "Domain"],
    ["imaging_recommended.US", "51 / 51", "100.0%", "Imaging"],
    ["imaging_recommended.PETCT", "51 / 51", "100.0%", "Imaging"],
    ["staging_recommended.CT_CHEST", "51 / 51", "100.0%", "Staging"],
    ["functional_recon.NERVE_TRANSFER", "51 / 51", "100.0%", "Reconstruction"],
    ["functional_recon.TENDON_RECON", "51 / 51", "100.0%", "Reconstruction"],
    ["chemo_2l", "51 / 51", "100.0%", "Systemic"],
    ["io_target", "51 / 51", "100.0%", "Systemic"],
    ["imaging_recommended.MRI", "50 / 51", "98.0%", "Imaging"],
    ["imaging_recommended.XR", "50 / 51", "98.0%", "Imaging"],
    ["functional_recon.VASCULAR_RECON", "50 / 51", "98.0%", "Reconstruction"],
    ["margins_goal", "49 / 51", "96.1%", "Surgery"],
    ["imaging_recommended.CT", "48 / 51", "94.1%", "Imaging"],
    ["rt_decision", "48 / 51", "94.1%", "Radiotherapy"],
    ["systemic_decision", "48 / 51", "94.1%", "Systemic"],
    ["chemo_1l", "48 / 51", "94.1%", "Systemic"],
    ["staging_recommended.CT_ABD_PEL", "47 / 51", "92.2%", "Staging"],
    ["surgery_decision", "46 / 51", "90.2%", "Surgery"],
    ["rt_dose.GY_TOTAL", "44 / 51", "86.3%", "Radiotherapy"],
    ["rt_dose.FRACTIONS", "44 / 51", "86.3%", "Radiotherapy"],
    ["staging_recommended.OTHER", "39 / 51", "76.5%", "Staging"],
    ["recon_decision", "38 / 51", "74.5%", "Reconstruction"],
]

t2c = doc.add_table(rows=len(table2c_data), cols=4)
t2c.alignment = WD_TABLE_ALIGNMENT.CENTER
for ri, rd in enumerate(table2c_data):
    row = t2c.rows[ri]
    for ci, txt in enumerate(rd):
        c = row.cells[ci]
        c.text = txt
        if rd[2] == "100.0%":
            style_body_cell(c)
            shade_cell(c, "E8F5E9")
        else:
            style_body_cell(c)
        set_cell_borders(c)
style_header_row(t2c.rows[0])

add_footnote(doc,
    "Codes sorted by stability descending. Six codes (29%) reached 100% stability "
    "across all 51 cases (highlighted). The lowest-stability code (recon_decision) "
    "reflects clinical equipoise between adjacent reconstruction options "
    "(e.g., local_flap vs. pedicled_flap) rather than stochastic model instability.")


# ─── DATASET FIGURES ───────────────────────────────────────────
add_figure(doc, "figures/dataset/fig5_histology.png",
    "Figure 5. Histological subtype distribution across the 51-case pilot dataset, "
    "color-coded by sarcoma family.",
    width_inches=6.5)

add_figure(doc, "figures/dataset/fig6_location.png",
    "Figure 6. Anatomical location distribution, color-coded by body region "
    "(blue: lower extremity; green: upper extremity; orange: trunk/axial; "
    "purple: head & neck).",
    width_inches=6.0)

add_figure(doc, "figures/dataset/fig7_grade_age_sex.png",
    "Figure 7. Clinicopathological characteristics: tumor grade distribution, "
    "patient age distribution (median 73 years), and sex distribution.",
    width_inches=6.5)

add_figure(doc, "figures/dataset/fig8_dataset_overview.png",
    "Figure 8. Combined dataset overview dashboard showing top histologies, "
    "anatomical locations, tumor grade, and age distribution at a glance.",
    width_inches=6.5)


# ─── TABLE 3 ───────────────────────────────────────────────────
add_table_caption(doc, "Table 3. Pilot dataset characteristics (n=51)")

table3_data = [
    ["Characteristic", "Value", "Note"],
    ["Patient demographics", "", ""],
    ["Median age, years", "73 (range 28–93)", "Extracted from 48/51 cases"],
    ["Sex: female / male", "23 (45.1%) / 25 (49.0%)", "Extracted from 48/51 cases"],
    ["Age ≥70 years", "26 (51.0%)", ""],
    ["Histological subtype (top 5)", "", ""],
    ["Atypical lipomatous tumor / WD liposarcoma", "11 (21.6%)", ""],
    ["Synovial sarcoma", "6 (11.8%)", ""],
    ["Leiomyosarcoma", "6 (11.8%)", ""],
    ["Dedifferentiated liposarcoma", "4 (7.8%)", ""],
    ["Myxofibrosarcoma", "4 (7.8%)", ""],
    ["Other histologies (≤3 cases each)", "20 (39.2%)", "12 distinct subtypes"],
    ["Total distinct histologies", "17", ""],
    ["Anatomical location", "", ""],
    ["Thigh / knee", "20 (39.2%)", "Lower extremity"],
    ["Shoulder / axilla", "7 (13.7%)", "Upper extremity"],
    ["Chest wall / thoracic", "4 (7.8%)", "Trunk"],
    ["Forearm / elbow", "4 (7.8%)", "Upper extremity"],
    ["Lower leg", "4 (7.8%)", "Lower extremity"],
    ["Foot / ankle", "3 (5.9%)", "Lower extremity"],
    ["Other locations", "9 (17.6%)", "5 distinct sites"],
    ["Tumor grade", "", ""],
    ["G3 / high-grade", "27 (52.9%)", ""],
    ["G2 / intermediate", "5 (9.8%)", ""],
    ["G1 / low-grade", "14 (27.5%)", ""],
    ["Not specified", "5 (9.8%)", ""],
]

section_rows = [1, 5, 13, 21]

t3 = doc.add_table(rows=len(table3_data), cols=3)
t3.alignment = WD_TABLE_ALIGNMENT.CENTER
for ri, rd in enumerate(table3_data):
    row = t3.rows[ri]
    for ci, txt in enumerate(rd):
        c = row.cells[ci]
        c.text = txt
        if ri in section_rows:
            style_body_cell(c, bold=True, italic=True)
            shade_cell(c, "F0F0F0")
        else:
            style_body_cell(c)
        set_cell_borders(c)
style_header_row(t3.rows[0])


# ─── DISCUSSION + REFERENCES placeholders ─────────────────────
doc.add_page_break()
add_heading(doc, "Discussion", level=1)
add_paragraph(doc,
    "[Discussion text from manuscript.md — copy-paste from your "
    "TextEdit version]",
    italic=True)

add_heading(doc, "References", level=1)
add_paragraph(doc,
    "[20 references — copy-paste from manuscript.md References section]",
    italic=True)


# ═══════════════════════════════════════════════════════════════
# Save
# ═══════════════════════════════════════════════════════════════
output_file = "Sarcoma_LLM_Manuscript_complete.docx"
doc.save(output_file)
print(f"✅ Manuscript saved: {output_file}")
print(f"   - Title page + abstract")
print(f"   - 8 figures embedded (4 reproducibility + 4 dataset)")
print(f"   - 3 tables formatted")
print(f"   - Section headers ready for text content")
print(f"\nNext step: Open in Word and replace [italic placeholders]")
print(f"with the corresponding text sections from manuscript.md")
print(f"\nOpen with: open {output_file}")
