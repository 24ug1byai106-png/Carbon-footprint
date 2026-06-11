from pydantic import BaseModel, Field
from typing import Dict, List, Optional
from datetime import datetime

class CalculationInput(BaseModel):
    transport_mode: str = Field(..., description="Transport mode. E.g. 'car', 'bus', 'train', 'bike', 'walk'")
    distance_km: float = Field(..., ge=0, description="Distance traveled in kilometers")
    electricity_kwh: float = Field(..., ge=0, description="Electricity consumed in kWh")
    diet: str = Field(..., description="Diet type. E.g. 'vegetarian', 'non_vegetarian', 'vegan'")
    plastic_usage: str = Field(..., description="Plastic usage level. E.g. 'low', 'medium', 'high'")

    model_config = {
        "json_schema_extra": {
            "example": {
                "transport_mode": "car",
                "distance_km": 20.0,
                "electricity_kwh": 8.0,
                "diet": "non_vegetarian",
                "plastic_usage": "medium"
            }
        }
    }

class CarbonBreakdown(BaseModel):
    transport: float
    electricity: float
    diet: float
    plastic: float

class CalculationResponse(BaseModel):
    total_carbon: float
    breakdown: CarbonBreakdown
    grade: str

    model_config = {
        "from_attributes": True
    }

class HistoryItemResponse(BaseModel):
    id: int
    timestamp: datetime
    transport_mode: str
    distance_km: float
    electricity_kwh: float
    diet: str
    plastic_usage: str
    total_carbon: float
    breakdown: CarbonBreakdown
    grade: str

    model_config = {
        "from_attributes": True
    }

class RecommendationInput(BaseModel):
    total_carbon: float
    breakdown: CarbonBreakdown

    model_config = {
        "json_schema_extra": {
            "example": {
                "total_carbon": 18.4,
                "breakdown": {
                    "transport": 3.84,
                    "electricity": 6.56,
                    "diet": 5.0,
                    "plastic": 3.0
                }
            }
        }
    }

class ActionRecommendation(BaseModel):
    action: str = Field(..., description="The recommended action to take")
    estimated_savings_co2: float = Field(..., description="Estimated CO2 savings in kg")

class RecommendationResponse(BaseModel):
    actions: List[ActionRecommendation] = Field(..., description="5 personalized recommendations")
    motivational_summary: str = Field(..., description="A motivational summary encouraging the user")

class SummaryInput(BaseModel):
    total_carbon: float = Field(..., description="Current total carbon score/footprint")

    model_config = {
        "json_schema_extra": {
            "example": {
                "total_carbon": 15.6
            }
        }
    }

class SummaryResponse(BaseModel):
    status: str
    grade: str
    comparison_message: str
