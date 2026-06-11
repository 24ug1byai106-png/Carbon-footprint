from fastapi import APIRouter, status
from models.schemas import SummaryInput, SummaryResponse
from services.calculator_service import CalculatorService

router = APIRouter(
    prefix="/summary",
    tags=["Dashboard Summary"]
)

# Benchmark daily carbon footprint per person (e.g. 16.0 kg CO2e)
AVERAGE_DAILY_FOOTPRINT = 16.0

@router.post("", response_model=SummaryResponse)
def get_dashboard_summary(data: SummaryInput):
    """
    Get dashboard summary based on current carbon score.
    Returns status level, grade, and comparison message with the average baseline.
    """
    total_carbon = data.total_carbon
    grade = CalculatorService.get_grade(total_carbon)
    
    # Determine status and comparison message based on score
    if total_carbon <= 5.0:
        status_text = "Eco-Champion"
        comparison_message = "Your footprint is exceptionally low. You are leading the way in sustainability!"
    elif total_carbon <= 10.0:
        status_text = "Eco-Friendly"
        comparison_message = "Your footprint is lower than average. Keep up the excellent work!"
    elif total_carbon <= 16.0:
        status_text = "Moderate Impact"
        comparison_message = "Your footprint is near the daily average. Small adjustments can make you carbon-neutral!"
    elif total_carbon <= 25.0:
        status_text = "High Impact"
        comparison_message = "Your footprint is slightly higher than the daily average. There is good room for improvement."
    else:
        status_text = "Extreme Impact"
        comparison_message = "Your footprint is significantly higher than the daily average. Try focusing on reducing transport or energy usage."

    return SummaryResponse(
        status=status_text,
        grade=grade,
        comparison_message=comparison_message
    )
