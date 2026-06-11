import sys
import os

# Adjust path to import from backend
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.schemas import CalculationInput, CarbonBreakdown, SummaryInput
from services.calculator_service import CalculatorService
from routers.summary import get_dashboard_summary

def test_calculator_service():
    print("Testing CalculatorService...")
    # Test case 1: Vegetarian, medium plastic, bus
    input_data = CalculationInput(
        transport_mode="bus",
        distance_km=50.0,
        electricity_kwh=10.0,
        diet="vegetarian",
        plastic_usage="medium"
    )
    
    response = CalculatorService.calculate_footprint(input_data)
    
    # Bus factor = 0.105 -> 50 * 0.105 = 5.25
    # Electricity factor = 0.82 -> 10 * 0.82 = 8.2
    # Diet Vegetarian = 2.0
    # Plastic Medium = 3.0
    # Expected Total = 5.25 + 8.2 + 2.0 + 3.0 = 18.45
    # Grade for 18.45 -> 'B' (10-20 = B)
    
    assert response.total_carbon == 18.45, f"Expected 18.45, got {response.total_carbon}"
    assert response.breakdown.transport == 5.25, f"Expected 5.25, got {response.breakdown.transport}"
    assert response.breakdown.electricity == 8.2, f"Expected 8.2, got {response.breakdown.electricity}"
    assert response.breakdown.diet == 2.0, f"Expected 2.0, got {response.breakdown.diet}"
    assert response.breakdown.plastic == 3.0, f"Expected 3.0, got {response.breakdown.plastic}"
    assert response.grade == "B", f"Expected B, got {response.grade}"
    
    print("CalculatorService test PASSED.")

def test_grading_logic():
    print("Testing Grading Logic...")
    assert CalculatorService.get_grade(3.5) == "A+", "Failed for 3.5"
    assert CalculatorService.get_grade(5.0) == "A+", "Failed for 5.0"
    assert CalculatorService.get_grade(7.2) == "A", "Failed for 7.2"
    assert CalculatorService.get_grade(10.0) == "A", "Failed for 10.0"
    assert CalculatorService.get_grade(15.6) == "B", "Failed for 15.6"
    assert CalculatorService.get_grade(25.0) == "C", "Failed for 25.0"
    assert CalculatorService.get_grade(35.0) == "D", "Failed for 35.0"
    print("Grading Logic tests PASSED.")

def test_summary_logic():
    print("Testing Summary Router logic...")
    # Test eco champion
    resp = get_dashboard_summary(SummaryInput(total_carbon=4.2))
    assert resp.grade == "A+"
    assert resp.status == "Eco-Champion"
    
    # Test extreme impact
    resp = get_dashboard_summary(SummaryInput(total_carbon=32.0))
    assert resp.grade == "D"
    assert resp.status == "Extreme Impact"
    print("Summary Router logic tests PASSED.")

if __name__ == "__main__":
    try:
        test_calculator_service()
        test_grading_logic()
        test_summary_logic()
        print("\nALL OFFLINE TESTS PASSED SUCCESSFULLY!")
    except AssertionError as e:
        print(f"\nTEST FAILED: {e}")
        sys.exit(1)
