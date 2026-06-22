"""
Pydantic schema for structured Sarcoma Tumor Board recommendations.
Schema v3 with clarified imaging/staging semantics.
"""

from typing import Literal, Optional, List
from pydantic import BaseModel, Field


class ImagingRecommended(BaseModel):
    MRI: bool
    CT: bool
    XR: bool
    US: bool
    PETCT: bool


class StagingRecommended(BaseModel):
    CT_CHEST: bool
    CT_ABD_PEL: bool
    OTHER: Optional[str] = None


class FunctionalRecon(BaseModel):
    NERVE_TRANSFER: bool
    TENDON_RECON: bool
    VASCULAR_RECON: bool


class RtDose(BaseModel):
    GY_TOTAL: Optional[int] = None
    FRACTIONS: Optional[int] = None


class TumorBoardRecommendation(BaseModel):
    case_snapshot: List[str] = Field(..., min_length=3, max_length=6)
    critical_missing_information: List[str] = Field(default_factory=list)

    diagnostics_rationale: str
    imaging_recommended: ImagingRecommended
    staging_recommended: StagingRecommended

    radiology_interpretation: str
    pathology_interpretation: str

    surgical_strategy: str
    surgery_decision: Literal["none", "biopsy", "wide_excision", "compartment_resection", "amputation", "watch_and_wait"]
    margins_goal: Literal["R0_intended", "R1_acceptable", "unclear"]

    reconstruction_plan: str
    recon_decision: Literal["none", "skin_graft", "local_flap", "pedicled_flap", "free_flap"]
    functional_recon: FunctionalRecon

    radiation_rationale: str
    rt_decision: Literal["no", "neoadjuvant", "adjuvant", "intraoperative"]
    rt_dose: RtDose

    systemic_rationale: str
    systemic_decision: Literal["no", "neoadjuvant", "adjuvant", "palliative"]
    chemo_1l: str
    chemo_2l: str
    io_target: Literal["yes", "no", "unclear"]