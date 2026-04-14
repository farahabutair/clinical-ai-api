from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from models.schemas import PatientRequest
from services.ai_service import get_recommendations
from services.guidelines import get_guidelines_summary
import logging
import uvicorn

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Clinical AI Guidance API",
    description="AI-powered medication recommendations based on clinical guidelines",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"status": "running", "message": "Clinical AI API is live"}

@app.get("/guidelines")
def list_guidelines():
    """See which guidelines are loaded."""
    return {"loaded_guidelines": get_guidelines_summary()}

@app.post("/recommend")
def recommend(patient: PatientRequest):
    """Main endpoint: send patient data, get medication recommendations."""
    logger.info(f"Request: {patient.diagnosis}, age {patient.age_days} days, {patient.weight_kg}kg")
    try:
        result = get_recommendations(patient)
        logger.info(f"Response generated. Requires specialist: {result.get('requires_specialist')}")
        return result
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)