"""
Module de traitement des PDF - Extraction de texte depuis les PDF standards
"""
import logging
from typing import Optional, List
import PyPDF2
import pdfplumber

logger = logging.getLogger(__name__)


class PDFProcessor:
    """Classe pour extraire le texte des PDF standards (non scannés)"""
    
    def __init__(self):
        self.supported_formats = ['.pdf']
    
    def extract_text(self, pdf_path: str) -> Optional[str]:
        """
        Extrait le texte d'un PDF standard
        
        Args:
            pdf_path: Chemin vers le fichier PDF
            
        Returns:
            Texte extrait ou None en cas d'erreur
        """
        try:
            # Essayer d'abord avec pdfplumber (meilleur pour la plupart des cas)
            text = self._extract_with_pdfplumber(pdf_path)
            if text and text.strip():
                return text
            
            # Fallback sur PyPDF2
            text = self._extract_with_pypdf2(pdf_path)
            return text
            
        except Exception as e:
            logger.error(f"Erreur lors de l'extraction du texte: {e}")
            return None
    
    def _extract_with_pdfplumber(self, pdf_path: str) -> Optional[str]:
        """Extraction avec pdfplumber"""
        try:
            text_parts = []
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
            return '\n\n'.join(text_parts) if text_parts else None
        except Exception as e:
            logger.warning(f"pdfplumber a échoué: {e}")
            return None
    
    def _extract_with_pypdf2(self, pdf_path: str) -> Optional[str]:
        """Extraction avec PyPDF2 (fallback)"""
        try:
            text_parts = []
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
            return '\n\n'.join(text_parts) if text_parts else None
        except Exception as e:
            logger.warning(f"PyPDF2 a échoué: {e}")
            return None
    
    def is_text_based(self, pdf_path: str) -> bool:
        """
        Vérifie si le PDF contient du texte extractible
        
        Args:
            pdf_path: Chemin vers le fichier PDF
            
        Returns:
            True si le PDF contient du texte extractible
        """
        text = self.extract_text(pdf_path)
        if text and len(text.strip()) > 50:  # Au moins 50 caractères
            return True
        return False

