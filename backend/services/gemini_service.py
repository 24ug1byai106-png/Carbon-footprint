import json
import logging
from typing import Dict, Any
from utils.config import settings
from models.schemas import RecommendationInput, RecommendationResponse, ActionRecommendation

logger = logging.getLogger(__name__)

# Try importing Google Generative AI library
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    logger.warning("google-generativeai package not installed. Using mock service.")

class GeminiService:
    @classmethod
    def get_recommendations(cls, data: RecommendationInput) -> RecommendationResponse:
        # Check if the API key is set to default or placeholder
        is_placeholder_key = (
            not settings.GEMINI_API_KEY 
            or settings.GEMINI_API_KEY == "YOUR_GEMINI_API_KEY"
            or "YOUR" in settings.GEMINI_API_KEY.upper()
        )

        if not GEMINI_AVAILABLE or is_placeholder_key:
            logger.info("Using mock recommendations (Gemini API key is not configured or library is missing).")
            return cls.generate_mock_recommendations(data)

        try:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            # Using gemini-1.5-flash which is fast, cost-effective, and supports JSON output schemas
            model = genai.GenerativeModel("gemini-1.5-flash")

            prompt = f"""
            You are a world-class sustainability expert and carbon footprint consultant.
            Analyze the following personal carbon footprint breakdown:
            - Total Carbon: {data.total_carbon} kg CO2
            - Transport emissions: {data.breakdown.transport} kg CO2
            - Electricity emissions: {data.breakdown.electricity} kg CO2
            - Diet emissions: {data.breakdown.diet} kg CO2
            - Plastic usage emissions: {data.breakdown.plastic} kg CO2

            Based on this specific breakdown, suggest exactly 5 highly personalized, practical, and actionable steps the user can take to reduce their carbon footprint.
            For each recommendation, estimate the potential CO2 savings (in kg CO2) that this action can yield. Make sure the estimates are reasonable and relevant to the user's specific high emission areas.
            Provide a warm, inspiring, and encouraging motivational summary (around 2-3 sentences) to conclude.

            Format the response strictly as a JSON object matching this schema:
            {{
                "actions": [
                    {{
                        "action": "Description of action...",
                        "estimated_savings_co2": 1.5
                    }}
                ],
                "motivational_summary": "Encouraging message here..."
            }}
            """

            # Configure Generation Config for structured JSON response
            generation_config = {
                "response_mime_type": "application/json",
            }

            response = model.generate_content(
                prompt,
                generation_config=generation_config
            )

            response_text = response.text
            # Parse the JSON response
            result_json = json.loads(response_text)

            # Map the parsed JSON to our RecommendationResponse model
            actions_list = []
            for item in result_json.get("actions", [])[:5]: # Ensure exactly or up to 5 actions
                actions_list.append(
                    ActionRecommendation(
                        action=item.get("action", ""),
                        estimated_savings_co2=float(item.get("estimated_savings_co2", 0.0))
                    )
                )

            # Ensure we have at least some recommendations
            if not actions_list:
                return cls.generate_mock_recommendations(data)

            return RecommendationResponse(
                actions=actions_list,
                motivational_summary=result_json.get("motivational_summary", "Every small change counts. Let's work together to make a greener planet!")
            )

        except Exception as e:
            logger.error(f"Error calling Gemini API: {e}. Falling back to mock recommendations.")
            return cls.generate_mock_recommendations(data)

    @classmethod
    def generate_mock_recommendations(cls, data: RecommendationInput) -> RecommendationResponse:
        """
        Generates contextual, high-quality recommendations based on the user's emissions
        without calling the external Gemini API. Used as a safe fallback.
        """
        # Determine the user's biggest emission source
        breakdown_dict = {
            "transport": data.breakdown.transport,
            "electricity": data.breakdown.electricity,
            "diet": data.breakdown.diet,
            "plastic": data.breakdown.plastic
        }
        
        highest_source = max(breakdown_dict, key=breakdown_dict.get)

        # Bank of recommendations
        recommendations = {
            "transport": [
                {"action": "Car pool with colleagues or use public transport (bus/train) for daily commutes.", "savings": round(data.breakdown.transport * 0.4, 2)},
                {"action": "Consider walking or bicycling for trips under 3 km.", "savings": round(data.breakdown.transport * 0.15, 2)},
                {"action": "Keep vehicle tires properly inflated and get regular maintenance to improve fuel efficiency by up to 3%.", "savings": round(data.breakdown.transport * 0.05, 2)}
            ],
            "electricity": [
                {"action": "Switch to LED lighting throughout your home, which uses 75% less energy than incandescent bulbs.", "savings": round(data.breakdown.electricity * 0.15, 2)},
                {"action": "Unplug electronics (phantom loads) when not in use or use smart power strips.", "savings": round(data.breakdown.electricity * 0.08, 2)},
                {"action": "Adjust thermostat settings: 1-2 degrees warmer in summer and cooler in winter to save energy.", "savings": round(data.breakdown.electricity * 0.12, 2)}
            ],
            "diet": [
                {"action": "Incorporate 2-3 entirely plant-based (vegan) days into your weekly meal plan.", "savings": round(data.breakdown.diet * 0.3, 2)},
                {"action": "Reduce meat consumption, especially beef and pork, substituting with poultry, fish, or legumes.", "savings": round(data.breakdown.diet * 0.25, 2)},
                {"action": "Minimize food waste by meal planning and freezing leftovers, which lowers landfill emissions.", "savings": round(data.breakdown.diet * 0.1, 2)}
            ],
            "plastic": [
                {"action": "Switch to reusable canvas shopping bags and stainless steel water bottles to eliminate single-use plastics.", "savings": round(data.breakdown.plastic * 0.5, 2)},
                {"action": "Avoid purchasing heavily packaged goods and choose items packaged in cardboard, glass, or aluminum.", "savings": round(data.breakdown.plastic * 0.3, 2)},
                {"action": "Implement a strict home recycling system to ensure clean plastics are successfully processed.", "savings": round(data.breakdown.plastic * 0.2, 2)}
            ]
        }

        # Build list of 5 actions: prioritize the highest source, then fill with others
        selected_actions = []
        
        # Take up to 2-3 from the highest source
        for item in recommendations[highest_source]:
            selected_actions.append(
                ActionRecommendation(action=item["action"], estimated_savings_co2=max(item["savings"], 0.1))
            )

        # Fill the rest from other categories
        for category, items in recommendations.items():
            if category == highest_source:
                continue
            if len(selected_actions) >= 5:
                break
            selected_actions.append(
                ActionRecommendation(action=items[0]["action"], estimated_savings_co2=max(items[0]["savings"], 0.1))
            )

        # Truncate or pad to exactly 5 actions
        selected_actions = selected_actions[:5]
        while len(selected_actions) < 5:
            # Fallback filler
            selected_actions.append(
                ActionRecommendation(action="Plant a small indoor herb garden or support local urban tree planting initiatives.", estimated_savings_co2=0.5)
            )

        # Generate a motivational summary based on the highest source
        summaries = {
            "transport": "You have a solid foundation, but addressing transport emissions can make a massive difference. Transitioning even a few trips to green alternatives will shrink your footprint quickly!",
            "electricity": "Great job logging your data! Your home energy is the largest contributor to your footprint. Taking small steps to conserve electricity will yield significant savings and lower utility bills.",
            "diet": "Thank you for tracking your impact! Making conscious choices in the kitchen is one of the most powerful and immediate ways to lower your ecological footprint.",
            "plastic": "Your plastic usage presents a direct path to positive change. By phasing out single-use items, you are not only saving emissions but also keeping our oceans and ecosystems healthy!"
        }
        
        motivational_summary = summaries.get(highest_source, "Every small sustainability choice you make creates a ripple effect of positive change. Start with one action today!")

        return RecommendationResponse(
            actions=selected_actions,
            motivational_summary=motivational_summary
        )
