"""
Named Entity Recognition for legal documents using spaCy and custom patterns.
"""
import re
from typing import List, Dict, Any, Set
from datetime import datetime
import streamlit as st


class LegalNERExtractor:
    """Extracts legal entities from documents using NLP techniques."""
    
    def __init__(self):
        self.nlp = None
        self.legal_patterns = self._create_legal_patterns()
        self._load_models()
    
    def _load_models(self):
        """Load spaCy model for NER."""
        self.nlp = None  # Disable spaCy for now
    
    def _create_legal_patterns(self) -> Dict[str, List[str]]:
        """Create regex patterns for legal entity extraction."""
        return {
            'monetary_values': [
                r'\$[\d,]+(?:\.\d{2})?',
                r'USD\s*[\d,]+(?:\.\d{2})?',
                r'(?:dollars?|USD)\s*[\d,]+(?:\.\d{2})?'
            ],
            'dates': [
                r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
                r'\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}\b',
                r'\b\d{1,2}(?:st|nd|rd|th)?\s+(?:day\s+of\s+)?(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}\b'
            ],
            'legal_references': [
                r'Section\s+\d+(?:\.\d+)*',
                r'Article\s+[IVX]+|\bArticle\s+\d+',
                r'Clause\s+\d+(?:\.\d+)*',
                r'Paragraph\s+\d+(?:\.\d+)*'
            ],
            'obligations': [
                r'\b(?:shall|must|will|agrees?\s+to|undertakes?\s+to|is\s+required\s+to|is\s+obligated\s+to)\b[^.]*',
                r'\b(?:covenant|promise|warrant|represent)\b[^.]*'
            ],
            'termination_clauses': [
                r'\b(?:terminate|termination|end|expir[ey]|dissolution)\b[^.]*',
                r'\b(?:upon\s+notice|with\s+notice|without\s+cause)\b[^.]*'
            ]
        }
    
    def extract_entities(self, text: str) -> Dict[str, List[Dict[str, Any]]]:
        """
        Extract all types of legal entities from text.
        
        Args:
            text: Document text to analyze
            
        Returns:
            Dictionary containing categorized entities
        """
        entities = {
            'parties': [],
            'dates': [],
            'monetary_values': [],
            'obligations': [],
            'legal_references': [],
            'locations': [],
            'organizations': [],
            'termination_clauses': []
        }
        
        # Use spaCy for standard NER
        if self.nlp:
            entities.update(self._extract_spacy_entities(text))
        
        # Use regex patterns for legal-specific entities
        entities.update(self._extract_pattern_entities(text))
        
        return entities
    
    def _extract_spacy_entities(self, text: str) -> Dict[str, List[Dict[str, Any]]]:
        """Extract entities using spaCy NER."""
        doc = self.nlp(text)
        entities = {
            'parties': [],
            'dates': [],
            'monetary_values': [],
            'locations': [],
            'organizations': []
        }
        
        for ent in doc.ents:
            entity_info = {
                'text': ent.text,
                'start': ent.start_char,
                'end': ent.end_char,
                'confidence': 1.0  # spaCy doesn't provide confidence scores
            }
            
            if ent.label_ == 'PERSON':
                entities['parties'].append(entity_info)
            elif ent.label_ == 'DATE':
                entities['dates'].append(entity_info)
            elif ent.label_ == 'MONEY':
                entities['monetary_values'].append(entity_info)
            elif ent.label_ in ['GPE', 'LOC']:
                entities['locations'].append(entity_info)
            elif ent.label_ == 'ORG':
                entities['organizations'].append(entity_info)
        
        return entities
    
    def _extract_pattern_entities(self, text: str) -> Dict[str, List[Dict[str, Any]]]:
        """Extract entities using regex patterns."""
        pattern_entities = {
            'monetary_values': [],
            'dates': [],
            'legal_references': [],
            'obligations': [],
            'termination_clauses': []
        }
        
        for category, patterns in self.legal_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    entity_info = {
                        'text': match.group(),
                        'start': match.start(),
                        'end': match.end(),
                        'confidence': 0.8  # Lower confidence for regex matches
                    }
                    
                    if category not in pattern_entities:
                        pattern_entities[category] = []
                    pattern_entities[category].append(entity_info)
        
        return pattern_entities
    
    def extract_key_parties(self, text: str) -> List[Dict[str, Any]]:
        """Extract and identify key parties in the legal document."""
        parties = []
        
        # Common party identification patterns
        party_patterns = [
            r'(?:The\s+)?(\w+(?:\s+\w+)*),?\s+(?:a\s+(?:corporation|company|LLC|partnership))',
            r'(?:Party\s+of\s+the\s+(?:first|second)\s+part[,:]?\s*)([A-Z][a-zA-Z\s]+)',
            r'(?:between|by\s+and\s+between)\s+([A-Z][a-zA-Z\s]+)\s+(?:and|,)',
            r'([A-Z][A-Z\s]+(?:INC|LLC|CORP|LTD)\.?)'
        ]
        
        for pattern in party_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                party_name = match.group(1).strip()
                if len(party_name) > 2:  # Filter out very short matches
                    parties.append({
                        'name': party_name,
                        'type': self._classify_party_type(party_name),
                        'position': match.start(),
                        'context': text[max(0, match.start()-50):match.end()+50]
                    })
        
        # Remove duplicates
        unique_parties = []
        seen_names = set()
        for party in parties:
            if party['name'].lower() not in seen_names:
                unique_parties.append(party)
                seen_names.add(party['name'].lower())
        
        return unique_parties
    
    def _classify_party_type(self, party_name: str) -> str:
        """Classify the type of party (individual, corporation, etc.)."""
        name_lower = party_name.lower()
        
        if any(suffix in name_lower for suffix in ['inc', 'corp', 'llc', 'ltd', 'company', 'corporation']):
            return 'Corporation'
        elif any(word in name_lower for word in ['partnership', 'partners']):
            return 'Partnership'
        elif len(party_name.split()) <= 3 and party_name.istitle():
            return 'Individual'
        else:
            return 'Organization'
    
    def extract_obligations_and_rights(self, text: str) -> Dict[str, List[Dict[str, Any]]]:
        """Extract obligations and rights from the document."""
        obligations_rights = {
            'obligations': [],
            'rights': [],
            'prohibitions': []
        }
        
        # Obligation patterns
        obligation_patterns = [
            r'(?:shall|must|will|agrees?\s+to|undertakes?\s+to|is\s+required\s+to|is\s+obligated\s+to)\s+([^.]+)',
            r'(?:covenant|promise|warrant|represent)\s+(?:that\s+)?([^.]+)'
        ]
        
        # Rights patterns
        rights_patterns = [
            r'(?:has\s+the\s+right\s+to|is\s+entitled\s+to|may)\s+([^.]+)',
            r'(?:reserves?\s+the\s+right\s+to)\s+([^.]+)'
        ]
        
        # Prohibition patterns
        prohibition_patterns = [
            r'(?:shall\s+not|must\s+not|may\s+not|is\s+prohibited\s+from)\s+([^.]+)',
            r'(?:agrees?\s+not\s+to)\s+([^.]+)'
        ]
        
        pattern_groups = [
            (obligation_patterns, 'obligations'),
            (rights_patterns, 'rights'),
            (prohibition_patterns, 'prohibitions')
        ]
        
        for patterns, category in pattern_groups:
            for pattern in patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    obligations_rights[category].append({
                        'text': match.group().strip(),
                        'extracted_clause': match.group(1).strip() if len(match.groups()) > 0 else match.group().strip(),
                        'position': match.start(),
                        'context': text[max(0, match.start()-30):match.end()+30]
                    })
        
        return obligations_rights
    
    def get_entity_summary(self, entities: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
        """Generate summary statistics for extracted entities."""
        summary = {
            'total_entities': 0,
            'entity_counts': {},
            'key_findings': []
        }
        
        for category, entity_list in entities.items():
            count = len(entity_list)
            summary['entity_counts'][category] = count
            summary['total_entities'] += count
            
            if count > 0:
                if category == 'parties' and count >= 2:
                    summary['key_findings'].append(f"Multi-party agreement with {count} identified parties")
                elif category == 'monetary_values' and count > 0:
                    summary['key_findings'].append(f"Contains {count} monetary references")
                elif category == 'obligations' and count > 5:
                    summary['key_findings'].append(f"High obligation density with {count} identified obligations")
        
        return summary
