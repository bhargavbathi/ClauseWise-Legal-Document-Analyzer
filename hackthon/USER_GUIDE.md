# ClauseWise User Guide

## Getting Started

1. **Launch the Application**
   ```bash
   streamlit run app.py
   ```

2. **Upload a Document**
   - Click "Choose a legal document"
   - Select PDF, DOCX, or TXT files
   - Maximum file size: 10MB

3. **Select Analysis Options**
   - **Clause Extraction**: Break document into individual clauses
   - **Simplification**: Convert complex legal language to plain English
   - **Entity Recognition**: Extract parties, dates, amounts, obligations
   - **Document Classification**: Identify contract type

4. **Click "Analyze Document"**

## Features Overview

### 📋 Document Classification
Automatically identifies document types:
- Non-Disclosure Agreement (NDA)
- Employment Contract
- Service Agreement
- Lease Agreement
- Purchase Agreement
- Partnership Agreement
- License Agreement
- Loan Agreement
- Merger Agreement
- Consulting Agreement

### 📝 Clause Analysis
- Extracts individual clauses from documents
- Classifies clause types (Confidentiality, Payment, Termination, etc.)
- Assesses complexity levels (High, Medium, Low)
- Provides word count and statistics

### 💡 Clause Simplification
- Converts complex legal language to layman terms
- Uses AI models for intelligent simplification
- Falls back to rule-based simplification
- Shows complexity reduction percentage

### 🏷️ Entity Recognition
Extracts key information:
- **Parties**: Companies and individuals involved
- **Dates**: Contract dates, deadlines, terms
- **Monetary Values**: Payments, fees, penalties
- **Obligations**: What each party must do
- **Rights**: What each party is entitled to
- **Legal References**: Sections, articles, clauses

## Interface Guide

### Sidebar Controls
- **Analysis Options**: Select which analyses to perform
- **Complexity Filter**: Filter clauses by complexity level
- **Max Clauses Display**: Limit number of clauses shown

### Main Tabs

#### 📋 Classification Tab
- Document type with confidence score
- Contract elements present/missing
- Document characteristics (formality, word count)

#### 📝 Clauses Tab
- Summary metrics and charts
- Individual clause breakdown
- Clause type distribution

#### 💡 Simplification Tab
- Original vs simplified clause comparison
- Complexity reduction metrics
- Simplification method used

#### 🏷️ Entities Tab
- Key parties identification
- Extracted entities by category
- Obligations and rights breakdown

## Tips for Best Results

### Document Quality
- Use clear, readable documents
- Avoid heavily formatted or image-based PDFs
- Ensure text is selectable in PDFs

### Analysis Selection
- Start with "Clause Extraction" and "Document Classification"
- Add "Simplification" for complex documents
- Use "Entity Recognition" for detailed analysis

### Performance Optimization
- Process smaller documents first
- Limit clause display for large documents
- Use complexity filters to focus on specific clauses

## Common Use Cases

### 1. Contract Review
- Upload contract → Select all analyses
- Review classification accuracy
- Focus on high-complexity clauses
- Check extracted obligations and rights

### 2. Legal Education
- Upload sample contracts
- Use simplification to understand complex clauses
- Study clause types and structures
- Learn legal terminology

### 3. Due Diligence
- Batch process multiple contracts
- Extract key parties and monetary values
- Identify missing contract elements
- Compare obligation distributions

### 4. Document Preparation
- Analyze existing contracts as templates
- Identify standard clause types
- Check for completeness
- Assess complexity levels

## Limitations

- **Language**: Currently supports English only
- **Document Types**: Optimized for common legal contracts
- **Accuracy**: AI analysis may not be 100% accurate
- **Legal Advice**: Tool is for analysis only, not legal advice

## Troubleshooting

### Upload Issues
- Check file format (PDF, DOCX, TXT only)
- Verify file size (under 10MB)
- Ensure file is not corrupted

### Analysis Errors
- Try with smaller document sections
- Check internet connection for AI models
- Restart application if memory issues occur

### Performance Issues
- Reduce max clauses display
- Use complexity filters
- Close other applications to free memory

## Support

For technical issues or feature requests, please refer to:
- README.md for project overview
- INSTALLATION.md for setup issues
- Check console output for error messages
