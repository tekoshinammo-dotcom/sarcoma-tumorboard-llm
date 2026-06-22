"""
extract_demographics.py — Robust extraction of demographic and clinicopathological 
characteristics from heterogeneously formatted anonymized sarcoma cases.
"""

import re
import os
import csv
from pathlib import Path
from collections import Counter
from statistics import median

CASES_DIR = "cases"
OUTPUT_CSV = "dataset_characteristics.csv"
OUTPUT_MD = "dataset_characteristics_summary.md"


PATIENT_LINE_PATTERNS = [
    (r"(\d{1,3})[-\s]?year[-\s]?old[\s,]+(woman|man|female|male)", "year-old"),
    (r"Age\s*/\s*Sex\s*:\s*(\d{1,3})\s*/\s*(male|female|man|woman)", "Age/Sex slash"),
    (r"Patient[\s\d:]*:\s*(\d{1,3})\s*[,;]\s*(female|male|woman|man|m|f|w)\b", "Patient line"),
    (r"(\d{1,3})\s*y(?:rs?)?(?:\.|,|\s)\s*(female|male|woman|man|m|f|w)\b", "age-y sex"),
    (r"(\d{1,3})\s*year[-\s]?old\b.*?\b(woman|man|female|male)", "year-old extended"),
]


def extract_age_sex(text):
    header = text[:1000]
    for pattern, name in PATIENT_LINE_PATTERNS:
        m = re.search(pattern, header, re.IGNORECASE)
        if m:
            try:
                age = int(m.group(1))
                if age < 1 or age > 120:
                    continue
                sex_raw = m.group(2).lower().strip()
                if sex_raw in ("female", "f", "w", "woman"):
                    sex = "Female"
                elif sex_raw in ("male", "m", "man"):
                    sex = "Male"
                else:
                    continue
                return age, sex
            except (ValueError, IndexError):
                continue
    return None, None


HISTOLOGY_PATTERNS = [
    (r"\b(?:dermatofibrosarcom\w*\s+protuberans|DFSP)\b", "Dermatofibrosarcoma protuberans"),
    (r"\b(?:atypical\s+lipomat\w*\s+tumor|\bALT\b|well[-\s]?differentiated\s+liposarcoma|WDLPS)\b", "Atypical lipomatous tumor / WD liposarcoma"),
    (r"\b(?:dedifferentiated\s+liposarcoma|DDLPS)\b", "Dedifferentiated liposarcoma"),
    (r"\b(?:myxoid\s+liposarcoma|MLPS)\b", "Myxoid liposarcoma"),
    (r"\b(?:pleomorphic\s+liposarcoma)\b", "Pleomorphic liposarcoma"),
    (r"\bliposarcom\w+\b", "Liposarcoma (NOS)"),
    (r"\b(?:synovial\s*sarcom\w+|synovialsarcom\w+)\b", "Synovial sarcoma"),
    (r"\b(?:undifferentiated\s+pleomorphic\s+sarcoma|UPS|MFH|malignant\s+fibrous\s+histiocytoma)\b", "Undifferentiated pleomorphic sarcoma"),
    (r"\bmyxofibrosarcom\w+\b", "Myxofibrosarcoma"),
    (r"\bleiomyosarcom\w+\b", "Leiomyosarcoma"),
    (r"\brhabdomyosarcom\w+\b", "Rhabdomyosarcoma"),
    (r"\bangiosarcom\w+\b", "Angiosarcoma"),
    (r"\b(?:malignant\s+peripheral\s+nerve\s+sheath\s+tumor|MPNST)\b", "MPNST"),
    (r"\bfibrosarcom\w+\b", "Fibrosarcoma"),
    (r"\b(?:gastrointestinal\s+stromal\s+tumor|GIST)\b", "GIST"),
    (r"\b(?:solitary\s+fibrous\s+tumor|SFT)\b", "Solitary fibrous tumor"),
    (r"\b(?:desmoid\s+(?:fibromatosis|tumor)|aggressive\s+fibromatosis)\b", "Desmoid fibromatosis"),
    (r"\b(?:clear\s+cell\s+sarcoma)\b", "Clear cell sarcoma"),
    (r"\b(?:epithelioid\s+sarcoma)\b", "Epithelioid sarcoma"),
    (r"\b(?:alveolar\s+soft\s+part\s+sarcoma|ASPS)\b", "Alveolar soft part sarcoma"),
    (r"\b(?:extraskeletal\s+myxoid\s+chondrosarcoma|EMC)\b", "Extraskeletal myxoid chondrosarcoma"),
    (r"\b(?:pleomorphic\s+sarcoma)\b", "Pleomorphic sarcoma (other)"),
    (r"\b(?:spindle\s+cell\s+sarcoma)\b", "Spindle cell sarcoma"),
    (r"\b(?:undifferentiated\s+(?:small\s+)?round\s+cell\s+sarcoma)\b", "Undifferentiated round cell sarcoma"),
    (r"\bosteosarcom\w+\b", "Osteosarcoma"),
    (r"\b(?:ewing\s*sarcoma|ewing[-\s]?like)\b", "Ewing sarcoma"),
    (r"\bchondrosarcom\w+\b", "Chondrosarcoma"),
    (r"\b(?:chordoma)\b", "Chordoma"),
    (r"\b(?:giant\s+cell\s+tumor\s+of\s+bone|GCTB)\b", "Giant cell tumor of bone"),
    (r"\b(?:soft\s+tissue\s+sarcoma|STS)\b", "Soft tissue sarcoma (NOS)"),
    (r"\bsarcom\w+\b", "Sarcoma (NOS)"),
]


