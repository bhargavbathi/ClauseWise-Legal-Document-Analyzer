"""
Document type classification for legal documents.
"""
import re
from typing import Dict, List, Any, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
import numpy as np
import streamlit as st


class DocumentClassifier:
    """Classifies legal documents into predefined categories."""
    
    def __init__(self):
        self.document_types = {
            'NDA': ['non-disclosure', 'confidentiality', 'proprietary', 'trade secret'],
            'Employment Contract': ['employment', 'employee', 'salary', 'job', 'position', 'work'],
            'Service Agreement': ['service', 'provider', 'client', 'deliverable', 'scope of work'],
            'Lease Agreement': ['lease', 'rent', 'tenant', 'landlord', 'property', 'premises'],
            'Purchase Agreement': ['purchase', 'buy', 'sell', 'goods', 'product', 'delivery'],
            'Partnership Agreement': ['partnership', 'partner', 'joint venture', 'collaboration'],
            'License Agreement': ['license', 'intellectual property', 'copyright', 'patent', 'trademark'],
            'Loan Agreement': ['loan', 'borrow', 'lender', 'interest', 'repayment', 'credit'],
            'Merger Agreement': ['merger', 'acquisition', 'consolidation', 'combine', 'entity'],
            'Consulting Agreement': ['consultant', 'consulting', 'advisory', 'expertise', 'professional services']
        }
        
        self.keyword_weights = {
            'title_weight': 3.0,
            'first_paragraph_weight': 2.0,
            'general_weight': 1.0
        }
    
    def classify_document(self, text: str, title: str = "") -> Dict[str, Any]:
        """
        Classify a legal document into predefined categories.
        
        Args:
            text: Document content
            title: Document title or filename
            
        Returns:
            Dictionary containing classification results
        """
        # Prepare text sections with different weights
        text_lower = text.lower()
        title_lower = title.lower()
        first_paragraph = self._extract_first_paragraph(text_lower)
        
        # Calculate scores for each document type
        type_scores = {}
        
        for doc_type, keywords in self.document_types.items():
            score = 0
            matched_keywords = []
            
            # Score based on title
            for keyword in keywords:
                if keyword in title_lower:
                    score += self.keyword_weights['title_weight']
                    matched_keywords.append(f"title: {keyword}")
            
            # Score based on first paragraph
            for keyword in keywords:
                if keyword in first_paragraph:
                    score += self.keyword_weights['first_paragraph_weight']
                    matched_keywords.append(f"opening: {keyword}")
            
            # Score based on general content
            for keyword in keywords:
                count = text_lower.count(keyword)
                score += count * self.keyword_weights['general_weight']
                if count > 0:
                    matched_keywords.append(f"content: {keyword} ({count}x)")
            
            type_scores[doc_type] = {
                'score': score,
                'matched_keywords': matched_keywords
            }
        
        # Find the best match
        best_type = max(type_scores.keys(), key=lambda k: type_scores[k]['score'])
        best_score = type_scores[best_type]['score']
        
        # Calculate confidence based on score distribution
        total_score = sum(data['score'] for data in type_scores.values())
        confidence = (best_score / total_score * 100) if total_score > 0 else 0
        
        # If confidence is too low, classify as "General Legal Document"
        if confidence < 30 or best_score < 2:
            return {
                'document_type': 'General Legal Document',
                'confidence': max(confidence, 10),
                'all_scores': type_scores,
                'reasoning': 'No strong indicators for specific document type'
            }
        
        return {
            'document_type': best_type,
            'confidence': min(confidence, 95),  # Cap confidence at 95%
            'all_scores': type_scores,
            'reasoning': f"Matched keywords: {', '.join(type_scores[best_type]['matched_keywords'][:3])}"
        }
    
    def _extract_first_paragraph(self, text: str) -> str:
        """Extract the first paragraph for weighted analysis."""
        paragraphs = text.split('\n\n')
        return paragraphs[0] if paragraphs else text[:500]
    
    def get_document_characteristics(self, text: str) -> Dict[str, Any]:
        """
        Analyze document characteristics beyond classification.
        
        Args:
            text: Document content
            
        Returns:
            Dictionary containing document characteristics
        """
        characteristics = {
            'length': len(text),
            'word_count': len(text.split()),
            'paragraph_count': len([p for p in text.split('\n\n') if p.strip()]),
            'complexity_indicators': [],
            'legal_formality': self._assess_legal_formality(text),
            'contract_elements': self._identify_contract_elements(text)
        }
        
        # Assess complexity
        avg_sentence_length = characteristics['word_count'] / max(text.count('.'), 1)
        if avg_sentence_length > 25:
            characteristics['complexity_indicators'].append('Long sentences')
        
        if len([w for w in text.split() if len(w) > 8]) / characteristics['word_count'] > 0.15:
            characteristics['complexity_indicators'].append('Complex vocabulary')
        
        if text.count('(') > 10:
            characteristics['complexity_indicators'].append('Many parenthetical clauses')
        
        return characteristics
    
    def _assess_legal_formality(self, text: str) -> str:
        """Assess the formality level of the legal document."""
        formal_indicators = [
            'whereas', 'heretofore', 'hereinafter', 'aforementioned',
            'notwithstanding', 'pursuant to', 'in consideration of',
            'party of the first part', 'party of the second part'
        ]
        
        text_lower = text.lower()
        formal_count = sum(1 for indicator in formal_indicators if indicator in text_lower)
        
        if formal_count >= 5:
            return 'Highly Formal'
        elif formal_count >= 2:
            return 'Moderately Formal'
        else:
            return 'Less Formal'
    
    def _identify_contract_elements(self, text: str) -> List[str]:
        """Identify standard contract elements present in the document."""
        elements = []
        text_lower = text.lower()
        
        element_patterns = {
            'Parties': ['party', 'parties', 'between'],
            'Consideration': ['consideration', 'payment', 'compensation'],
            'Terms and Conditions': ['terms', 'conditions', 'obligations'],
            'Termination': ['terminate', 'termination', 'end', 'expiry'],
            'Governing Law': ['governing law', 'jurisdiction', 'court'],
            'Signatures': ['signature', 'signed', 'executed'],
            'Effective Date': ['effective date', 'commencement', 'start date'],
            'Confidentiality': ['confidential', 'non-disclosure', 'proprietary'],
            'Liability': ['liability', 'damages', 'responsible'],
            'Force Majeure': ['force majeure', 'act of god', 'unforeseeable']
        }
        
        for element, keywords in element_patterns.items():
            if any(keyword in text_lower for keyword in keywords):
                elements.append(element)
        
        return elements
    
    def suggest_missing_elements(self, text: str, document_type: str) -> List[str]:
        """Suggest potentially missing contract elements based on document type."""
        present_elements = set(self._identify_contract_elements(text))
        
        # Standard elements for different document types
        required_elements = {
            'NDA': ['Parties', 'Confidentiality', 'Terms and Conditions', 'Termination', 'Signatures'],
            'Employment Contract': ['Parties', 'Consideration', 'Terms and Conditions', 'Termination', 'Signatures'],
            'Service Agreement': ['Parties', 'Consideration', 'Terms and Conditions', 'Liability', 'Signatures'],
            'Lease Agreement': ['Parties', 'Consideration', 'Terms and Conditions', 'Termination', 'Signatures'],
            'License Agreement': ['Parties', 'Consideration', 'Terms and Conditions', 'Liability', 'Signatures']
        }
        
        expected = set(required_elements.get(document_type, []))
        missing = expected - present_elements
        
        return list(missing)
