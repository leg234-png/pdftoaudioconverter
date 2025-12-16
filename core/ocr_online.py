"""
Module OCR en ligne - Utilisation de Google Cloud Vision API
Alternative à Tesseract pour l'OCR sans installation locale
"""
import logging
import os
import base64
from typing import Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class OnlineOCREngine:
    """Classe pour effectuer l'OCR en ligne via Google Cloud Vision API"""
    
    def __init__(self, api_key: Optional[str] = None, language: str = 'fr'):
        """
        Initialise le moteur OCR en ligne
        
        Args:
            api_key: Clé API Google Cloud Vision (optionnel, peut être dans GOOGLE_APPLICATION_CREDENTIALS)
            language: Code langue (fr, en, etc.)
        """
        self.api_key = api_key or os.getenv('GOOGLE_CLOUD_VISION_API_KEY')
        self.language = language
        self.supported_languages = {
            'fr': 'fr',
            'en': 'en',
            'es': 'es',
            'de': 'de',
            'it': 'it',
            'pt': 'pt',
            'nl': 'nl',
            'ru': 'ru',
            'zh': 'zh',
            'ja': 'ja',
            'ar': 'ar'
        }
        self._client = None
        self._init_client()
    
    def _init_client(self):
        """Initialise le client Google Cloud Vision"""
        try:
            # Essayer d'importer google-cloud-vision
            from google.cloud import vision
            from google.oauth2 import service_account
            
            # Si une clé API est fournie directement
            if self.api_key:
                # Utiliser l'API REST directement
                self.use_rest_api = True
                self.api_key = self.api_key
            else:
                # Essayer d'utiliser les credentials par défaut
                credentials_path = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
                if credentials_path and Path(credentials_path).exists():
                    credentials = service_account.Credentials.from_service_account_file(
                        credentials_path
                    )
                    self._client = vision.ImageAnnotatorClient(credentials=credentials)
                    self.use_rest_api = False
                else:
                    # Utiliser les credentials par défaut de l'environnement
                    self._client = vision.ImageAnnotatorClient()
                    self.use_rest_api = False
                    
            logger.info("Client Google Cloud Vision initialisé")
        except ImportError:
            logger.warning("google-cloud-vision non installé, utilisation de l'API REST")
            self.use_rest_api = True
        except Exception as e:
            logger.warning(f"Impossible d'initialiser le client: {e}, utilisation de l'API REST")
            self.use_rest_api = True
    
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
    
    def extract_text_from_pdf(self, pdf_path: str) -> Optional[str]:
        """
        Extrait le texte d'un PDF via OCR en ligne
        
        Args:
            pdf_path: Chemin vers le fichier PDF
            
        Returns:
            Texte extrait ou None en cas d'erreur
        """
        try:
            # Convertir le PDF en images d'abord
            from pdf2image import convert_from_path
            from PIL import Image
            import io
            
            logger.info("Conversion du PDF en images...")
            try:
                images = convert_from_path(pdf_path, dpi=300)
            except Exception as e:
                if "poppler" in str(e).lower():
                    # Si Poppler n'est pas disponible, utiliser une alternative
                    logger.warning("Poppler non disponible, tentative avec PyMuPDF...")
                    images = self._pdf_to_images_fallback(pdf_path)
                else:
                    raise
            
            logger.info(f"Traitement de {len(images)} page(s) avec OCR en ligne...")
            text_parts = []
            
            for i, image in enumerate(images):
                logger.info(f"Traitement de la page {i + 1}/{len(images)} avec Google Cloud Vision...")
                
                # Convertir l'image en bytes
                img_byte_arr = io.BytesIO()
                image.save(img_byte_arr, format='PNG')
                img_byte_arr = img_byte_arr.getvalue()
                
                # Effectuer l'OCR
                page_text = self._perform_ocr(img_byte_arr)
                if page_text and page_text.strip():
                    text_parts.append(page_text)
            
            result = '\n\n'.join(text_parts)
            logger.info(f"OCR en ligne terminé. {len(result)} caractères extraits.")
            return result if result.strip() else None
            
        except Exception as e:
            logger.error(f"Erreur lors de l'OCR en ligne: {e}")
            return None
    
    def _pdf_to_images_fallback(self, pdf_path: str):
        """Méthode de fallback pour convertir PDF en images sans Poppler"""
        try:
            # Utiliser PyMuPDF (fitz) comme alternative
            import fitz  # PyMuPDF
            from PIL import Image
            doc = fitz.open(pdf_path)
            images = []
            for page_num in range(len(doc)):
                page = doc[page_num]
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x zoom pour meilleure qualité
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                images.append(img)
            doc.close()
            return images
        except ImportError:
            raise Exception(
                "Poppler n'est pas installé et PyMuPDF n'est pas disponible.\n"
                "Installez Poppler ou installez PyMuPDF: pip install PyMuPDF"
            )
    
    def _perform_ocr(self, image_bytes: bytes) -> Optional[str]:
        """
        Effectue l'OCR sur une image via Google Cloud Vision
        
        Args:
            image_bytes: Image en bytes
            
        Returns:
            Texte extrait
        """
        if self.use_rest_api:
            return self._perform_ocr_rest(image_bytes)
        else:
            return self._perform_ocr_client(image_bytes)
    
    def _perform_ocr_rest(self, image_bytes: bytes) -> Optional[str]:
        """OCR via API REST (nécessite une clé API)"""
        try:
            import requests
            
            if not self.api_key:
                raise Exception(
                    "Clé API Google Cloud Vision requise.\n"
                    "Obtenez une clé sur: https://cloud.google.com/vision/docs/setup\n"
                    "Définissez GOOGLE_CLOUD_VISION_API_KEY dans votre environnement."
                )
            
            # Encoder l'image en base64
            image_base64 = base64.b64encode(image_bytes).decode('utf-8')
            
            # Appel à l'API REST
            url = f"https://vision.googleapis.com/v1/images:annotate?key={self.api_key}"
            payload = {
                "requests": [{
                    "image": {
                        "content": image_base64
                    },
                    "features": [{
                        "type": "DOCUMENT_TEXT_DETECTION",
                        "maxResults": 1
                    }]
                }]
            }
            
            response = requests.post(url, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            if 'responses' in result and len(result['responses']) > 0:
                if 'fullTextAnnotation' in result['responses'][0]:
                    return result['responses'][0]['fullTextAnnotation']['text']
                elif 'textAnnotations' in result['responses'][0] and len(result['responses'][0]['textAnnotations']) > 0:
                    # Fallback sur textAnnotations
                    return result['responses'][0]['textAnnotations'][0]['description']
            
            return None
            
        except ImportError:
            raise Exception("Le module 'requests' est requis pour l'OCR en ligne. Installez-le: pip install requests")
        except Exception as e:
            logger.error(f"Erreur lors de l'appel API REST: {e}")
            raise
    
    def _perform_ocr_client(self, image_bytes: bytes) -> Optional[str]:
        """OCR via client Google Cloud Vision"""
        try:
            from google.cloud import vision
            from google.api_core import exceptions as gcp_exceptions
            
            image = vision.Image(content=image_bytes)
            response = self._client.document_text_detection(image=image)
            
            if response.full_text_annotation:
                return response.full_text_annotation.text
            elif response.text_annotations:
                return response.text_annotations[0].description
            
            return None
            
        except gcp_exceptions.PermissionDenied as e:
            error_msg = str(e)
            if "SERVICE_DISABLED" in error_msg or "has not been used" in error_msg:
                logger.error("ERREUR: L'API Cloud Vision n'est pas activée dans votre projet Google Cloud.")
                logger.error("Pour activer l'API:")
                logger.error("1. Visitez: https://console.cloud.google.com/apis/library/vision.googleapis.com")
                logger.error("2. Sélectionnez votre projet")
                logger.error("3. Cliquez sur 'Activer'")
                logger.error("4. Attendez quelques minutes puis réessayez")
                logger.error("")
                logger.error("Alternative: Utilisez une clé API REST au lieu des credentials JSON.")
                logger.error("Définissez GOOGLE_CLOUD_VISION_API_KEY dans votre environnement.")
                raise Exception(
                    "L'API Cloud Vision n'est pas activée dans votre projet Google Cloud.\n\n"
                    "Pour activer l'API:\n"
                    "1. Visitez: https://console.cloud.google.com/apis/library/vision.googleapis.com\n"
                    "2. Sélectionnez votre projet\n"
                    "3. Cliquez sur 'Activer'\n"
                    "4. Attendez quelques minutes puis réessayez\n\n"
                    "Alternative: Utilisez une clé API REST (GOOGLE_CLOUD_VISION_API_KEY)"
                )
            else:
                logger.error(f"Erreur de permissions: {e}")
                raise
        except Exception as e:
            error_msg = str(e)
            if "SERVICE_DISABLED" in error_msg or "has not been used" in error_msg:
                logger.error("ERREUR: L'API Cloud Vision n'est pas activée.")
                logger.error("Visitez: https://console.cloud.google.com/apis/library/vision.googleapis.com")
                raise Exception(
                    "L'API Cloud Vision n'est pas activée.\n"
                    "Activez-la sur: https://console.cloud.google.com/apis/library/vision.googleapis.com"
                )
            logger.error(f"Erreur lors de l'appel client: {e}")
            raise
    
    def is_available(self) -> bool:
        """
        Vérifie si l'OCR en ligne est disponible
        
        Returns:
            True si disponible
        """
        if self.use_rest_api:
            return self.api_key is not None
        else:
            return self._client is not None