LOCATION_PATTERNS = [
    (r"\b(?:foot|forefoot|midfoot|hindfoot|heel|toe|metatars\w+|tarsal|plantar|dorsum\s+(?:of\s+the\s+)?foot)\b", "Foot / ankle"),
    (r"\b(?:lower\s+leg|calf|tibia|fibula|shin|ankle)\b", "Lower leg"),
    (r"\b(?:thigh|femur|knee|popliteal|hamstring|adductor)\b", "Thigh / knee"),
    (r"\b(?:hip|gluteal|buttock|groin)\b", "Hip / gluteal"),
    (r"\b(?:hand|finger|palm|wrist|carpal)\b", "Hand / wrist"),
    (r"\b(?:forearm|elbow|radius|ulna)\b", "Forearm / elbow"),
    (r"\b(?:upper\s+arm|humerus|deltoid)\b", "Upper arm"),
    (r"\b(?:shoulder|scapula|axilla|axillary|clavicle|supraclavicular)\b", "Shoulder / axilla"),
    (r"\b(?:chest\s+wall|thoracic\s+wall|sternum|rib|costal|intercostal|breast)\b", "Chest wall / thoracic"),
    (r"\b(?:abdominal\s+wall|abdomen|flank|peritoneum|peritoneal)\b", "Abdomen / abdominal wall"),
    (r"\b(?:back|paravertebral|spine|spinal|vertebral|lumbar|thoracolumbar)\b", "Back / spine"),
    (r"\b(?:retroperitoneum|retroperitoneal)\b", "Retroperitoneum"),
    (r"\b(?:pelvis|pelvic|sacrum|sacral|iliac)\b", "Pelvis"),
    (r"\b(?:inguinal)\b", "Inguinal"),
    (r"\b(?:scalp|face|facial|cheek|nose|lip|tongue)\b", "Head & face"),
    (r"\b(?:neck|cervical|submandibular)\b", "Neck"),
    (r"\b(?:parotid|salivary)\b", "Parotid / salivary"),
    (r"\b(?:uter\w+|cervix|cervical\s+(?:cancer|tumor)|ovari\w+|vulva\w*)\b", "Gynecologic"),
    (r"\b(?:bladder|kidney|renal|prostat\w+)\b", "Genitourinary"),
    (r"\b(?:mesentery|small\s+(?:bowel|intestine)|colon|rectum)\b", "GI tract"),
]


GRADE_PATTERNS = [
    (r"\b(?:G\s*3|grade\s*3|FNCLCC\s*(?:grade\s*)?3|high[-\s]grade|G[-\s]III\b)", "G3 / high-grade"),
    (r"\b(?:G\s*2|grade\s*2|FNCLCC\s*(?:grade\s*)?2|intermediate[-\s]grade|G[-\s]II\b)", "G2 / intermediate"),
    (r"\b(?:G\s*1|grade\s*1|FNCLCC\s*(?:grade\s*)?1|low[-\s]grade|G[-\s]I\b)", "G1 / low-grade"),
    (r"\b(?:GX|grade\s+(?:not|cannot)\s+(?:assigned|determined|assessed)|grade\s+unknown|ungraded)\b", "GX / not assessed"),
]


SETTING_PATTERNS = [
    (r"\b(?:metastat\w+|distant\s+metasta\w+|M1\b|stage\s+IV|pulmonary\s+metast\w+|liver\s+metast\w+)\b", "Metastatic"),
    (r"\b(?:local(?:ly)?\s+recurr\w+|recurrence|relapse|residual\s+(?:tumor|disease))\b", "Recurrent / residual"),
    (r"\b(?:R1\s+resection|positive\s+margin|whoops|inadequate\s+(?:prior\s+)?(?:resection|excision)|unplanned\s+(?:resection|excision))\b", "Post-Whoops / R1"),
    (r"\b(?:primary|newly\s+diagnosed|initial\s+presentation|de\s+novo)\b", "Primary"),
]


