"""
make_tables.py — Generates publication-quality Word tables for the manuscript.

Output: tables.docx with three formatted tables (Schema, Reproducibility, Dataset)
"""

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


def shade_cell(cell, color_hex):
    """Apply background color to a table cell."""
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color_hex)
    tc_pr.append(shd)


def set_cell_borders(cell):
    """Add thin borders to a cell."""
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_borders = OxmlElement("w:tcBorders")
    for border_name in ["top", "left", "bottom", "right"]:
        border = OxmlElement(f"w:{border_name}")
        border.set(qn("w:val"), "single")
        border.set(qn("w:sz"), "4")
        border.set(qn("w:color"), "auto")
        tc_borders.append(border)
    tc_pr.append(tc_borders)


def style_header_row(row):
    """Make header row bold with light gray shading."""
    for cell in row.cells:
        shade_cell(cell, "D9D9D9")
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.bold = True
                run.font.size = Pt(10)


def style_body_cell(cell, bold=False, italic=False):
    """Style a body cell with consistent font."""
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            run.font.size = Pt(10)
            run.bold = bold
            run.italic = italic


def add_caption(doc, text):
    """Add a styled table caption."""
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(11)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)


def add_footnote(doc, text):
    """Add italic footnote text below a table."""
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.italic = True
    run.font.size = Pt(9)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(18)


# ═══════════════════════════════════════════════════════════════
# Build document
# ═══════════════════════════════════════════════════════════════
doc = Document()

# Set default font
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(10)


# ═══════════════════════════════════════════════════════════════
# TABLE 1 — Schema definition
# ═══════════════════════════════════════════════════════════════
add_caption(doc, "Table 1. Schema definition — decision codes by clinical domain")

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

table1 = doc.add_table(rows=len(table1_data), cols=4)
table1.alignment = WD_TABLE_ALIGNMENT.CENTER
table1.style = "Light Grid Accent 1"  # Built-in style with borders

for row_idx, row_data in enumerate(table1_data):
    row = table1.rows[row_idx]
    for col_idx, cell_text in enumerate(row_data):
        cell = row.cells[col_idx]
        cell.text = cell_text
        # Domain column: bold for non-empty cells
        if col_idx == 0 and cell_text:
            style_body_cell(cell, bold=True)
        else:
            style_body_cell(cell)
        set_cell_borders(cell)

style_header_row(table1.rows[0])

add_footnote(doc,
    "Schema version 4. Total: 21 decision codes across 6 treatment domains. "
    "Free-text fields (staging_recommended.OTHER, chemo_1l, chemo_2l) are "
    "constrained by length and by conditional logic rules (e.g., chemo_1l must "
    "be \"none\" if systemic_decision = \"no\"). All field constraints enforced "
    "via Pydantic 2.13.3 with strict Literal types and validated at the inference "
    "layer via Anthropic's tool-use API.")


# ═══════════════════════════════════════════════════════════════
# TABLE 2 — Reproducibility results
# ═══════════════════════════════════════════════════════════════
add_caption(doc, "Table 2. Reproducibility results — overall, per-domain, and per-decision-code")

# --- 2A: Overall reproducibility ---
sub1 = doc.add_paragraph()
run = sub1.add_run("2a. Overall reproducibility")
run.bold = True
run.font.size = Pt(10.5)
sub1.paragraph_format.space_before = Pt(8)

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

table2a = doc.add_table(rows=len(table2a_data), cols=2)
table2a.alignment = WD_TABLE_ALIGNMENT.CENTER
for row_idx, row_data in enumerate(table2a_data):
    row = table2a.rows[row_idx]
    for col_idx, cell_text in enumerate(row_data):
        cell = row.cells[col_idx]
        cell.text = cell_text
        # Highlight headline result
        if "Overall reproducibility" in row_data[0]:
            style_body_cell(cell, bold=True)
            shade_cell(cell, "FFF8DC")  # cream highlight
        else:
            style_body_cell(cell)
        set_cell_borders(cell)
style_header_row(table2a.rows[0])

# --- 2B: Per-domain ---
sub2 = doc.add_paragraph()
run = sub2.add_run("2b. Per-domain reproducibility")
run.bold = True
run.font.size = Pt(10.5)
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

table2b = doc.add_table(rows=len(table2b_data), cols=4)
table2b.alignment = WD_TABLE_ALIGNMENT.CENTER
for row_idx, row_data in enumerate(table2b_data):
    row = table2b.rows[row_idx]
    for col_idx, cell_text in enumerate(row_data):
        cell = row.cells[col_idx]
        cell.text = cell_text
        style_body_cell(cell)
        set_cell_borders(cell)
style_header_row(table2b.rows[0])

# --- 2C: Per-code ---
sub3 = doc.add_paragraph()
run = sub3.add_run("2c. Per-decision-code stability across 51 cases")
run.bold = True
run.font.size = Pt(10.5)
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

table2c = doc.add_table(rows=len(table2c_data), cols=4)
table2c.alignment = WD_TABLE_ALIGNMENT.CENTER
for row_idx, row_data in enumerate(table2c_data):
    row = table2c.rows[row_idx]
    for col_idx, cell_text in enumerate(row_data):
        cell = row.cells[col_idx]
        cell.text = cell_text
        # Highlight 100% rows
        stability_val = row_data[2]
        if stability_val == "100.0%":
            style_body_cell(cell)
            shade_cell(cell, "E8F5E9")  # light green
        else:
            style_body_cell(cell)
        set_cell_borders(cell)
style_header_row(table2c.rows[0])

add_footnote(doc,
    "Codes sorted by stability descending. Six codes (29%) reached 100% stability "
    "across all 51 cases (highlighted). The lowest-stability code (recon_decision) "
    "reflects clinical equipoise between adjacent reconstruction options "
    "(e.g., local_flap vs. pedicled_flap) rather than stochastic model instability.")


# ═══════════════════════════════════════════════════════════════
# TABLE 3 — Pilot dataset characteristics
# ═══════════════════════════════════════════════════════════════
add_caption(doc, "Table 3. Pilot dataset characteristics (n=51)")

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

# Section-header rows (no data, just bold category label)
section_rows = [1, 5, 13, 21]  # 0-indexed: rows that are subheadings

table3 = doc.add_table(rows=len(table3_data), cols=3)
table3.alignment = WD_TABLE_ALIGNMENT.CENTER
for row_idx, row_data in enumerate(table3_data):
    row = table3.rows[row_idx]
    for col_idx, cell_text in enumerate(row_data):
        cell = row.cells[col_idx]
        cell.text = cell_text
        if row_idx in section_rows:
            style_body_cell(cell, bold=True, italic=True)
            shade_cell(cell, "F0F0F0")
        else:
            style_body_cell(cell)
        set_cell_borders(cell)
style_header_row(table3.rows[0])

add_footnote(doc,
    "Demographic and clinicopathological characteristics extracted from "
    "de-identified case texts via automated regex-based parsing with manual "
    "verification.")


# ═══════════════════════════════════════════════════════════════
# Save
# ═══════════════════════════════════════════════════════════════
output_file = "tables.docx"
doc.save(output_file)
print(f"✅ Tables saved to: {output_file}")
print(f"   - Table 1: Schema definition (22 rows × 4 cols)")
print(f"   - Table 2: Reproducibility results (3 sub-tables)")
print(f"   - Table 3: Dataset characteristics (26 rows × 3 cols)")
print(f"\nOpen in Word with: open {output_file}")
