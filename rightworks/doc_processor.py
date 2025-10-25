from docx import Document
from typing import Optional

class DocumentProcessor:
    """Handles extraction of text from Word documents."""
    
    @staticmethod
    def extract_text_from_docx(file_path: str) -> str:
        """
        Extract all text content from a .docx file.
        
        Args:
            file_path: Path to the .docx file
            
        Returns:
            Extracted text as a single string
        """
        try:
            doc = Document(file_path)
            full_text = []
            
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():  # Only add non-empty paragraphs
                    full_text.append(paragraph.text)
            
            return '\n\n'.join(full_text)
        except Exception as e:
            raise Exception(f"Error reading document: {str(e)}")
    
    @staticmethod
    def extract_rubric(file_path: str) -> str:
        """
        Extract rubric from uploaded file (supports .docx and .txt).
        
        Args:
            file_path: Path to the rubric file
            
        Returns:
            Rubric text as a string
        """
        try:
            if file_path.endswith('.docx'):
                return DocumentProcessor.extract_text_from_docx(file_path)
            elif file_path.endswith('.txt'):
                with open(file_path, 'r', encoding='utf-8') as f:
                    return f.read()
            else:
                raise ValueError("Rubric must be .docx or .txt format")
        except Exception as e:
            raise Exception(f"Error reading rubric: {str(e)}")