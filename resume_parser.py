"""
Resume Parser Module
====================
This module extracts and cleans text from resumes in PDF, DOCX, and TXT formats.
Supports both file paths on disk and Streamlit in-memory uploaded file objects.
"""

import io
import os
import re
from typing import Dict, Any, Union

# PDF parsing
try:
    import PyPDF2
except ImportError:
    import pypdf as PyPDF2

# DOCX parsing
import docx


def extract_text_from_pdf(file_source: Union[str, io.BytesIO, Any]) -> str:
    """
    Extracts plain text from a PDF file using PyPDF2.
    
    Parameters:
        file_source: Path to PDF file or file-like binary stream (e.g., Streamlit UploadedFile)
        
    Returns:
        Clean extracted text string.
    """
    text_content = []
    try:
        # If it's a file path string
        if isinstance(file_source, str):
            with open(file_source, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                for page_idx, page in enumerate(reader.pages):
                    page_text = page.extract_text()
                    if page_text:
                        text_content.append(page_text)
        else:
            # File-like object / Streamlit UploadedFile
            # Reset pointer if seekable
            if hasattr(file_source, "seek"):
                file_source.seek(0)
            reader = PyPDF2.PdfReader(file_source)
            for page_idx, page in enumerate(reader.pages):
                page_text = page.extract_text()
                if page_text:
                    text_content.append(page_text)
                    
    except Exception as e:
        print(f"[Warning] Error reading PDF: {e}")
        return ""
        
    return "\n".join(text_content)


def extract_text_from_docx(file_source: Union[str, io.BytesIO, Any]) -> str:
    """
    Extracts plain text from a DOCX file using python-docx.
    
    Parameters:
        file_source: Path to DOCX file or file-like binary stream
        
    Returns:
        Clean extracted text string.
    """
    text_content = []
    try:
        if hasattr(file_source, "seek"):
            file_source.seek(0)
            
        doc = docx.Document(file_source)
        
        # 1. Extract paragraphs
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_content.append(paragraph.text.strip())
                
        # 2. Extract tables content if any
        for table in doc.tables:
            for row in table.rows:
                row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_text:
                    text_content.append(" | ".join(row_text))
                    
    except Exception as e:
        print(f"[Warning] Error reading DOCX: {e}")
        return ""
        
    return "\n".join(text_content)


def extract_text_from_txt(file_source: Union[str, io.BytesIO, Any]) -> str:
    """
    Extracts text from a plain TXT file handling multiple encodings (UTF-8, Latin-1).
    
    Parameters:
        file_source: Path to TXT file or file-like binary stream
        
    Returns:
        Clean extracted text string.
    """
    try:
        if isinstance(file_source, str):
            for encoding in ("utf-8", "latin-1", "cp1252", "ascii"):
                try:
                    with open(file_source, "r", encoding=encoding) as f:
                        return f.read()
                except UnicodeDecodeError:
                    continue
            return ""
        else:
            if hasattr(file_source, "seek"):
                file_source.seek(0)
            raw_bytes = file_source.read()
            if isinstance(raw_bytes, str):
                return raw_bytes
            for encoding in ("utf-8", "latin-1", "cp1252", "ascii"):
                try:
                    return raw_bytes.decode(encoding)
                except UnicodeDecodeError:
                    continue
            return ""
    except Exception as e:
        print(f"[Warning] Error reading TXT: {e}")
        return ""


def clean_text(raw_text: str) -> str:
    """
    Cleans and normalizes extracted resume/job description text.
    - Removes non-printable / control characters
    - Normalizes multiple spaces and empty lines
    - Standardizes bullet points
    
    Parameters:
        raw_text: Raw string extracted from document
        
    Returns:
        Cleaned text string
    """
    if not raw_text or not isinstance(raw_text, str):
        return ""
        
    # Standardize bullet symbols
    text = re.sub(r"[•●▪◆\t]", " ", raw_text)
    
    # Replace multiple horizontal spaces with single space
    text = re.sub(r"[ \t]+", " ", text)
    
    # Replace 3 or more consecutive newlines with two newlines
    text = re.sub(r"\n\s*\n\s*\n+", "\n\n", text)
    
    return text.strip()


def extract_candidate_name(text: str, filename: str = "") -> str:
    """
    Heuristically extracts candidate name from filename or the first lines of resume text.
    """
    # 1. Attempt to derive from filename first (e.g., "Rahul_Sharma_Resume.pdf" -> "Rahul Sharma")
    if filename:
        base = os.path.splitext(os.path.basename(filename))[0]
        # Remove common resume words
        cleaned_base = re.sub(r"(?i)(_|\b|-)(resume|cv|profile|developer|engineer|updated|final|v\d+)\b", " ", base)
        cleaned_base = re.sub(r"[_\-\+]+", " ", cleaned_base).strip()
        if len(cleaned_base) >= 3 and not cleaned_base.isdigit():
            # Title case
            return cleaned_base.title()
            
    # 2. Derive from first non-empty lines of text
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    for line in lines[:5]:
        # Filter out headers like "RESUME", "CURRICULUM VITAE", contact details
        if re.search(r"(?i)\b(resume|curriculum|vitae|email|phone|address|contact|linkedin|github)\b", line):
            continue
        # Names are typically 2 to 4 words, letters only
        words = line.split()
        if 1 <= len(words) <= 4 and all(re.match(r"^[A-Za-z\.\'\-]+$", w) for w in words):
            if len(line) <= 40:
                return line.title()
                
    return "Candidate"


def parse_resume(file_source: Union[str, io.BytesIO, Any], filename: str = "") -> Dict[str, Any]:
    """
    Master parser function for any supported resume format (PDF, DOCX, TXT).
    
    Parameters:
        file_source: File path (str) or file-like object
        filename: Optional filename to determine extension if file_source is a stream
        
    Returns:
        Dictionary containing:
        - 'filename': str
        - 'candidate_name': str
        - 'raw_text': str
        - 'cleaned_text': str
        - 'char_count': int
        - 'word_count': int
        - 'success': bool
        - 'error': str (if any)
    """
    # Determine filename and extension
    resolved_name = filename
    if not resolved_name:
        if isinstance(file_source, str):
            resolved_name = os.path.basename(file_source)
        elif hasattr(file_source, "name"):
            resolved_name = getattr(file_source, "name", "resume.txt")
        else:
            resolved_name = "resume.txt"
            
    ext = os.path.splitext(resolved_name)[1].lower()
    
    raw_text = ""
    error_msg = ""
    
    try:
        if ext == ".pdf":
            raw_text = extract_text_from_pdf(file_source)
        elif ext in (".docx", ".doc"):
            raw_text = extract_text_from_docx(file_source)
        elif ext in (".txt", ".text", ".md"):
            raw_text = extract_text_from_txt(file_source)
        else:
            # Try plain text fallback
            raw_text = extract_text_from_txt(file_source)
            if not raw_text:
                error_msg = f"Unsupported file format '{ext}'. Please upload PDF, DOCX, or TXT."
                
    except Exception as e:
        error_msg = f"Parsing failed: {str(e)}"
        
    cleaned = clean_text(raw_text)
    
    if not cleaned and not error_msg:
        error_msg = "No readable text content found in document."
        
    name = extract_candidate_name(cleaned, resolved_name) if cleaned else "Unknown Candidate"
    word_count = len(cleaned.split()) if cleaned else 0
    
    return {
        "filename": resolved_name,
        "candidate_name": name,
        "raw_text": raw_text,
        "cleaned_text": cleaned,
        "char_count": len(cleaned),
        "word_count": word_count,
        "success": bool(cleaned and not error_msg),
        "error": error_msg
    }
