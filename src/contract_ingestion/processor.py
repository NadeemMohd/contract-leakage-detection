import PyPDF2
from pathlib import Path
from typing import Dict, List
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ContractIngestion:
    def __init__(self, storage_path: str = None):
        """Initialize the contract ingestion module.
        
        Args:
            storage_path (str): Path to store processed contracts
        """
        self.storage_path = Path(storage_path) if storage_path else Path("data/contracts")
        self.storage_path.mkdir(parents=True, exist_ok=True)

    def process_pdf(self, file_path: str) -> Dict[str, str]:
        """Process a PDF contract and extract text content.
        
        Args:
            file_path (str): Path to the PDF file
            
        Returns:
            Dict[str, str]: Extracted text content with page numbers
        """
        try:
            pdf_content = {}
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    pdf_content[f"page_{page_num + 1}"] = page.extract_text()
                    
            logger.info(f"Successfully processed PDF: {file_path}")
            return pdf_content
            
        except Exception as e:
            logger.error(f"Error processing PDF {file_path}: {str(e)}")
            raise

    def save_processed_contract(self, contract_id: str, content: Dict[str, str]) -> str:
        """Save processed contract content to storage.
        
        Args:
            contract_id (str): Unique identifier for the contract
            content (Dict[str, str]): Processed contract content
            
        Returns:
            str: Path where the contract was saved
        """
        try:
            save_path = self.storage_path / f"{contract_id}.txt"
            
            with open(save_path, 'w', encoding='utf-8') as f:
                for page_num, text in content.items():
                    f.write(f"=== {page_num} ===\n")
                    f.write(text)
                    f.write("\n\n")
                    
            logger.info(f"Contract saved to: {save_path}")
            return str(save_path)
            
        except Exception as e:
            logger.error(f"Error saving contract {contract_id}: {str(e)}")
            raise