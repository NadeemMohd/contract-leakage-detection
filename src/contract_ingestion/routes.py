from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import Dict, Any
import uuid
from pathlib import Path
from .processor import ContractIngestion
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize contract ingestion
contract_processor = ContractIngestion()

@router.post("/upload")
async def upload_contract(file: UploadFile = File(...)) -> Dict[str, Any]:
    """
    Upload and process a contract PDF file.
    """
    try:
        # Validate file type
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Only PDF files are accepted")
        
        # Generate unique contract ID
        contract_id = str(uuid.uuid4())
        
        # Create temporary file path
        temp_path = Path(f"data/temp/{contract_id}.pdf")
        temp_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Save uploaded file
        try:
            content = await file.read()
            with open(temp_path, "wb") as f:
                f.write(content)
            
            # Process the PDF
            content = contract_processor.process_pdf(str(temp_path))
            
            # Save processed content
            saved_path = contract_processor.save_processed_contract(contract_id, content)
            
            return {
                "contract_id": contract_id,
                "filename": file.filename,
                "status": "processed",
                "saved_path": saved_path,
                "page_count": len(content)
            }
            
        finally:
            # Clean up temporary file
            if temp_path.exists():
                temp_path.unlink()
                
    except Exception as e:
        logger.error(f"Error processing contract: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{contract_id}")
async def get_contract(contract_id: str) -> Dict[str, Any]:
    """
    Retrieve a processed contract by ID.
    """
    try:
        file_path = Path(f"data/contracts/{contract_id}.txt")
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="Contract not found")
            
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        return {
            "contract_id": contract_id,
            "content": content
        }
        
    except Exception as e:
        logger.error(f"Error retrieving contract {contract_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))