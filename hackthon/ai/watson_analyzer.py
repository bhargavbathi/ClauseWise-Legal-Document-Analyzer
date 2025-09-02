"""
IBM Watson integration for advanced legal document analysis.
"""
import os
from typing import Dict, List, Any, Optional
from ibm_watson import NaturalLanguageUnderstandingV1
from ibm_watson.natural_language_understanding_v1 import Features, EntitiesOptions, KeywordsOptions, SentimentOptions, ConceptsOptions
from ibm_cloud_sdk_core.authenticators import IAMAuthenticator
from dotenv import load_dotenv
import streamlit as st

load_dotenv()


class WatsonAnalyzer:
    """Advanced legal document analysis using IBM Watson."""
    
    def __init__(self):
        self.nlu = None
        self.api_key = os.getenv('IBM_WATSON_API_KEY')
        self.service_url = os.getenv('IBM_WATSON_URL')
        self._initialize_watson()
    
    def _initialize_watson(self):
        """Initialize Watson Natural Language Understanding service."""
        if not self.api_key or not self.service_url:
            st.warning("⚠️ IBM Watson credentials not found. Using local models only.")
            return
        
        if self.api_key == 'your_actual_watson_api_key_here':
            st.info("💡 Add your IBM Watson API credentials to .env file for advanced analysis")
            return
        
        try:
            authenticator = IAMAuthenticator(self.api_key)
            self.nlu = NaturalLanguageUnderstandingV1(
                version='2022-04-07',
                authenticator=authenticator
            )
            self.nlu.set_service_url(self.service_url)
            st.success("✅ IBM Watson connected successfully!")
        except Exception as e:
            st.error(f"❌ Failed to connect to IBM Watson: {str(e)}")
    
    def analyze_document_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyze document sentiment and emotional tone."""
        if not self.nlu:
            return {'error': 'Watson not available'}
        
        try:
            response = self.nlu.analyze(
                text=text[:50000],  # Watson has text length limits
                features=Features(
                    sentiment=SentimentOptions(),
                    concepts=ConceptsOptions(limit=10)
                )
            ).get_result()
            
            return {
                'sentiment': response.get('sentiment', {}),
                'concepts': response.get('concepts', []),
                'watson_available': True
            }
        except Exception as e:
            return {'error': str(e), 'watson_available': False}
    
    def extract_advanced_entities(self, text: str) -> Dict[str, Any]:
        """Extract entities using Watson's advanced NER."""
        if not self.nlu:
            return {'error': 'Watson not available'}
        
        try:
            response = self.nlu.analyze(
                text=text[:50000],
                features=Features(
                    entities=EntitiesOptions(
                        limit=50,
                        mentions=True,
                        sentiment=True
                    ),
                    keywords=KeywordsOptions(
                        limit=20,
                        sentiment=True
                    )
                )
            ).get_result()
            
            return {
                'entities': response.get('entities', []),
                'keywords': response.get('keywords', []),
                'watson_available': True
            }
        except Exception as e:
            return {'error': str(e), 'watson_available': False}
    
    def analyze_legal_risk(self, text: str) -> Dict[str, Any]:
        """Analyze potential legal risks and compliance issues."""
        if not self.nlu:
            return self._fallback_risk_analysis(text)
        
        try:
            # Use Watson to identify key concepts and sentiment
            response = self.nlu.analyze(
                text=text[:50000],
                features=Features(
                    concepts=ConceptsOptions(limit=15),
                    sentiment=SentimentOptions(),
                    keywords=KeywordsOptions(limit=25)
                )
            ).get_result()
            
            # Analyze for legal risk indicators
            risk_keywords = [kw for kw in response.get('keywords', []) 
                           if any(risk_term in kw['text'].lower() 
                                 for risk_term in ['liability', 'penalty', 'breach', 'damages', 'terminate'])]
            
            sentiment = response.get('sentiment', {}).get('document', {})
            risk_level = self._calculate_risk_level(risk_keywords, sentiment)
            
            return {
                'risk_level': risk_level,
                'risk_keywords': risk_keywords,
                'sentiment': sentiment,
                'concepts': response.get('concepts', []),
                'watson_available': True
            }
        except Exception as e:
            return self._fallback_risk_analysis(text)
    
    def _fallback_risk_analysis(self, text: str) -> Dict[str, Any]:
        """Fallback risk analysis without Watson."""
        risk_terms = ['liability', 'penalty', 'breach', 'damages', 'terminate', 'sue', 'court', 'legal action']
        text_lower = text.lower()
        
        risk_count = sum(1 for term in risk_terms if term in text_lower)
        risk_level = 'High' if risk_count > 5 else 'Medium' if risk_count > 2 else 'Low'
        
        return {
            'risk_level': risk_level,
            'risk_count': risk_count,
            'watson_available': False
        }
    
    def _calculate_risk_level(self, risk_keywords: List[Dict], sentiment: Dict) -> str:
        """Calculate overall risk level based on keywords and sentiment."""
        risk_score = len(risk_keywords) * 2
        
        # Factor in sentiment
        if sentiment.get('label') == 'negative':
            risk_score += sentiment.get('score', 0) * 3
        
        if risk_score > 8:
            return 'High'
        elif risk_score > 4:
            return 'Medium'
        else:
            return 'Low'
    
    def get_document_insights(self, text: str) -> Dict[str, Any]:
        """Get comprehensive document insights using Watson."""
        insights = {}
        
        # Get sentiment analysis
        sentiment_result = self.analyze_document_sentiment(text)
        if not sentiment_result.get('error'):
            insights['sentiment_analysis'] = sentiment_result
        
        # Get advanced entities
        entity_result = self.extract_advanced_entities(text)
        if not entity_result.get('error'):
            insights['advanced_entities'] = entity_result
        
        # Get risk analysis
        risk_result = self.analyze_legal_risk(text)
        insights['risk_analysis'] = risk_result
        
        return insights
