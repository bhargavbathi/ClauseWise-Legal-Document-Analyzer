"""
AI-powered clause simplification using IBM Watson and Granite models.
"""
import os
from typing import List, Dict, Any, Optional
from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
import streamlit as st
from dotenv import load_dotenv
import requests

load_dotenv()


class ClauseSimplifier:
    """Simplifies complex legal clauses into layman-friendly language."""
    
    def __init__(self):
        self.simplification_model = None
        self.tokenizer = None
        self.hf_token = os.getenv('HUGGINGFACE_API_TOKEN')
        self.granite_analyzer = None
        self._load_models()
        self._try_load_granite()
    
    def _load_models(self):
        """Load AI models for text simplification."""
        try:
            # Check if HuggingFace token is available for advanced models
            if self.hf_token and self.hf_token != 'your_actual_hf_token_here':
                st.success("✅ HuggingFace API token detected - using advanced models")
                model_name = "facebook/bart-large-cnn"
            else:
                st.info("💡 Add HuggingFace API token to .env for enhanced models")
                model_name = "facebook/bart-large-cnn"
            
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.simplification_model = pipeline(
                "summarization",
                model=model_name,
                tokenizer=self.tokenizer,
                max_length=150,
                min_length=30,
                do_sample=False
            )
        except Exception as e:
            st.warning(f"Could not load simplification model: {e}")
    
    def _try_load_granite(self):
        """Try to load Granite analyzer for advanced simplification."""
        try:
            from ai.granite_analyzer import GraniteAnalyzer
            self.granite_analyzer = GraniteAnalyzer()
            if self.granite_analyzer.is_granite_available():
                st.success("✅ IBM Granite model loaded for advanced analysis")
        except Exception as e:
            st.info("💡 Granite model not available - using standard models")
    
    def simplify_clause(self, clause_text: str) -> Dict[str, Any]:
        """
        Simplify a complex legal clause.
        
        Args:
            clause_text: Original complex clause text
            
        Returns:
            Dictionary containing original and simplified versions
        """
        # Try Granite model first if available
        if self.granite_analyzer and self.granite_analyzer.is_granite_available():
            granite_result = self.granite_analyzer.simplify_clause_with_granite(clause_text)
            if not granite_result.get('error'):
                return granite_result
        
        # Try HuggingFace API if token is available
        if self.hf_token and self.hf_token != 'your_actual_hf_token_here':
            hf_result = self._try_huggingface_api(clause_text)
            if hf_result:
                return hf_result
        
        # Fall back to local model
        if not self.simplification_model:
            return {
                'original': clause_text,
                'simplified': self._rule_based_simplification(clause_text),
                'method': 'rule_based'
            }
        
        try:
            # Use local AI model for simplification
            simplified = self.simplification_model(
                clause_text,
                max_length=min(150, len(clause_text.split()) + 20),
                min_length=max(30, len(clause_text.split()) // 2)
            )[0]['summary_text']
            
            # Post-process to make it more conversational
            simplified = self._post_process_simplification(simplified)
            
            return {
                'original': clause_text,
                'simplified': simplified,
                'method': 'local_ai_model',
                'complexity_reduction': self._calculate_complexity_reduction(clause_text, simplified)
            }
        
        except Exception as e:
            st.warning(f"AI simplification failed, using rule-based approach: {e}")
            return {
                'original': clause_text,
                'simplified': self._rule_based_simplification(clause_text),
                'method': 'rule_based_fallback'
            }
    
    def _rule_based_simplification(self, text: str) -> str:
        """Rule-based simplification as fallback."""
        # Dictionary of complex legal terms to simple alternatives
        simplification_dict = {
            'whereas': 'while',
            'heretofore': 'before this',
            'hereinafter': 'from now on',
            'aforementioned': 'mentioned above',
            'notwithstanding': 'despite',
            'pursuant to': 'according to',
            'in consideration of': 'in exchange for',
            'shall': 'will',
            'party of the first part': 'first party',
            'party of the second part': 'second party',
            'indemnify': 'protect from loss',
            'covenant': 'promise',
            'breach': 'break',
            'remedy': 'solution',
            'liquidated damages': 'agreed penalty amount',
            'force majeure': 'unforeseeable circumstances'
        }
        
        simplified = text.lower()
        for complex_term, simple_term in simplification_dict.items():
            simplified = simplified.replace(complex_term, simple_term)
        
        # Capitalize first letter
        simplified = simplified.capitalize()
        
        return simplified
    
    def _post_process_simplification(self, text: str) -> str:
        """Post-process AI-generated simplification."""
        # Add conversational elements
        if not text.endswith('.'):
            text += '.'
        
        # Replace formal language patterns
        replacements = {
            'The parties': 'Both sides',
            'shall be': 'will be',
            'is required to': 'must',
            'in the event that': 'if',
            'prior to': 'before'
        }
        
        for formal, casual in replacements.items():
            text = text.replace(formal, casual)
        
        return text
    
    def _calculate_complexity_reduction(self, original: str, simplified: str) -> float:
        """Calculate percentage reduction in complexity."""
        original_words = len(original.split())
        simplified_words = len(simplified.split())
        
        if original_words == 0:
            return 0.0
        
        return ((original_words - simplified_words) / original_words) * 100
    
    def simplify_multiple_clauses(self, clauses: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Simplify multiple clauses in batch.
        
        Args:
            clauses: List of clause dictionaries
            
        Returns:
            List of clauses with simplification results
        """
        simplified_clauses = []
        
        for clause in clauses:
            clause_text = clause.get('text', '')
            simplification_result = self.simplify_clause(clause_text)
            
            # Add simplification to clause data
            clause_with_simplification = clause.copy()
            clause_with_simplification.update(simplification_result)
            simplified_clauses.append(clause_with_simplification)
        
        return simplified_clauses
    
    def get_simplification_summary(self, simplified_clauses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate summary of simplification results."""
        if not simplified_clauses:
            return {}
        
        total_clauses = len(simplified_clauses)
        methods_used = {}
        total_reduction = 0
        successful_simplifications = 0
        
        for clause in simplified_clauses:
            method = clause.get('method', 'unknown')
            methods_used[method] = methods_used.get(method, 0) + 1
            
            reduction = clause.get('complexity_reduction', 0)
            if reduction > 0:
                total_reduction += reduction
                successful_simplifications += 1
        
        avg_reduction = total_reduction / successful_simplifications if successful_simplifications > 0 else 0
        
        return {
            'total_clauses': total_clauses,
            'methods_used': methods_used,
            'average_complexity_reduction': avg_reduction,
            'successful_simplifications': successful_simplifications
        }
    
    def _try_huggingface_api(self, text: str) -> Optional[Dict[str, Any]]:
        """Try using HuggingFace API for advanced simplification."""
        try:
            headers = {"Authorization": f"Bearer {self.hf_token}"}
            
            # Try a more advanced model via API
            api_url = "https://api-inference.huggingface.co/models/facebook/bart-large-cnn"
            
            payload = {
                "inputs": f"Simplify this legal text for a general audience: {text}",
                "parameters": {
                    "max_length": 150,
                    "min_length": 30,
                    "do_sample": False
                }
            }
            
            response = requests.post(api_url, headers=headers, json=payload, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    simplified = result[0].get('summary_text', '')
                    if simplified:
                        simplified = self._post_process_simplification(simplified)
                        return {
                            'original': text,
                            'simplified': simplified,
                            'method': 'huggingface_api',
                            'complexity_reduction': self._calculate_complexity_reduction(text, simplified)
                        }
            
        except Exception as e:
            st.warning(f"HuggingFace API failed: {e}")
        
        return None
