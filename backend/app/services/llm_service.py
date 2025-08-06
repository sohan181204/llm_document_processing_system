import openai
from typing import List, Dict, Any, Optional
import json
import re
from datetime import datetime

from app.models.document import QueryRequest, QueryResponse
from app.utils.logger import get_logger

logger = get_logger(__name__)

class LLMService:
    def __init__(self, api_key: str, model: str = "gpt-4"):
        openai.api_key = api_key
        self.model = model
        
    def process_query(self, query: str, document_content: str) -> QueryResponse:
        """Process natural language query using LLM to extract structured information."""
        
        prompt = self._build_query_prompt(query, document_content)
        
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self._get_system_prompt()},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=2000
            )
            
            llm_response = response.choices[0].message.content
            parsed_response = self._parse_llm_response(llm_response)
            
            return QueryResponse(
                query=query,
                decision=parsed_response.get("decision", "unknown"),
                amount=parsed_response.get("amount"),
                justification=parsed_response.get("justification", ""),
                relevant_clauses=parsed_response.get("relevant_clauses", []),
                confidence=parsed_response.get("confidence", 0.8),
                processing_time=response.usage.total_tokens / 1000,  # Approximate
                document_references=parsed_response.get("document_references", [])
            )
            
        except Exception as e:
            logger.error(f"Error processing query with LLM: {str(e)}")
            raise
    
    def _build_query_prompt(self, query: str, document_content: str) -> str:
        """Build prompt for LLM to process query against document content."""
        
        return f"""
        You are an expert document processing system. Analyze the following query against the provided document content and provide a structured response.

        Query: {query}

        Document Content:
        {document_content[:5000]}  # Limit content to avoid token limits

        Please analyze this query and provide a response in the following JSON format:
        {{
            "decision": "approved|rejected|pending_review|unknown",
            "amount": <number or null>,
            "justification": "detailed explanation of the decision",
            "relevant_clauses": [
                {{
                    "clause_text": "exact text from document",
                    "clause_location": "page/section reference",
                    "relevance": "how this clause supports the decision"
                }}
            ],
            "confidence": 0.0-1.0,
            "document_references": ["specific references to document sections"]
        }}

        Focus on:
        1. Extracting key information from the query (age, procedure, location, policy details)
        2. Finding relevant clauses in the document
        3. Making a clear decision based on the document rules
        4. Providing specific justification with exact clause references
        """
    
    def _get_system_prompt(self) -> str:
        """Get system prompt for LLM."""
        return """You are an expert document processing system specializing in insurance, legal, and policy documents. Your role is to:

        1. Parse natural language queries to extract key details
        2. Search and retrieve relevant clauses from documents
        3. Make decisions based on document rules and policies
        4. Provide clear justification with exact clause references
        5. Return structured JSON responses

        Always be precise, accurate, and provide specific clause references."""
    
    def _parse_llm_response(self, response: str) -> Dict[str, Any]:
        """Parse LLM response into structured format."""
        try:
            # Try to extract JSON from response
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            
            # Fallback parsing if JSON extraction fails
            lines = response.strip().split('\n')
            result = {
                "decision": "unknown",
                "amount": None,
                "justification": response,
                "relevant_clauses": [],
                "confidence": 0.5,
                "document_references": []
            }
            
            # Simple parsing for key elements
            if "approved" in response.lower():
                result["decision"] = "approved"
            elif "rejected" in response.lower():
                result["decision"] = "rejected"
            
            # Extract amount if mentioned
            amount_match = re.search(r'\$?(\d+(?:\.\d{2})?)', response)
            if amount_match:
                result["amount"] = float(amount_match.group(1))
            
            return result
            
        except Exception as e:
            logger.error(f"Error parsing LLM response: {str(e)}")
            return {
                "decision": "error",
                "justification": f"Error processing response: {str(e)}",
                "relevant_clauses": [],
                "confidence": 0.0
            }
    
    def extract_key_info(self, query: str) -> Dict[str, Any]:
        """Extract key information from natural language query."""
        
        prompt = f"""
        Extract key information from this insurance/policy query:
        
        Query: {query}
        
        Return JSON with:
        {{
            "age": <number or null>,
            "gender": "male|female|other|unknown",
            "procedure": <procedure name or null>,
            "location": <location or null>,
            "policy_duration": <duration in months or null>,
            "additional_details": [<list of other relevant details>]
        }}
        """
        
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Extract structured information from insurance queries."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=500
            )
            
            result = response.choices[0].message.content
            json_match = re.search(r'\{.*\}', result, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            
            return {}
            
        except Exception as e:
            logger.error(f"Error extracting key info: {str(e)}")
            return {}
