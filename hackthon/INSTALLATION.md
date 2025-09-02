# ClauseWise Installation Guide

## Prerequisites

- Python 3.8 or higher
- pip package manager
- Internet connection for downloading models

## Quick Setup

1. **Clone or download the project files**

2. **Run the automated setup:**
```bash
python setup.py
```

This will:
- Install all required Python packages
- Download the spaCy English model
- Create a `.env` file from the template

## Manual Setup (Alternative)

If the automated setup fails, follow these steps:

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Download spaCy Model
```bash
python -m spacy download en_core_web_sm
```

### 3. Configure Environment
Copy `.env.example` to `.env` and add your API credentials:
```bash
cp .env.example .env
```

Edit `.env` file:
```
IBM_WATSON_API_KEY=your_watson_api_key_here
IBM_WATSON_URL=your_watson_service_url_here
HUGGINGFACE_API_TOKEN=your_hf_token_here  # Optional
```

## Running the Application

```bash
streamlit run app.py
```

The application will open in your default web browser at `http://localhost:8501`

## Troubleshooting

### Common Issues

1. **spaCy model not found**
   ```bash
   python -m spacy download en_core_web_sm
   ```

2. **PyTorch installation issues**
   - For CPU-only: `pip install torch --index-url https://download.pytorch.org/whl/cpu`
   - For GPU: Visit [PyTorch website](https://pytorch.org/) for specific instructions

3. **Memory issues with large documents**
   - Reduce `max_clauses_display` in the sidebar
   - Process smaller document sections

4. **API rate limits**
   - Add delays between API calls
   - Use local models when possible

### System Requirements

- **RAM:** Minimum 4GB, recommended 8GB+
- **Storage:** 2GB free space for models
- **OS:** Windows 10+, macOS 10.14+, or Linux

## Optional Enhancements

### IBM Watson Setup
1. Create an IBM Cloud account
2. Create a Watson Natural Language Understanding service
3. Copy API key and URL to `.env` file

### HuggingFace Setup
1. Create a HuggingFace account
2. Generate an API token
3. Add token to `.env` file for advanced models
