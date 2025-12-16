"""
Module principal de conversion PDF vers Audio
"""
import logging
from typing import Optional
from pathlib import Path

from .pdf_processor import PDFProcessor
from .tts_engine import TTSEngine
from .audio_manager import AudioManager
from .text_processor import TextProcessor

logger = logging.getLogger(__name__)


class PDFToAudioConverter:
    """Classe principale pour convertir un PDF en audio"""
    
    def __init__(self, 
                 output_directory: str = "output",
                 language: str = 'fr',
                 tts_engine: str = 'gtts',
                 enable_text_processing: bool = True):
        """
        Initialise le convertisseur
        
        Args:
            output_directory: Dossier de sortie pour les fichiers audio
            language: Langue pour TTS
            tts_engine: Moteur TTS ('gtts' ou 'pyttsx3')
            enable_text_processing: Activer le traitement de texte avancé
        """
        self.pdf_processor = PDFProcessor()
        self.tts_engine = TTSEngine(engine=tts_engine, language=language)
        self.audio_manager = AudioManager(output_directory)
        self.text_processor = TextProcessor(language=language)
        self.enable_text_processing = enable_text_processing
        self.language = language
    
    def convert(self, pdf_path: str, progress_callback=None) -> Optional[str]:
        """
        Convertit un PDF en audio
        
        Args:
            pdf_path: Chemin vers le fichier PDF
            progress_callback: Fonction de callback pour le progrès (message, percentage)
            
        Returns:
            Chemin du fichier audio généré ou None en cas d'erreur
        """
        try:
            # Vérifier que le fichier existe
            if not Path(pdf_path).exists():
                logger.error(f"Fichier PDF introuvable: {pdf_path}")
                return None
            
            if progress_callback:
                progress_callback("Analyse du PDF...", 10)
            
            # Étape 1: Extraire le texte
            if progress_callback:
                progress_callback("Extraction du texte...", 20)
            
            text = self.pdf_processor.extract_text(pdf_path)
            
            if not text or not text.strip():
                logger.error("Aucun texte extrait du PDF")
                logger.warning("Ce PDF ne contient pas de texte extractible.")
                logger.warning("Seuls les PDF avec texte extractible sont supportés (pas les PDF scannés).")
                return None
            
            if progress_callback:
                progress_callback(f"Texte extrait ({len(text)} caractères)", 50)
            
            # Étape 1.5: Préparer le texte pour améliorer la lecture
            if self.enable_text_processing:
                if progress_callback:
                    progress_callback("Préparation du texte pour la lecture...", 52)
                
                # Traiter le texte seulement pour pyttsx3 (amélioration de la qualité)
                if self.tts_engine.engine_type == 'pyttsx3':
                    original_length = len(text)
                    text = self.text_processor.process(text)
                    logger.info(f"Texte préparé: {original_length} -> {len(text)} caractères")
            
            # Étape 2: Générer le nom du fichier de sortie
            output_path = self.audio_manager.generate_output_filename(pdf_path)
            
            # Étape 3: Convertir en audio
            if progress_callback:
                progress_callback("Génération de l'audio...", 60)
            
            try:
                success = self.tts_engine.text_to_speech(text, output_path, progress_callback)
                
                if not success:
                    logger.error("Échec de la génération audio")
                    return None
            except Exception as tts_error:
                # Propager les erreurs de rate limiting avec un message clair
                error_msg = str(tts_error)
                if "rate limit" in error_msg.lower() or "429" in error_msg or "Too Many Requests" in error_msg:
                    raise Exception(
                        "Limite de requêtes Google TTS atteinte.\n\n"
                        "Pour les très longs documents, utilisez le moteur TTS offline (pyttsx3)."
                    )
                raise
            
            if progress_callback:
                progress_callback("Conversion terminée!", 100)
            
            logger.info(f"Conversion réussie: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Erreur lors de la conversion: {e}")
            return None
    
    def set_language(self, language_code: str):
        """
        Définit la langue pour TTS
        
        Args:
            language_code: Code langue (fr, en, etc.)
        """
        self.language = language_code
        self.tts_engine.set_language(language_code)
        self.text_processor.set_language(language_code)
    
    
    def set_output_directory(self, directory: str):
        """
        Définit le dossier de sortie
        
        Args:
            directory: Chemin vers le dossier de sortie
        """
        self.audio_manager.set_output_directory(directory)
    
    def set_tts_engine(self, engine: str):
        """
        Change le moteur TTS
        
        Args:
            engine: 'gtts' ou 'pyttsx3'
        """
        self.tts_engine = TTSEngine(engine=engine, language=self.language)

