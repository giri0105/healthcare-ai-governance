"""
File Processing Service
Handles file upload, text extraction, and intelligent policy parsing
"""

import io
import os
from typing import Dict, Any, Optional
from PyPDF2 import PdfReader
from docx import Document
import re


class FileProcessorService:
    """Service for processing uploaded policy documents"""
    
    # Maximum file size: 10MB
    MAX_FILE_SIZE = 10 * 1024 * 1024
    
    # Supported file types
    SUPPORTED_TYPES = {
        "application/pdf": ".pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
        "text/plain": ".txt",
        "application/msword": ".doc"
    }
    
    def __init__(self):
        self.allowed_extensions = ['.pdf', '.docx', '.txt', '.doc']
    
    def validate_file(self, filename: str, content_type: str, file_size: int) -> tuple[bool, Optional[str]]:
        """
        Validate uploaded file
        Returns: (is_valid, error_message)
        """
        # Check file size
        if file_size > self.MAX_FILE_SIZE:
            return False, f"File size exceeds maximum limit of {self.MAX_FILE_SIZE / (1024*1024)}MB"
        
        # Check file extension
        ext = os.path.splitext(filename)[1].lower()
        if ext not in self.allowed_extensions:
            return False, f"File type not supported. Allowed: {', '.join(self.allowed_extensions)}"
        
        # Check content type
        if content_type not in self.SUPPORTED_TYPES:
            # Be lenient with content type if extension is valid
            if ext not in self.allowed_extensions:
                return False, f"Invalid content type: {content_type}"
        
        return True, None
    
    async def extract_text(self, file_content: bytes, filename: str) -> str:
        """
        Extract text from uploaded file based on file type
        """
        ext = os.path.splitext(filename)[1].lower()
        
        try:
            if ext == '.pdf':
                return await self._extract_from_pdf(file_content)
            elif ext in ['.docx', '.doc']:
                return await self._extract_from_docx(file_content)
            elif ext == '.txt':
                return file_content.decode('utf-8', errors='ignore')
            else:
                raise ValueError(f"Unsupported file type: {ext}")
        except Exception as e:
            raise Exception(f"Failed to extract text from {filename}: {str(e)}")
    
    async def _extract_from_pdf(self, file_content: bytes) -> str:
        """Extract text from PDF file"""
        text_content = []
        pdf_file = io.BytesIO(file_content)
        reader = PdfReader(pdf_file)
        
        for page in reader.pages:
            text = page.extract_text()
            if text:
                text_content.append(text)
        
        return "\n\n".join(text_content)
    
    async def _extract_from_docx(self, file_content: bytes) -> str:
        """Extract text from DOCX file"""
        docx_file = io.BytesIO(file_content)
        doc = Document(docx_file)
        
        text_content = []
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_content.append(paragraph.text)
        
        # Also extract text from tables
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    text_content.append(row_text)
        
        return "\n\n".join(text_content)
    
    def parse_policy_content(self, text: str) -> Dict[str, Any]:
        """
        Intelligently parse policy document to extract structured information
        Uses pattern matching and NLP-like techniques
        """
        parsed_data = {
            "requirements": [],
            "rules": [],
            "restrictions": [],
            "enforcement_level": "advisory",
            "domain": "healthcare",
            "key_sections": {}
        }
        
        # Convert to lines for processing
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        
        # Pattern matching for requirements
        requirement_patterns = [
            r'(?:requirement|required|must|shall|mandatory)[:;\s]+(.+)',
            r'^\d+\.\s*(.+(?:must|shall|required).+)',
            r'(?:policy|rule)[:;\s]+(.+)'
        ]
        
        # Pattern matching for enforcement
        if re.search(r'\b(blocking|mandatory|required|enforced)\b', text, re.IGNORECASE):
            parsed_data["enforcement_level"] = "blocking"
        
        # Extract requirements
        for line in lines:
            for pattern in requirement_patterns:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    requirement = match.group(1).strip()
                    if len(requirement) > 10 and requirement not in parsed_data["requirements"]:
                        parsed_data["requirements"].append(requirement)
        
        # Extract rules (numbered or bulleted items)
        rule_pattern = r'^[\d\-\*•]+[\.\)]\s*(.+)'
        for line in lines:
            match = re.match(rule_pattern, line)
            if match:
                rule = match.group(1).strip()
                if len(rule) > 15 and rule not in parsed_data["rules"]:
                    parsed_data["rules"].append(rule)
        
        # Identify restrictions
        restriction_keywords = ['prohibited', 'forbidden', 'not allowed', 'restricted', 'cannot', 'must not']
        for line in lines:
            if any(keyword in line.lower() for keyword in restriction_keywords):
                if len(line) > 20 and line not in parsed_data["restrictions"]:
                    parsed_data["restrictions"].append(line)
        
        # Extract key sections
        section_pattern = r'^([A-Z][A-Za-z\s]+):(.+)'
        current_section = None
        for line in lines:
            match = re.match(section_pattern, line)
            if match:
                section_name = match.group(1).strip()
                section_content = match.group(2).strip()
                current_section = section_name
                parsed_data["key_sections"][section_name] = [section_content]
            elif current_section and len(line) > 20:
                parsed_data["key_sections"][current_section].append(line)
        
        # Domain detection
        healthcare_terms = ['patient', 'medical', 'health', 'hipaa', 'phi', 'clinical', 'diagnosis']
        if any(term in text.lower() for term in healthcare_terms):
            parsed_data["domain"] = "healthcare"
        
        return parsed_data
    
    def generate_policy_summary(self, parsed_data: Dict[str, Any], original_text: str) -> str:
        """
        Generate a concise summary of the policy
        """
        summary_parts = []
        
        # Add enforcement level
        summary_parts.append(f"Enforcement: {parsed_data['enforcement_level'].upper()}")
        
        # Add domain
        summary_parts.append(f"Domain: {parsed_data['domain'].title()}")
        
        # Add requirement count
        req_count = len(parsed_data['requirements'])
        if req_count > 0:
            summary_parts.append(f"Requirements: {req_count} identified")
        
        # Add rule count
        rule_count = len(parsed_data['rules'])
        if rule_count > 0:
            summary_parts.append(f"Rules: {rule_count} identified")
        
        # Create summary text
        summary = " | ".join(summary_parts)
        
        # Add first few lines of original text
        first_lines = original_text.split('\n')[:3]
        excerpt = " ".join(line.strip() for line in first_lines if line.strip())
        if len(excerpt) > 200:
            excerpt = excerpt[:200] + "..."
        
        return f"{summary}\n\nExcerpt: {excerpt}"


# Singleton instance
file_processor = FileProcessorService()
