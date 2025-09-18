import pytest
from src.ai_analysis.analyzer import ContractAnalyzer

@pytest.fixture
def contract_analyzer():
    return ContractAnalyzer()

def test_extract_key_information(contract_analyzer):
    # Test contract text
    contract_text = """
    RENEWAL TERMS:
    This agreement shall automatically renew on January 1, 2026.
    
    SERVICE LEVEL AGREEMENT:
    - System Uptime: 99.9%
    - Response Time: < 200ms
    - Support Response: 4 hours
    
    PENALTIES:
    1. $1000 per hour of downtime
    2. $500 per SLA breach
    """
    
    # Extract information
    info = contract_analyzer.extract_key_information(contract_text)
    
    # Verify extracted information
    assert isinstance(info, dict)
    assert "renewal_dates" in info
    assert any("2026" in date for date in info["renewal_dates"])
    assert "sla_thresholds" in info
    assert any("99.9%" in str(sla) for sla in info["sla_thresholds"])

def test_identify_risks(contract_analyzer):
    # Test contract information
    contract_info = {
        "renewal_dates": ["2026-01-01"],
        "sla_thresholds": [
            {"metric": "uptime", "value": "99.9%"},
            {"metric": "response_time", "value": "200ms"}
        ],
        "penalty_clauses": [
            "$1000 per hour of downtime",
            "$500 per SLA breach"
        ]
    }
    
    # Identify risks
    risks = contract_analyzer.identify_risks(contract_info)
    
    # Verify risks
    assert isinstance(risks, list)
    assert len(risks) > 0
    assert all(isinstance(risk, dict) for risk in risks)
    assert all("title" in risk and "description" in risk for risk in risks)