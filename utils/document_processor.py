"""
Document processing utilities for handling PDF, DOCX, and TXT files.
"""
import os
import io
from typing import Optional, Dict, Any
import PyPDF2
from docx import Document
import streamlit as st


class DocumentProcessor:
    """Handles document upload and text extraction from various formats."""
    
    def __init__(self):
        self.supported_formats = ['.pdf', '.docx', '.txt']
    
    def extract_text_from_file(self, uploaded_file) -> Optional[str]:
        """
        Extract text from uploaded file based on its format.
        
        Args:
            uploaded_file: Streamlit uploaded file object
            
        Returns:
            Extracted text as string or None if extraction fails
        """
        try:
            file_extension = os.path.splitext(uploaded_file.name)[1].lower()
            
            if file_extension == '.pdf':
                return self._extract_from_pdf(uploaded_file)
            elif file_extension == '.docx':
                return self._extract_from_docx(uploaded_file)
            elif file_extension == '.txt':
                return self._extract_from_txt(uploaded_file)
            else:
                st.error(f"Unsupported file format: {file_extension}")
                return None
                
        except Exception as e:
            st.error(f"Error processing file: {str(e)}")
            return None
    
    def _extract_from_pdf(self, uploaded_file) -> str:
        """Extract text from PDF file."""
        text = ""
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(uploaded_file.read()))
        
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        
        return text.strip()
    
    def _extract_from_docx(self, uploaded_file) -> str:
        """Extract text from DOCX file."""
        doc = Document(io.BytesIO(uploaded_file.read()))
        text = ""
        
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        
        return text.strip()
    
    def _extract_from_txt(self, uploaded_file) -> str:
        """Extract text from TXT file."""
        return uploaded_file.read().decode('utf-8')
    
    def get_document_metadata(self, uploaded_file) -> Dict[str, Any]:
        """
        Extract metadata from uploaded document.
        
        Args:
            uploaded_file: Streamlit uploaded file object
            
        Returns:
            Dictionary containing document metadata
        """
        return {
            'filename': uploaded_file.name,
            'size': uploaded_file.size,
            'type': uploaded_file.type,
            'extension': os.path.splitext(uploaded_file.name)[1].lower()
        }
