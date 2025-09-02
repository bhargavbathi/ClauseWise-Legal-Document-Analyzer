"""
ClauseWise: Legal Document Analyzer
Main Streamlit application interface.
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import nltk
import ssl

# Download NLTK data for cloud deployment
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context

# Download required NLTK data
@st.cache_resource
def download_nltk_data():
    try:
        nltk.download('punkt', quiet=True)
        nltk.download('punkt_tab', quiet=True)
        nltk.download('stopwords', quiet=True)
        nltk.download('wordnet', quiet=True)
        return True
    except Exception as e:
        st.warning(f"NLTK download issue: {e}")
        return False

# Initialize NLTK data
download_nltk_data()

from utils.document_processor import DocumentProcessor
from core.clause_analyzer import ClauseAnalyzer
from ai.simplifier import ClauseSimplifier
from ai.ner_extractor import NERExtractor
from ai.document_classifier import DocumentClassifier
from ai.watson_analyzer import WatsonAnalyzer
from ai.granite_analyzer import GraniteAnalyzer
import plotly.express as px
import plotly.graph_objects as go
from config import *

def main():
    """Main application function."""
    st.set_page_config(
        page_title="ClauseWise - Legal Document Analyzer",
        page_icon="⚖️",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS for better styling
    st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        color: #1f4e79;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #2c5aa0;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f4e79;
    }
    .clause-card {
        background-color: #ffffff;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #e0e0e0;
        margin-bottom: 1rem;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown('<h1 class="main-header">⚖️ ClauseWise</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; font-size: 1.2rem; color: #666;">AI-Powered Legal Document Analyzer</p>', unsafe_allow_html=True)
    
    # Initialize session state
    if 'document_processed' not in st.session_state:
        st.session_state.document_processed = False
    if 'analysis_results' not in st.session_state:
        st.session_state.analysis_results = {}
    
    # Sidebar
    with st.sidebar:
        st.header("📋 Analysis Options")
        
        analysis_options = st.multiselect(
            "Select Analysis Types:",
            ["Clause Extraction", "Simplification", "Entity Recognition", "Document Classification", "Watson Advanced Analysis", "Granite AI Analysis"],
            default=["Clause Extraction", "Document Classification"]
        )
        
        st.header("⚙️ Settings")
        complexity_threshold = st.selectbox(
            "Complexity Filter:",
            ["All", "High", "Medium", "Low"],
            index=0
        )
        
        max_clauses_display = st.slider(
            "Max Clauses to Display:",
            min_value=5,
            max_value=50,
            value=20
        )
    
    # Main content area
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.header("📄 Document Upload")
        uploaded_file = st.file_uploader(
            "Choose a legal document",
            type=['pdf', 'docx', 'txt'],
            help="Upload PDF, DOCX, or TXT files"
        )
        
        if uploaded_file is not None:
            if st.button("🔍 Analyze Document", type="primary"):
                analyze_document(uploaded_file, analysis_options)
    
    with col2:
        if st.session_state.document_processed:
            display_analysis_results(complexity_threshold, max_clauses_display)
        else:
            st.info("👆 Upload a document to begin analysis")
            
            # Show sample features
            st.markdown("### 🌟 Features")
            features = [
                "**Clause Simplification** - Convert complex legal language to plain English",
                "**Entity Recognition** - Extract parties, dates, amounts, and obligations",
                "**Document Classification** - Identify contract types automatically",
                "**Clause Analysis** - Break down documents into manageable sections"
            ]
            for feature in features:
                st.markdown(f"• {feature}")


def analyze_document(uploaded_file, analysis_options):
    """Analyze the uploaded document with selected options."""
    with st.spinner("🔄 Processing document..."):
        try:
            # Initialize processors
            doc_processor = DocumentProcessor()
            
            # Extract text
            document_text = doc_processor.extract_text_from_file(uploaded_file)
            if not document_text:
                st.error("Failed to extract text from document")
                return
            
            # Store basic info
            st.session_state.analysis_results = {
                'filename': uploaded_file.name,
                'text': document_text,
                'metadata': doc_processor.get_document_metadata(uploaded_file)
            }
            
            # Perform selected analyses
            if "Document Classification" in analysis_options:
                classifier = DocumentClassifier()
                classification = classifier.classify_document(document_text, uploaded_file.name)
                characteristics = classifier.get_document_characteristics(document_text)
                st.session_state.analysis_results['classification'] = classification
                st.session_state.analysis_results['characteristics'] = characteristics
            
            if "Clause Extraction" in analysis_options:
                clause_analyzer = ClauseAnalyzer()
                clauses = clause_analyzer.extract_clauses(document_text)
                clause_summary = clause_analyzer.get_clause_summary(clauses)
                key_terms = clause_analyzer.extract_key_terms(document_text)
                st.session_state.analysis_results['clauses'] = clauses
                st.session_state.analysis_results['clause_summary'] = clause_summary
                st.session_state.analysis_results['key_terms'] = key_terms
            
            if "Simplification" in analysis_options and "Clause Extraction" in analysis_options:
                simplifier = ClauseSimplifier()
                simplified_clauses = simplifier.simplify_multiple_clauses(
                    st.session_state.analysis_results.get('clauses', [])
                )
                simplification_summary = simplifier.get_simplification_summary(simplified_clauses)
                st.session_state.analysis_results['simplified_clauses'] = simplified_clauses
                st.session_state.analysis_results['simplification_summary'] = simplification_summary
            
            if "Entity Recognition" in analysis_options:
                ner_extractor = LegalNERExtractor()
                entities = ner_extractor.extract_entities(document_text)
                key_parties = ner_extractor.extract_key_parties(document_text)
                obligations_rights = ner_extractor.extract_obligations_and_rights(document_text)
                entity_summary = ner_extractor.get_entity_summary(entities)
                st.session_state.analysis_results['entities'] = entities
                st.session_state.analysis_results['key_parties'] = key_parties
                st.session_state.analysis_results['obligations_rights'] = obligations_rights
                st.session_state.analysis_results['entity_summary'] = entity_summary
            
            if "Watson Advanced Analysis" in analysis_options:
                watson_analyzer = WatsonAnalyzer()
                watson_insights = watson_analyzer.get_document_insights(document_text)
                st.session_state.analysis_results['watson_insights'] = watson_insights
            
            if "Granite AI Analysis" in analysis_options:
                granite_analyzer = GraniteAnalyzer()
                granite_insights = granite_analyzer.get_granite_insights(document_text)
                st.session_state.analysis_results['granite_insights'] = granite_insights
            
            st.session_state.document_processed = True
            st.success("✅ Document analysis completed!")
            
        except Exception as e:
            st.error(f"❌ Error during analysis: {str(e)}")


def display_analysis_results(complexity_filter, max_display):
    """Display the analysis results in organized tabs."""
    results = st.session_state.analysis_results
    
    # Document overview
    st.header(f"📊 Analysis Results: {results['filename']}")
    
    # Create tabs for different analysis types
    tab_names = []
    if 'classification' in results:
        tab_names.append("📋 Classification")
    if 'clauses' in results:
        tab_names.append("📝 Clauses")
    if 'simplified_clauses' in results:
        tab_names.append("💡 Simplification")
    if 'entities' in results:
        tab_names.append("🏷️ Entities")
    if 'watson_insights' in results:
        tab_names.append("🧠 Watson Insights")
    if 'granite_insights' in results:
        tab_names.append("🏔️ Granite AI")
    
    if tab_names:
        tabs = st.tabs(tab_names)
        tab_index = 0
        
        # Classification tab
        if 'classification' in results:
            with tabs[tab_index]:
                display_classification_results(results)
            tab_index += 1
        
        # Clauses tab
        if 'clauses' in results:
            with tabs[tab_index]:
                display_clause_results(results, complexity_filter, max_display)
            tab_index += 1
        
        # Simplification tab
        if 'simplified_clauses' in results:
            with tabs[tab_index]:
                display_simplification_results(results, complexity_filter, max_display)
            tab_index += 1
        
        # Entities tab
        if 'entities' in results:
            with tabs[tab_index]:
                display_entity_results(results)
            tab_index += 1
        
        # Watson Insights tab
        if 'watson_insights' in results:
            with tabs[tab_index]:
                display_watson_insights(results)
            tab_index += 1
        
        # Granite AI tab
        if 'granite_insights' in results:
            with tabs[tab_index]:
                display_granite_insights(results)


def display_classification_results(results):
    """Display document classification results."""
    classification = results['classification']
    characteristics = results.get('characteristics', {})
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric(
            "Document Type",
            classification['document_type'],
            f"{classification['confidence']:.1f}% confidence"
        )
        
        st.markdown("**Classification Reasoning:**")
        st.info(classification['reasoning'])
    
    with col2:
        if characteristics:
            st.metric("Word Count", f"{characteristics['word_count']:,}")
            st.metric("Paragraphs", characteristics['paragraph_count'])
            st.metric("Legal Formality", characteristics['legal_formality'])
    
    # Contract elements
    if 'contract_elements' in characteristics:
        st.markdown("### 📋 Contract Elements Present")
        elements_df = pd.DataFrame({
            'Element': characteristics['contract_elements'],
            'Status': ['✅ Present'] * len(characteristics['contract_elements'])
        })
        st.dataframe(elements_df, use_container_width=True)


def display_clause_results(results, complexity_filter, max_display):
    """Display clause analysis results."""
    clauses = results['clauses']
    clause_summary = results.get('clause_summary', {})
    
    # Filter clauses by complexity
    if complexity_filter != "All":
        clauses = [c for c in clauses if c.get('complexity') == complexity_filter]
    
    # Limit display
    clauses = clauses[:max_display]
    
    # Summary metrics
    if clause_summary:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Clauses", clause_summary['total_clauses'])
        with col2:
            st.metric("Avg Words/Clause", f"{clause_summary['avg_words_per_clause']:.0f}")
        with col3:
            st.metric("Total Words", f"{clause_summary['total_words']:,}")
        with col4:
            complexity_dist = clause_summary.get('complexity_distribution', {})
            high_complex = complexity_dist.get('High', 0)
            st.metric("High Complexity", high_complex)
    
    # Clause type distribution chart
    if clause_summary and 'clause_types' in clause_summary:
        fig = px.pie(
            values=list(clause_summary['clause_types'].values()),
            names=list(clause_summary['clause_types'].keys()),
            title="Clause Type Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Individual clauses
    st.markdown("### 📝 Individual Clauses")
    for clause in clauses:
        with st.expander(f"Clause {clause['id']} - {clause['type']} ({clause['complexity']} Complexity)"):
            st.markdown(f"**Word Count:** {clause['word_count']}")
            st.markdown("**Content:**")
            st.write(clause['text'])


def display_simplification_results(results, complexity_filter, max_display):
    """Display clause simplification results."""
    simplified_clauses = results['simplified_clauses']
    simplification_summary = results.get('simplification_summary', {})
    
    # Filter and limit
    if complexity_filter != "All":
        simplified_clauses = [c for c in simplified_clauses if c.get('complexity') == complexity_filter]
    simplified_clauses = simplified_clauses[:max_display]
    
    # Summary metrics
    if simplification_summary:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Clauses Simplified", simplification_summary['successful_simplifications'])
        with col2:
            avg_reduction = simplification_summary.get('average_complexity_reduction', 0)
            st.metric("Avg Complexity Reduction", f"{avg_reduction:.1f}%")
        with col3:
            methods = simplification_summary.get('methods_used', {})
            ai_count = methods.get('ai_model', 0)
            st.metric("AI-Simplified", ai_count)
    
    # Simplified clauses
    st.markdown("### 💡 Simplified Clauses")
    for clause in simplified_clauses:
        if 'simplified' in clause:
            with st.expander(f"Clause {clause['id']} - {clause['type']}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**Original:**")
                    st.write(clause['original'])
                
                with col2:
                    st.markdown("**Simplified:**")
                    st.success(clause['simplified'])
                
                if 'complexity_reduction' in clause:
                    st.metric("Complexity Reduction", f"{clause['complexity_reduction']:.1f}%")


def display_entity_results(results):
    """Display entity recognition results."""
    entities = results['entities']
    key_parties = results.get('key_parties', [])
    obligations_rights = results.get('obligations_rights', {})
    entity_summary = results.get('entity_summary', {})
    
    # Summary metrics
    if entity_summary:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Entities", entity_summary['total_entities'])
        with col2:
            st.metric("Key Parties", len(key_parties))
        with col3:
            obligations_count = len(obligations_rights.get('obligations', []))
            st.metric("Obligations", obligations_count)
    
    # Key parties
    if key_parties:
        st.markdown("### 👥 Key Parties")
        parties_df = pd.DataFrame(key_parties)
        st.dataframe(parties_df[['name', 'type']], use_container_width=True)
    
    # Entity breakdown
    st.markdown("### 🏷️ Extracted Entities")
    entity_tabs = st.tabs(["💰 Monetary", "📅 Dates", "📍 Locations", "🏢 Organizations"])
    
    with entity_tabs[0]:
        if entities.get('monetary_values'):
            for entity in entities['monetary_values'][:10]:
                st.write(f"• {entity['text']}")
    
    with entity_tabs[1]:
        if entities.get('dates'):
            for entity in entities['dates'][:10]:
                st.write(f"• {entity['text']}")
    
    with entity_tabs[2]:
        if entities.get('locations'):
            for entity in entities['locations'][:10]:
                st.write(f"• {entity['text']}")
    
    with entity_tabs[3]:
        if entities.get('organizations'):
            for entity in entities['organizations'][:10]:
                st.write(f"• {entity['text']}")
    
    # Obligations and rights
    if obligations_rights:
        st.markdown("### ⚖️ Obligations & Rights")
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Obligations:**")
            for obligation in obligations_rights.get('obligations', [])[:5]:
                st.write(f"• {obligation['extracted_clause'][:100]}...")
        
        with col2:
            st.markdown("**Rights:**")
            for right in obligations_rights.get('rights', [])[:5]:
                st.write(f"• {right['extracted_clause'][:100]}...")


def display_watson_insights(results):
    """Display Watson advanced analysis insights."""
    watson_insights = results['watson_insights']
    
    if not watson_insights:
        st.info("No Watson insights available. Check your API credentials.")
        return
    
    # Risk Analysis
    if 'risk_analysis' in watson_insights:
        risk_data = watson_insights['risk_analysis']
        st.markdown("### ⚠️ Legal Risk Analysis")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            risk_level = risk_data.get('risk_level', 'Unknown')
            color = {'High': '🔴', 'Medium': '🟡', 'Low': '🟢'}.get(risk_level, '⚪')
            st.metric("Risk Level", f"{color} {risk_level}")
        
        with col2:
            if 'risk_keywords' in risk_data:
                st.metric("Risk Indicators", len(risk_data['risk_keywords']))
        
        with col3:
            if 'sentiment' in risk_data:
                sentiment = risk_data['sentiment']
                if isinstance(sentiment, dict) and 'label' in sentiment:
                    st.metric("Document Sentiment", sentiment['label'].title())
    
    # Sentiment Analysis
    if 'sentiment_analysis' in watson_insights:
        sentiment_data = watson_insights['sentiment_analysis']
        if 'sentiment' in sentiment_data:
            st.markdown("### 😊 Sentiment Analysis")
            sentiment = sentiment_data['sentiment'].get('document', {})
            
            col1, col2 = st.columns(2)
            with col1:
                if 'label' in sentiment:
                    st.metric("Overall Sentiment", sentiment['label'].title())
            with col2:
                if 'score' in sentiment:
                    st.metric("Confidence Score", f"{sentiment['score']:.2f}")
    
    # Advanced Entities
    if 'advanced_entities' in watson_insights:
        entity_data = watson_insights['advanced_entities']
        st.markdown("### 🏷️ Watson Entity Recognition")
        
        if 'entities' in entity_data:
            entities_df = []
            for entity in entity_data['entities'][:10]:
                entities_df.append({
                    'Entity': entity.get('text', ''),
                    'Type': entity.get('type', ''),
                    'Confidence': f"{entity.get('confidence', 0):.2f}",
                    'Sentiment': entity.get('sentiment', {}).get('label', 'Neutral')
                })
            
            if entities_df:
                st.dataframe(pd.DataFrame(entities_df), use_container_width=True)
        
        if 'keywords' in entity_data:
            st.markdown("**Key Concepts:**")
            keywords = entity_data['keywords'][:8]
            for keyword in keywords:
                relevance = keyword.get('relevance', 0)
                st.write(f"• **{keyword.get('text', '')}** (relevance: {relevance:.2f})")
    
    # Concepts
    if 'sentiment_analysis' in watson_insights and 'concepts' in watson_insights['sentiment_analysis']:
        concepts = watson_insights['sentiment_analysis']['concepts']
        if concepts:
            st.markdown("### 💡 Key Concepts")
            for concept in concepts[:5]:
                relevance = concept.get('relevance', 0)
                st.write(f"• **{concept.get('text', '')}** (relevance: {relevance:.2f})")


def display_granite_insights(results):
    """Display IBM Granite AI analysis insights."""
    granite_insights = results['granite_insights']
    
    if not granite_insights:
        st.info("No Granite insights available. Granite model may not be loaded.")
        return
    
    # Document Analysis
    if 'document_analysis' in granite_insights:
        doc_data = granite_insights['document_analysis']
        st.markdown("### 📝 Granite Document Analysis")
        
        if 'granite_analysis' in doc_data:
            st.markdown("**AI Analysis:**")
            st.write(doc_data['granite_analysis'])
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Model Used", doc_data.get('model_used', 'Unknown'))
        with col2:
            status = "✅ Success" if doc_data.get('success') else "❌ Failed"
            st.metric("Analysis Status", status)
    
    # Entity Analysis
    if 'entity_analysis' in granite_insights:
        entity_data = granite_insights['entity_analysis']
        st.markdown("### 🏷️ Granite Entity Extraction")
        
        if 'granite_entities' in entity_data:
            st.markdown("**Extracted Legal Entities:**")
            st.write(entity_data['granite_entities'])
    
    # Risk Analysis
    if 'risk_analysis' in granite_insights:
        risk_data = granite_insights['risk_analysis']
        st.markdown("### ⚠️ Granite Risk Assessment")
        
        col1, col2 = st.columns(2)
        with col1:
            risk_level = risk_data.get('risk_level', 'Unknown')
            color = {'🔴 High': '🔴', '🟡 Medium': '🟡', '🟢 Low': '🟢'}.get(risk_level, '⚪')
            st.metric("Risk Level", f"{color} {risk_level}")
        
        with col2:
            model_used = risk_data.get('model_used', 'Unknown')
            st.metric("Analysis Method", model_used)
        
        if 'risk_assessment' in risk_data:
            st.markdown("**Detailed Risk Assessment:**")
            st.write(risk_data['risk_assessment'])
    
    # Model Performance Info
    st.markdown("### 📊 Granite Model Performance")
    
    performance_data = []
    for analysis_type, data in granite_insights.items():
        if isinstance(data, dict):
            performance_data.append({
                'Analysis Type': analysis_type.replace('_', ' ').title(),
                'Status': '✅ Success' if data.get('success') else '❌ Failed',
                'Model': data.get('model_used', 'Unknown')
            })
    
    if performance_data:
        st.dataframe(pd.DataFrame(performance_data), use_container_width=True)


if __name__ == "__main__":
    main()
