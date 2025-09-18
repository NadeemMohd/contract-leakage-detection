import pytest
from pathlib import Path
from src.contract_ingestion.processor import ContractIngestion

@pytest.fixture
def contract_processor():
    return ContractIngestion(storage_path="data/test_contracts")

def test_process_pdf(contract_processor, tmp_path):
    # Create a simple PDF for testing
    test_pdf_path = tmp_path / "test_contract.pdf"
    # TODO: Create test PDF file
    
    # Process the PDF
    content = contract_processor.process_pdf(str(test_pdf_path))
    
    # Verify content
    assert isinstance(content, dict)
    assert len(content) > 0
    
def test_save_processed_contract(contract_processor):
    # Test data
    contract_id = "test-contract-001"
    content = {
        "page_1": "Test contract content page 1",
        "page_2": "Test contract content page 2"
    }
    
    # Save the contract
    saved_path = contract_processor.save_processed_contract(contract_id, content)
    
    # Verify file was created
    assert Path(saved_path).exists()
    
    # Verify content was saved correctly
    with open(saved_path, 'r', encoding='utf-8') as f:
        saved_content = f.read()
        assert "Test contract content page 1" in saved_content
        assert "Test contract content page 2" in saved_content