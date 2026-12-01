
from fastapi import FastAPI
from pydantic import BaseModel, Field
from models.predict_denial import predict_denial

app = FastAPI(
    title="RevCycleIQ API",
    description="Healthcare Revenue Cycle Intelligence Platform",
    version="1.0.0"
)


class ClaimInput(BaseModel):
    claim_amount: float = Field(gt=0)
    authorization_status: str
    eligibility_verified: str
    documentation_complete: str
    timely_filing: str
    medical_necessity_supported: str
    modifier_mismatch: str
    payer_type: str
    facility_type: str
    state: str
    claim_month: int = Field(ge=1, le=12)
    claim_day_of_week: int = Field(ge=0, le=6)


@app.get("/")
def home():
    return {
        "message": "Welcome to RevCycleIQ API",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/predict-denial")
def predict_claim_denial(claim: ClaimInput):
    result = predict_denial(claim.model_dump())

    return {
        "project": "RevCycleIQ",
        "prediction": result
    }
