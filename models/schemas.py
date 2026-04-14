from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum

class PatientType(str, Enum):
    NEONATE = "neonate"       # 0-28 days
    INFANT = "infant"         # 1-12 months
    CHILD = "child"           # 1-12 years
    ADULT = "adult"

class Vital(BaseModel):
    heart_rate: Optional[float] = None
    respiratory_rate: Optional[float] = None
    temperature: Optional[float] = None
    spo2: Optional[float] = None
    blood_pressure_systolic: Optional[float] = None

class PatientRequest(BaseModel):
    age_days: int = Field(..., description="Patient age in DAYS (e.g., newborn = 1, 1 year old = 365)")
    weight_kg: float = Field(..., gt=0, description="Weight in kilograms")
    diagnosis: str = Field(..., description="Primary diagnosis or clinical concern")
    symptoms: Optional[List[str]] = []
    vitals: Optional[Vital] = None
    allergies: Optional[List[str]] = []
    current_medications: Optional[List[str]] = []
    gestational_age_weeks: Optional[int] = Field(None, description="For neonates: gestational age at birth")
    notes: Optional[str] = None

class DrugRecommendation(BaseModel):
    drug_name: str
    dose_mg_per_kg: Optional[float] = None
    calculated_dose_mg: Optional[float] = None
    frequency: str
    route: str
    duration: Optional[str] = None
    warnings: List[str] = []
    contraindicated: bool = False
    confidence: str   # "high", "moderate", "low"
    guideline_source: str

class ClinicalResponse(BaseModel):
    patient_summary: str
    patient_type: str
    recommendations: List[DrugRecommendation]
    general_warnings: List[str]
    requires_specialist: bool
    reasoning: str
    disclaimer: str = "This is AI-generated guidance only. Always verify with a licensed clinician."