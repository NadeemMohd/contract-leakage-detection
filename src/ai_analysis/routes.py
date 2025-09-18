from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from .analyzer import ContractAnalyzer
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize contract analyzer
contract_analyzer = ContractAnalyzer()

@router.post("/{contract_id}/analyze")
async def analyze_contract(contract_id: str) -> Dict[str, Any]:
    """
    Analyze a contract using AI/LLM and extract key information.
    """
    try:
        # Read contract content
        try:
            with open(f"data/contracts/{contract_id}.txt", 'r', encoding='utf-8') as f:
                contract_text = f.read()
        except FileNotFoundError:
            raise HTTPException(status_code=404, detail="Contract not found")
        
        # Extract key information
        contract_info = contract_analyzer.extract_key_information(contract_text)
        
        # Identify potential risks
        risks = contract_analyzer.identify_risks(contract_info)
        
        return {
            "contract_id": contract_id,
            "analysis": contract_info,
            "risks": risks
        }
        
    except Exception as e:
        logger.error(f"Error analyzing contract {contract_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{contract_id}/analysis")
async def get_contract_analysis(contract_id: str) -> Dict[str, Any]:
    """
    Retrieve the analysis results for a contract.
    """
    try:
        # TODO: Implement storage and retrieval of analysis results
        # For now, re-analyze the contract
        return await analyze_contract(contract_id)
        
    except Exception as e:
        logger.error(f"Error retrieving analysis for contract {contract_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))