from fastapi import APIRouter, HTTPException, status
from models.schemas import RecommendationInput, RecommendationResponse
from services.gemini_service import GeminiService

router = APIRouter(
    prefix="/recommendations",
    tags=["AI Recommendations"]
)

@router.post("", response_model=RecommendationResponse)
def get_sustainability_recommendations(data: RecommendationInput):
    """
    Generate 5 personalized eco-friendly action recommendations and carbon saving estimates
    based on the user's carbon footprint breakdown using the Gemini API.
    """
    try:
        return GeminiService.get_recommendations(data)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating recommendations: {str(e)}"
        )
