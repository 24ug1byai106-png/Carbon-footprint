from models.schemas import CalculationInput, CalculationResponse, CarbonBreakdown

class CalculatorService:
    # Carbon footprint factors
    TRANSPORT_FACTORS = {
        "car": 0.192,
        "bus": 0.105,
        "train": 0.041,
        "bike": 0.0,
        "walk": 0.0
    }

    ELECTRICITY_FACTOR = 0.82

    DIET_FACTORS = {
        "vegetarian": 2.0,
        "non_vegetarian": 5.0,
        "non-vegetarian": 5.0,
        "vegan": 1.0
    }

    PLASTIC_FACTORS = {
        "low": 1.0,
        "medium": 3.0,
        "high": 5.0
    }

    @classmethod
    def calculate_footprint(cls, data: CalculationInput) -> CalculationResponse:
        # Standardize strings for mapping
        transport_mode = data.transport_mode.lower().strip()
        diet = data.diet.lower().strip().replace(" ", "_")
        plastic_usage = data.plastic_usage.lower().strip()

        # Calculate individual elements
        transport_factor = cls.TRANSPORT_FACTORS.get(transport_mode, 0.0)
        transport_co2 = round(data.distance_km * transport_factor, 2)

        electricity_co2 = round(data.electricity_kwh * cls.ELECTRICITY_FACTOR, 2)

        diet_co2 = float(cls.DIET_FACTORS.get(diet, 0.0))

        plastic_co2 = float(cls.PLASTIC_FACTORS.get(plastic_usage, 0.0))

        # Sum and round
        total_carbon = round(transport_co2 + electricity_co2 + diet_co2 + plastic_co2, 2)

        # Determine grade
        grade = cls.get_grade(total_carbon)

        # Build response
        breakdown = CarbonBreakdown(
            transport=transport_co2,
            electricity=electricity_co2,
            diet=diet_co2,
            plastic=plastic_co2
        )

        return CalculationResponse(
            total_carbon=total_carbon,
            breakdown=breakdown,
            grade=grade
        )

    @staticmethod
    def get_grade(total_carbon: float) -> str:
        if total_carbon <= 5.0:
            return "A+"
        elif total_carbon <= 10.0:
            return "A"
        elif total_carbon <= 20.0:
            return "B"
        elif total_carbon <= 30.0:
            return "C"
        else:
            return "D"
