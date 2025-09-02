"""
Configuration settings for ClauseWise application.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# IBM Watson Configuration
IBM_WATSON_API_KEY = os.getenv('IBM_WATSON_API_KEY')
IBM_WATSON_URL = os.getenv('IBM_WATSON_URL')

# HuggingFace Configuration
HUGGINGFACE_API_TOKEN = os.getenv('HUGGINGFACE_API_TOKEN')

# Application Settings
MAX_FILE_SIZE_MB = 10
SUPPORTED_FORMATS = ['.pdf', '.docx', '.txt']
MAX_CLAUSES_DISPLAY = 50

# Model Settings
DEFAULT_SIMPLIFICATION_MODEL = "facebook/bart-large-cnn"
SPACY_MODEL = "en_core_web_sm"

# UI Settings
PAGE_TITLE = "ClauseWise - Legal Document Analyzer"
PAGE_ICON = "⚖️"
