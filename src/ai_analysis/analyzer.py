from typing import Dict, List, Any
import openai
from src.config import (
    AZURE_OPENAI_API_KEY,
    AZURE_OPENAI_ENDPOINT,
    AZURE_OPENAI_API_VERSION,
    MODEL_NAME,
    TEMPERATURE,
    MAX_TOKENS
)
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ContractAnalyzer:
    def __init__(self):
        """Initialize the contract analyzer with Azure OpenAI configuration."""
        openai.api_key = AZURE_OPENAI_API_KEY
        openai.api_base = AZURE_OPENAI_ENDPOINT
        openai.api_version = AZURE_OPENAI_API_VERSION
        openai.api_type = 'azure'
        
        self.model_name = MODEL_NAME
        self.temperature = TEMPERATURE
        self.max_tokens = MAX_TOKENS

    def extract_key_information(self, contract_text: str) -> Dict[str, Any]:
        """Extract key information from contract text using LLM.
        
        Args:
            contract_text (str): The text content of the contract
            
        Returns:
            Dict[str, Any]: Extracted key information
        """
        try:
            prompt = f"""Analyze the following contract text and extract key information:
            - Renewal dates
            - SLA thresholds
            - Penalty clauses
            - Volume commitments
            - Payment terms
            
            Contract text:
            {contract_text}
            
            Provide the information in a structured format."""

            response = openai.Completion.create(
                engine=self.model_name,
                prompt=prompt,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            # Process the response and structure the information
            analysis_result = self._process_llm_response(response.choices[0].text)
            logger.info("Successfully extracted key information from contract")
            return analysis_result
            
        except Exception as e:
            logger.error(f"Error analyzing contract: {str(e)}")
            raise

    def identify_risks(self, contract_info: Dict[str, Any]) -> List[Dict[str, str]]:
        """Identify potential risks and leakage points in the contract.
        
        Args:
            contract_info (Dict[str, Any]): Extracted contract information
            
        Returns:
            List[Dict[str, str]]: List of identified risks
        """
        try:
            # Convert contract info to a format suitable for the prompt
            contract_summary = "\n".join([f"{k}: {v}" for k, v in contract_info.items()])
            
            prompt = f"""Analyze the following contract information and identify potential revenue leakage risks:

            Contract Information:
            {contract_summary}

            Consider:
            1. Missing or unclear renewal terms
            2. Unenforceable penalty clauses
            3. Vague SLA definitions
            4. Unclear volume discount terms
            5. Payment term inconsistencies

            Provide specific risks and their potential impact."""

            response = openai.Completion.create(
                engine=self.model_name,
                prompt=prompt,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            risks = self._process_risk_response(response.choices[0].text)
            logger.info(f"Identified {len(risks)} potential risks in the contract")
            return risks
            
        except Exception as e:
            logger.error(f"Error identifying risks: {str(e)}")
            raise

    def _process_llm_response(self, response_text: str) -> Dict[str, Any]:
        """Process the LLM response and structure the information."""
        try:
            info = {}
            current_section = None
            lines = response_text.split('\n')
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                    
                # Check if line is a section header
                if line.endswith(':'):
                    current_section = line[:-1].lower().replace(' ', '_')
                    info[current_section] = []
                elif current_section and line.startswith('- '):
                    info[current_section].append(line[2:])
                elif current_section:
                    info[current_section].append(line)
            
            # Process specific fields
            if 'renewal_dates' in info:
                info['renewal_dates'] = [date.strip() for date in info['renewal_dates']]
            
            if 'sla_thresholds' in info:
                info['sla_thresholds'] = [
                    {
                        'metric': threshold.split(':')[0].strip(),
                        'value': threshold.split(':')[1].strip()
                    }
                    for threshold in info['sla_thresholds']
                    if ':' in threshold
                ]
            
            logger.info(f"Processed contract information with {len(info)} sections")
            return info
            
        except Exception as e:
            logger.error(f"Error processing LLM response: {str(e)}")
            return {}

    def _process_risk_response(self, response_text: str) -> List[Dict[str, str]]:
        """Process the risk analysis response and structure the risks."""
        try:
            risks = []
            current_risk = None
            lines = response_text.split('\n')
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                if line.startswith('Risk:'):
                    if current_risk:
                        risks.append(current_risk)
                    current_risk = {'title': line[5:].strip(), 'description': '', 'impact': '', 'severity': 'medium'}
                elif line.startswith('Impact:') and current_risk:
                    current_risk['impact'] = line[7:].strip()
                elif line.startswith('Severity:') and current_risk:
                    current_risk['severity'] = line[9:].strip().lower()
                elif current_risk:
                    if current_risk['description']:
                        current_risk['description'] += ' '
                    current_risk['description'] += line
            
            if current_risk:
                risks.append(current_risk)
            
            logger.info(f"Processed {len(risks)} risks from analysis")
            return risks
            
        except Exception as e:
            logger.error(f"Error processing risk response: {str(e)}")
            return []