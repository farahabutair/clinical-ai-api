import json
import os
import urllib.request
import urllib.error
from services.guidelines import load_all_guidelines

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"

def determine_patient_type(age_days: int) -> str:
    if age_days <= 28:
        return "neonate"
    elif age_days <= 365:
        return "infant"
    elif age_days <= 4380:
        return "child"
    return "adult"

def get_recommendations(patient) -> dict:
    guidelines_text = load_all_guidelines()
    patient_type = determine_patient_type(patient.age_days)

    age_years = patient.age_days / 365
    age_display = f"{patient.age_days} days old" if patient.age_days <= 60 else f"{age_years:.1f} years old"

    prompt = f"""
You are a clinical pharmacist AI assistant. A clinician needs medication guidance for this patient.

PATIENT DATA:
- Age: {age_display} (Patient type: {patient_type})
- Weight: {patient.weight_kg} kg
- Diagnosis: {patient.diagnosis}
- Symptoms: {', '.join(patient.symptoms) if patient.symptoms else 'Not specified'}
- Allergies: {', '.join(patient.allergies) if patient.allergies else 'None known'}
- Current medications: {', '.join(patient.current_medications) if patient.current_medications else 'None'}
{f'- Gestational age at birth: {patient.gestational_age_weeks} weeks' if patient.gestational_age_weeks else ''}
{f'- Vitals: HR {patient.vitals.heart_rate}, RR {patient.vitals.respiratory_rate}, Temp {patient.vitals.temperature}C, SpO2 {patient.vitals.spo2}%' if patient.vitals else ''}
{f'- Notes: {patient.notes}' if patient.notes else ''}

CLINICAL GUIDELINES:
{guidelines_text[:300000]}

{"CRITICAL: This is a NEONATE. Apply strict weight-based dosing. Flag any drug not proven safe in neonates." if patient_type == "neonate" else ""}
{"PEDIATRIC PATIENT: Use mg/kg dosing. Do NOT exceed adult maximum doses." if patient_type in ["infant", "child"] else ""}

Return ONLY a valid JSON object, no markdown, no extra text. Use this exact format:
{{
  "patient_summary": "brief one-line summary",
  "patient_type": "{patient_type}",
  "recommendations": [
    {{
      "drug_name": "Drug Name",
      "dose_mg_per_kg": 10.0,
      "calculated_dose_mg": 32.0,
      "frequency": "every 8 hours",
      "route": "oral",
      "duration": "5 days",
      "warnings": ["warning one", "warning two"],
      "contraindicated": false,
      "confidence": "high",
      "guideline_source": "Source document name"
    }}
  ],
  "general_warnings": ["any general warnings"],
  "requires_specialist": false,
  "reasoning": "2-3 sentence clinical reasoning citing the guideline used."
}}
"""

    body = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.2}
    }).encode("utf-8")

    req = urllib.request.Request(
        GEMINI_URL,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(req) as response:
        data = json.loads(response.read().decode("utf-8"))

    response_text = data["candidates"][0]["content"]["parts"][0]["text"].strip()

    # Strip markdown fences if present
    if response_text.startswith("```"):
        lines = response_text.split("\n")
        lines = [l for l in lines if not l.startswith("```")]
        response_text = "\n".join(lines).strip()

    result = json.loads(response_text)

    # Calculate doses if model didn't
    for rec in result.get("recommendations", []):
        if rec.get("dose_mg_per_kg") and not rec.get("calculated_dose_mg"):
            rec["calculated_dose_mg"] = round(rec["dose_mg_per_kg"] * patient.weight_kg, 2)

    result["disclaimer"] = "AI-generated guidance only. Always verify with a licensed clinician."
    return result