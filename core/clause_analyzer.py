"""
Core clause analysis functionality for legal document processing.
"""
import re
from typing import List, Dict, Any, Tuple
import nltk
from nltk.tokenize import sent_tokenize
import streamlit as st


class ClauseAnalyzer:
    """Handles clause extraction, segmentation, and analysis."""
    
    def __init__(self):
        self.nlp = None
        self.clause_patterns = [
            r'\b(?:WHEREAS|NOW THEREFORE|PROVIDED THAT|IN CONSIDERATION OF)\b',
            r'\b(?:Section|Article|Clause)\s+\d+',
            r'\b(?:The parties agree|It is agreed|The undersigned)\b',
            r'\b(?:Notwithstanding|Subject to|In the event)\b'
        ]
        self._load_models()
    
    def _load_models(self):
        """Load required NLP models."""
        self.nlp = None  # Disable spaCy for now
        
        try:
            nltk.download('punkt', quiet=True)
        except:
            pass
    
    def extract_clauses(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract individual clauses from legal document text.
        
        Args:
            text: Raw document text
            
        Returns:
            List of dictionaries containing clause information
        """
        clauses = []
        
        # Split text into sentences
        sentences = sent_tokenize(text)
        
        # Group sentences into clauses based on legal patterns
        current_clause = []
        clause_id = 1
        
        for sentence in sentences:
            # Check if sentence starts a new clause
            if self._is_clause_start(sentence) and current_clause:
                # Save current clause
                clause_text = ' '.join(current_clause)
                clauses.append({
                    'id': clause_id,
                    'text': clause_text,
                    'type': self._classify_clause_type(clause_text),
                    'complexity': self._assess_complexity(clause_text),
                    'word_count': len(clause_text.split())
                })
                clause_id += 1
                current_clause = [sentence]
            else:
                current_clause.append(sentence)
        
        # Add final clause
        if current_clause:
            clause_text = ' '.join(current_clause)
            clauses.append({
                'id': clause_id,
                'text': clause_text,
                'type': self._classify_clause_type(clause_text),
                'complexity': self._assess_complexity(clause_text),
                'word_count': len(clause_text.split())
            })
        
        return clauses
    
    def _is_clause_start(self, sentence: str) -> bool:
        """Check if sentence likely starts a new clause."""
        for pattern in self.clause_patterns:
            if re.search(pattern, sentence, re.IGNORECASE):
                return True
        
        # Check for numbered sections
        if re.match(r'^\d+\.', sentence.strip()):
            return True
        
        return False
    
    def _classify_clause_type(self, clause_text: str) -> str:
        """Classify the type of legal clause."""
        clause_lower = clause_text.lower()
        
        if any(term in clause_lower for term in ['confidential', 'non-disclosure', 'proprietary']):
            return 'Confidentiality'
        elif any(term in clause_lower for term in ['payment', 'compensation', 'fee', 'salary']):
            return 'Payment'
        elif any(term in clause_lower for term in ['termination', 'terminate', 'end']):
            return 'Termination'
        elif any(term in clause_lower for term in ['liability', 'damages', 'responsible']):
            return 'Liability'
        elif any(term in clause_lower for term in ['intellectual property', 'copyright', 'patent']):
            return 'Intellectual Property'
        elif any(term in clause_lower for term in ['dispute', 'arbitration', 'court']):
            return 'Dispute Resolution'
        else:
            return 'General'
    
    def _assess_complexity(self, text: str) -> str:
        """Assess the complexity level of a clause."""
        words = text.split()
        avg_word_length = sum(len(word) for word in words) / len(words) if words else 0
        sentence_count = len(sent_tokenize(text))
        avg_sentence_length = len(words) / sentence_count if sentence_count > 0 else 0
        
        # Simple heuristic for complexity
        if avg_word_length > 6 and avg_sentence_length > 25:
            return 'High'
        elif avg_word_length > 5 and avg_sentence_length > 15:
            return 'Medium'
        else:
            return 'Low'
    
    def extract_key_terms(self, text: str) -> List[str]:
        """Extract key legal terms and entities from text."""
        if not self.nlp:
            return []
        
        doc = self.nlp(text)
        key_terms = []
        
        # Extract named entities
        for ent in doc.ents:
            if ent.label_ in ['PERSON', 'ORG', 'MONEY', 'DATE', 'GPE']:
                key_terms.append(f"{ent.text} ({ent.label_})")
        
        # Extract legal-specific terms
        legal_terms = [
            'agreement', 'contract', 'party', 'obligation', 'right', 'duty',
            'breach', 'remedy', 'damages', 'liability', 'indemnify',
            'confidential', 'proprietary', 'intellectual property'
        ]
        
        for token in doc:
            if token.lemma_.lower() in legal_terms and token.text not in key_terms:
                key_terms.append(token.text)
        
        return list(set(key_terms))
    
    def get_clause_summary(self, clauses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate summary statistics for extracted clauses."""
        if not clauses:
            return {}
        
        total_clauses = len(clauses)
        clause_types = {}
        complexity_distribution = {'High': 0, 'Medium': 0, 'Low': 0}
        total_words = 0
        
        for clause in clauses:
            clause_type = clause.get('type', 'General')
            clause_types[clause_type] = clause_types.get(clause_type, 0) + 1
            
            complexity = clause.get('complexity', 'Low')
            complexity_distribution[complexity] += 1
            
            total_words += clause.get('word_count', 0)
        
        return {
            'total_clauses': total_clauses,
            'clause_types': clause_types,
            'complexity_distribution': complexity_distribution,
            'total_words': total_words,
            'avg_words_per_clause': total_words / total_clauses if total_clauses > 0 else 0
        }
