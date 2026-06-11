from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from models.database import get_db
from models.database_models import CarbonCalculation
from models.schemas import CalculationInput, CalculationResponse, HistoryItemResponse, CarbonBreakdown
from services.calculator_service import CalculatorService

router = APIRouter(
    prefix="/calculate",
    tags=["Carbon Calculator"]
)

@router.post("", response_model=CalculationResponse, status_code=status.HTTP_201_CREATED)
def calculate_carbon_footprint(data: CalculationInput, db: Session = Depends(get_db)):
    """
    Calculate carbon footprint based on transport, electricity, diet, and plastic usage.
    Automatically saves the entry to the SQLite database.
    """
    try:
        # Calculate emissions
        response = CalculatorService.calculate_footprint(data)
        
        # Save to database
        db_calculation = CarbonCalculation(
            transport_mode=data.transport_mode,
            distance_km=data.distance_km,
            electricity_kwh=data.electricity_kwh,
            diet=data.diet,
            plastic_usage=data.plastic_usage,
            total_carbon=response.total_carbon,
            breakdown_transport=response.breakdown.transport,
            breakdown_electricity=response.breakdown.electricity,
            breakdown_diet=response.breakdown.diet,
            breakdown_plastic=response.breakdown.plastic,
            grade=response.grade
        )
        db.add(db_calculation)
        db.commit()
        db.refresh(db_calculation)
        
        return response
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to calculate and store carbon footprint: {str(e)}"
        )

@router.get("/history", response_model=List[HistoryItemResponse])
def get_calculation_history(limit: int = 20, db: Session = Depends(get_db)):
    """
    Retrieve calculation history logs, sorted by most recent first.
    """
    try:
        logs = db.query(CarbonCalculation).order_by(CarbonCalculation.timestamp.desc()).limit(limit).all()
        
        history_items = []
        for log in logs:
            breakdown = CarbonBreakdown(
                transport=log.breakdown_transport,
                electricity=log.breakdown_electricity,
                diet=log.breakdown_diet,
                plastic=log.breakdown_plastic
            )
            history_items.append(
                HistoryItemResponse(
                    id=log.id,
                    timestamp=log.timestamp,
                    transport_mode=log.transport_mode,
                    distance_km=log.distance_km,
                    electricity_kwh=log.electricity_kwh,
                    diet=log.diet,
                    plastic_usage=log.plastic_usage,
                    total_carbon=log.total_carbon,
                    breakdown=breakdown,
                    grade=log.grade
                )
            )
        return history_items
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve logs history: {str(e)}"
        )
