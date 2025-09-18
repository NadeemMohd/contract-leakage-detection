from fastapi import APIRouter, HTTPException
from typing import Dict, Any, List
from .predictor import LeakagePredictor
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize leakage predictor
predictor = LeakagePredictor()

@router.post("/{contract_id}/predict")
async def predict_leakage(
    contract_id: str,
    historical_data: List[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Predict potential leakage risks for a contract.
    """
    try:
        # Get contract analysis
        try:
            with open(f"data/contracts/{contract_id}.txt", 'r', encoding='utf-8') as f:
                contract_info = {
                    "contract_id": contract_id,
                    "content": f.read()
                }
        except FileNotFoundError:
            raise HTTPException(status_code=404, detail="Contract not found")
        
        # Make predictions
        predictions = predictor.predict_leakage_risks(contract_info, historical_data)
        
        return {
            "contract_id": contract_id,
            "predictions": predictions
        }
        
    except Exception as e:
        logger.error(f"Error predicting leakage for contract {contract_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{contract_id}/risks")
async def get_risk_assessment(contract_id: str) -> Dict[str, Any]:
    """
    Get the risk assessment for a contract.
    """
    try:
        # For now, this will trigger a new prediction
        # In a production system, we would store and retrieve the assessment
        return await predict_leakage(contract_id)
        
    except Exception as e:
        logger.error(f"Error retrieving risk assessment for contract {contract_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/batch-predict")
async def batch_predict_leakage(
    contract_ids: List[str],
    historical_data: List[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Predict leakage risks for multiple contracts.
    """
    try:
        results = {}
        for contract_id in contract_ids:
            try:
                prediction = await predict_leakage(contract_id, historical_data)
                results[contract_id] = prediction
            except HTTPException as e:
                results[contract_id] = {"error": str(e.detail)}
                
        return {"results": results}
        
    except Exception as e:
        logger.error(f"Error in batch prediction: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))