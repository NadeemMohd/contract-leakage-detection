import pytest
from src.prediction.predictor import LeakagePredictor

@pytest.fixture
def predictor():
    return LeakagePredictor()

def test_predict_leakage_risks(predictor):
    # Test contract information
    contract_info = {
        "contract_id": "test-001",
        "content": """
        RENEWAL TERMS:
        This agreement shall automatically renew on January 1, 2026.
        
        SERVICE LEVEL AGREEMENT:
        - System Uptime: 99.9%
        - Response Time: < 200ms
        
        VOLUME COMMITMENTS:
        Minimum monthly usage: 1000 API calls
        """
    }
    
    # Make predictions
    predictions = predictor.predict_leakage_risks(contract_info)
    
    # Verify predictions
    assert isinstance(predictions, dict)
    assert "high_risk_areas" in predictions
    assert "risk_score" in predictions
    assert isinstance(predictions["risk_score"], float)
    assert 0 <= predictions["risk_score"] <= 1
    assert "recommendations" in predictions
    assert isinstance(predictions["recommendations"], list)

def test_identify_high_risk_areas(predictor):
    # Test contract information
    contract_info = {
        "renewal_date": None,  # Missing renewal date
        "sla_thresholds": [
            {"metric": "uptime", "value": "99.9%"}
        ]
    }
    
    # Identify high-risk areas
    risk_areas = predictor._identify_high_risk_areas(contract_info)
    
    # Verify risk areas
    assert isinstance(risk_areas, list)
    assert len(risk_areas) > 0
    assert any(risk["area"] == "renewal_terms" for risk in risk_areas)
    assert all(isinstance(risk, dict) for risk in risk_areas)
    assert all("risk_level" in risk for risk in risk_areas)