# ClauseWise: Legal Document Analyzer

ClauseWise is an AI-powered legal document analyzer that simplifies, decodes, and classifies complex legal texts using IBM Watson and Granite models.

## Features

- **Clause Simplification**: Converts complex legal language into layman-friendly terms
- **Named Entity Recognition**: Extracts parties, dates, obligations, and monetary values
- **Clause Extraction**: Segments individual clauses for focused analysis
- **Document Classification**: Identifies document types (NDA, lease, employment, etc.)
- **Multi-Format Support**: Handles PDF, DOCX, and TXT files
- **Interactive UI**: User-friendly Streamlit interface

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

2. Create `.env` file with your IBM Watson credentials:
```
IBM_WATSON_API_KEY=your_api_key_here
IBM_WATSON_URL=your_service_url_here
```

3. Run the application:
```bash
streamlit run app.py
```

## Technologies

- Python
- IBM Watson
- Granite Models
- Streamlit
- HuggingFace Transformers
- spaCy