def find_first(patterns, text, default=None):
    for pat, label in patterns:
        if re.search(pat, text, re.IGNORECASE):
            return label
    return default


def categorize_age(age):
    if age is None:
        return "Unknown"
    if age < 30:
        return "<30"
    if age < 50:
        return "30-49"
    if age < 70:
        return "50-69"
    return ">=70"


def extract_case(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        text = f.read()
    case_id = Path(filepath).stem
    age, sex = extract_age_sex(text)
    histology = find_first(HISTOLOGY_PATTERNS, text, default="Unclassified")
    location = find_first(LOCATION_PATTERNS, text, default="Other / unspecified")
    grade = find_first(GRADE_PATTERNS, text, default="Not specified")
    setting = find_first(SETTING_PATTERNS, text, default="Primary (default)")
    return {
        "case_id": case_id, "age": age, "sex": sex,
        "age_category": categorize_age(age), "histology": histology,
        "location": location, "grade": grade, "treatment_setting": setting,
    }


def main():
    case_files = sorted(Path(CASES_DIR).glob("case_*.txt"))
    if not case_files:
        print(f"No case files found in {CASES_DIR}/")
        return
    print(f"Processing {len(case_files)} cases...\n")
    rows = [extract_case(f) for f in case_files]
    
    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
        fieldnames = ["case_id", "age", "sex", "age_category", "histology",
                      "location", "grade", "treatment_setting"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"CSV saved: {OUTPUT_CSV}\n")
    
    total = len(rows)
    histology_counts = Counter(r["histology"] for r in rows)
    location_counts = Counter(r["location"] for r in rows)
    grade_counts = Counter(r["grade"] for r in rows)
    setting_counts = Counter(r["treatment_setting"] for r in rows)
    sex_counts = Counter(r["sex"] for r in rows if r["sex"])
    age_counts = Counter(r["age_category"] for r in rows)
    
    ages = [r["age"] for r in rows if r["age"] is not None]
    if ages:
        age_median = median(ages)
        age_min = min(ages)
        age_max = max(ages)
    else:
        age_median = age_min = age_max = "?"
    
    n_with_age = len(ages)
    n_with_sex = sum(1 for r in rows if r["sex"])
    
    def print_section(title, counts):
        print(f"--- {title} ---")
        for label, cnt in counts.most_common():
            pct = (cnt / total) * 100
            print(f"  {label}: {cnt} ({pct:.1f}%)")
        print()
    
    print(f"=== DATASET CHARACTERISTICS - n={total} ===\n")
    print(f"Age: median {age_median} (range {age_min}-{age_max}), n={n_with_age}/{total} extracted")
    print(f"Sex: {n_with_sex}/{total} extracted\n")
    print_section("Sex", sex_counts)
    print_section("Age category", age_counts)
    print_section("Histology", histology_counts)
    print_section("Anatomical location", location_counts)
    print_section("Grade", grade_counts)
    print_section("Treatment setting", setting_counts)
    
    with open(OUTPUT_MD, "w", encoding="utf-8") as f:
        f.write(f"# Dataset Characteristics - n={total} sarcoma cases\n\n")
        f.write(f"**Age:** median {age_median} years (range {age_min}-{age_max}), {n_with_age}/{total} extracted\n\n")
        f.write(f"**Sex:** {n_with_sex}/{total} extracted\n\n")
        
        def write_section(title, counts):
            f.write(f"## {title}\n\n")
            f.write("| Category | n | % |\n|---|---:|---:|\n")
            for label, cnt in counts.most_common():
                pct = (cnt / total) * 100
                f.write(f"| {label} | {cnt} | {pct:.1f}% |\n")
            f.write("\n")
        
        write_section("Sex distribution", sex_counts)
        write_section("Age category", age_counts)
        write_section("Histological subtype", histology_counts)
        write_section("Anatomical location", location_counts)
        write_section("Tumor grade", grade_counts)
        write_section("Treatment setting", setting_counts)
        
        f.write("## Per-case detail\n\n")
        f.write("| Case | Age | Sex | Histology | Location | Grade | Setting |\n")
        f.write("|---|---|---|---|---|---|---|\n")
        for r in rows:
            f.write(f"| {r['case_id']} | {r['age'] or '?'} | {r['sex'] or '?'} | "
                    f"{r['histology']} | {r['location']} | {r['grade']} | "
                    f"{r['treatment_setting']} |\n")
    
    print(f"Markdown summary saved: {OUTPUT_MD}\n")
    print("Cases with 'Unclassified' or '?' need manual review")


if __name__ == "__main__":
    main()
