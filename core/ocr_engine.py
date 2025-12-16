"""
Module OCR pour les PDF scannés - Reconnaissance optique de caractères
"""
import logging
from typing import Optional
from pdf2image import convert_from_path
import pytesseract
from PIL import Image

logger = logging.getLogger(__name__)


class OCREngine:
    """Classe pour effectuer l'OCR sur les PDF scannés"""
    
    def __init__(self, language: str = 'fra'):
        """
        Initialise le moteur OCR
        
        Args:
            language: Code langue pour Tesseract (fra, eng, etc.)
        """
        self.language = language
        self.supported_languages = {
            'fr': 'fra',
            'en': 'eng',
            'es': 'spa',
            'de': 'deu',
            'it': 'ita',
            'pt': 'por',
            'nl': 'nld',
            'ru': 'rus',
            'zh': 'chi_sim',
            'ja': 'jpn',
            'ar': 'ara'
        }
    
    def set_language(self, language_code: str):
        """
        Définit la langue pour l'OCR
        
        Args:
            language_code: Code langue (fr, en, etc.)
        """
        self.language = self.supported_languages.get(
            language_code.lower(), 
            language_code
        )
    
    def extract_text_from_pdf(self, pdf_path: str, dpi: int = 300) -> Optional[str]:
        """
        Extrait le texte d'un PDF scanné via OCR
        
        Args:
            pdf_path: Chemin vers le fichier PDF
            dpi: Résolution pour la conversion (défaut: 300)
            
        Returns:
            Texte extrait ou None en cas d'erreur
        """
        try:
            logger.info(f"Conversion du PDF en images (DPI: {dpi})...")
            # Convertir le PDF en images
            images = convert_from_path(pdf_path, dpi=dpi)
            
            logger.info(f"Traitement de {len(images)} page(s) avec OCR...")
            text_parts = []
            
            for i, image in enumerate(images):
                logger.info(f"Traitement de la page {i + 1}/{len(images)}...")
                # Effectuer l'OCR sur chaque page
                page_text = pytesseract.image_to_string(
                    image, 
                    lang=self.language
                )
                if page_text.strip():
                    text_parts.append(page_text)
            
            result = '\n\n'.join(text_parts)
            logger.info(f"OCR terminé. {len(result)} caractères extraits.")
            return result if result.strip() else None
            
        except Exception as e:
            error_msg = str(e)
            if "poppler" in error_msg.lower() or "Unable to get page count" in error_msg:
                logger.error("ERREUR: Poppler n'est pas installé ou n'est pas dans le PATH.")
                logger.error("Poppler est nécessaire pour convertir les PDF en images.")
                logger.error("Instructions d'installation:")
                logger.error("  Windows: Téléchargez depuis https://github.com/oschwartz10612/poppler-windows/releases/")
                logger.error("           Ajoutez le dossier 'bin' au PATH système")
                logger.error("  Linux:   sudo apt-get install poppler-utils")
                logger.error("  macOS:   brew install poppler")
                raise Exception(
                    "Poppler n'est pas installé!\n\n"
                    "Poppler est nécessaire pour l'OCR des PDF scannés.\n\n"
                    "Windows: Téléchargez depuis https://github.com/oschwartz10612/poppler-windows/releases/\n"
                    "         Ajoutez le dossier 'bin' au PATH système\n\n"
                    "Linux:   sudo apt-get install poppler-utils\n\n"
                    "macOS:   brew install poppler"
                )
            else:
                logger.error(f"Erreur lors de l'OCR: {e}")
                raise
    
    def extract_text_from_image(self, image_path: str) -> Optional[str]:
        """
        Extrait le texte d'une image via OCR
        
        Args:
            image_path: Chemin vers l'image
            
        Returns:
            Texte extrait ou None en cas d'erreur
        """
        try:
            image = Image.open(image_path)
            text = pytesseract.image_to_string(image, lang=self.language)
            return text if text.strip() else None
        except Exception as e:
            logger.error(f"Erreur lors de l'OCR de l'image: {e}")
            return None
    
    def get_available_languages(self) -> list:
        """
        Retourne la liste des langues disponibles pour Tesseract
        
        Returns:
            Liste des codes de langues disponibles
        """
        try:
            langs = pytesseract.get_languages()
            return langs
        except Exception as e:
            logger.warning(f"Impossible de récupérer les langues: {e}")
            return list(self.supported_languages.values())

