"""
Module Text-to-Speech - Conversion du texte en audio
"""
import logging
import os
import time
from typing import Optional
from gtts import gTTS
import pyttsx3
import io
from pydub import AudioSegment

logger = logging.getLogger(__name__)


class TTSEngine:
    """Classe pour convertir le texte en audio"""
    
    def __init__(self, engine: str = 'gtts', language: str = 'fr'):
        """
        Initialise le moteur TTS
        
        Args:
            engine: 'gtts' (Google TTS) ou 'pyttsx3' (offline)
            language: Code langue (fr, en, etc.)
        """
        self.engine_type = engine
        self.language = language
        self.engine = None
        
        if engine == 'pyttsx3':
            self._init_pyttsx3()
    
    def _init_pyttsx3(self):
        """Initialise le moteur pyttsx3 (offline)"""
        try:
            self.engine = pyttsx3.init()
            # Configuration par défaut améliorée
            self.engine.setProperty('rate', 130)  # Vitesse de parole (1.3x)
            self.engine.setProperty('volume', 0.9)  # Volume
            
            # Essayer de sélectionner une voix française si disponible
            voices = self.engine.getProperty('voices')
            if voices:
                # Prioriser les voix françaises
                french_voices = []
                for voice in voices:
                    voice_name_lower = voice.name.lower()
                    voice_id_lower = voice.id.lower()
                    if 'french' in voice_name_lower or 'français' in voice_name_lower or 'fr-fr' in voice_id_lower:
                        french_voices.append(voice)
                
                if french_voices:
                    # Utiliser la première voix française trouvée
                    selected_voice = french_voices[0]
                    self.engine.setProperty('voice', selected_voice.id)
                    logger.info(f"Voix française sélectionnée: {selected_voice.name} ({selected_voice.id})")
                else:
                    # Si aucune voix française, essayer de trouver une voix qui supporte le français
                    for voice in voices:
                        if 'fr' in voice.id.lower() or 'french' in voice.name.lower():
                            self.engine.setProperty('voice', voice.id)
                            logger.info(f"Voix avec support français sélectionnée: {voice.name}")
                            break
                    else:
                        # Utiliser la voix par défaut
                        logger.warning("Aucune voix française trouvée, utilisation de la voix par défaut")
                        logger.info("Pour améliorer la prononciation des accents, installez une voix française:")
                        logger.info("Windows: Paramètres > Heure et langue > Voix > Ajouter des voix")
                        logger.info("Linux: sudo apt-get install espeak espeak-data libespeak1")
        except Exception as e:
            logger.error(f"Erreur lors de l'initialisation de pyttsx3: {e}")
    
    def set_language(self, language_code: str):
        """
        Définit la langue pour le TTS
        
        Args:
            language_code: Code langue (fr, en, etc.)
        """
        self.language = language_code
    
    def set_voice_properties(self, rate: int = 130, volume: float = 0.9):
        """
        Configure les propriétés de la voix (uniquement pour pyttsx3)
        
        Args:
            rate: Vitesse de parole (mots par minute, défaut: 130 pour 1.3x)
            volume: Volume (0.0 à 1.0)
        """
        if self.engine_type == 'pyttsx3' and self.engine:
            self.engine.setProperty('rate', rate)
            self.engine.setProperty('volume', volume)
            logger.info(f"Propriétés de voix mises à jour: rate={rate}, volume={volume}")
    
    def text_to_speech(self, text: str, output_path: str, progress_callback=None) -> bool:
        """
        Convertit le texte en fichier audio
        
        Args:
            text: Texte à convertir
            output_path: Chemin de sortie pour le fichier audio
            progress_callback: Fonction de callback pour le progrès (message, percentage)
            
        Returns:
            True si la conversion réussit, False sinon
        """
        try:
            # Pour les très longs documents avec gTTS, suggérer pyttsx3
            if self.engine_type == 'gtts' and len(text) > 200000:
                logger.warning(f"Document très long ({len(text)} caractères) détecté avec gTTS.")
                logger.warning("Pour éviter les limites de rate limiting, considérez d'utiliser pyttsx3 (offline).")
            
            if self.engine_type == 'gtts':
                return self._gtts_convert(text, output_path, progress_callback)
            elif self.engine_type == 'pyttsx3':
                return self._pyttsx3_convert(text, output_path)
            else:
                logger.error(f"Moteur TTS inconnu: {self.engine_type}")
                return False
        except Exception as e:
            logger.error(f"Erreur lors de la conversion TTS: {e}")
            return False
    
    def _gtts_convert(self, text: str, output_path: str, progress_callback=None) -> bool:
        """Conversion avec Google TTS (nécessite internet)"""
        try:
            # Pour les très longs documents, augmenter la taille des chunks
            # et réduire le nombre de requêtes
            text_length = len(text)
            if text_length > 100000:  # Plus de 100k caractères
                max_chunk_size = 4000  # Chunks plus petits pour éviter les timeouts
                delay_between_requests = 2.0  # 2 secondes entre chaque requête
            elif text_length > 50000:  # Plus de 50k caractères
                max_chunk_size = 4200
                delay_between_requests = 1.5
            else:
                max_chunk_size = 4500
                delay_between_requests = 1.0
            
            # Découper le texte en chunks (limite gTTS ~5000 caractères)
            chunks = [text[i:i+max_chunk_size] for i in range(0, len(text), max_chunk_size)]
            total_chunks = len(chunks)
            
            logger.info(f"Document long détecté ({text_length} caractères, {total_chunks} chunks)")
            if total_chunks > 50:
                logger.warning(f"Document très long ({total_chunks} chunks). Cela peut prendre du temps.")
                logger.warning("Pour les très longs documents, considérez d'utiliser le moteur TTS offline (pyttsx3).")
            
            audio_segments = []
            
            for i, chunk in enumerate(chunks):
                if progress_callback:
                    progress = 60 + int((i / total_chunks) * 35)  # 60-95%
                    progress_callback(f"Génération audio chunk {i+1}/{total_chunks}...", progress)
                else:
                    logger.info(f"Génération audio chunk {i+1}/{total_chunks}...")
                
                # Retry avec backoff exponentiel en cas d'erreur 429
                max_retries = 3
                retry_delay = 5  # Délai initial de 5 secondes
                
                for attempt in range(max_retries):
                    try:
                        tts = gTTS(text=chunk, lang=self.language, slow=False)
                        
                        # Sauvegarder temporairement
                        temp_path = f"{output_path}.temp_{i}.mp3"
                        tts.save(temp_path)
                        
                        # Charger avec pydub pour combiner
                        audio_segments.append(AudioSegment.from_mp3(temp_path))
                        os.remove(temp_path)
                        
                        # Succès, sortir de la boucle de retry
                        break
                        
                    except Exception as e:
                        error_str = str(e)
                        # Détecter les erreurs de rate limiting
                        if "429" in error_str or "Too Many Requests" in error_str:
                            if attempt < max_retries - 1:
                                wait_time = retry_delay * (2 ** attempt)  # Backoff exponentiel
                                logger.warning(f"Rate limit atteint (chunk {i+1}). Attente de {wait_time}s avant réessai...")
                                time.sleep(wait_time)
                                continue
                            else:
                                logger.error(f"Trop de requêtes vers Google TTS après {max_retries} tentatives.")
                                logger.error("Suggestion: Utilisez le moteur TTS offline (pyttsx3) pour les très longs documents.")
                                raise Exception(
                                    "Limite de requêtes Google TTS atteinte.\n"
                                    "Pour les très longs documents, utilisez le moteur TTS offline (pyttsx3)."
                                )
                        else:
                            # Autre erreur, relancer
                            raise
                
                # Délai entre les requêtes pour éviter le rate limiting
                if i < total_chunks - 1:  # Pas de délai après le dernier chunk
                    time.sleep(delay_between_requests)
            
            # Combiner tous les segments
            if progress_callback:
                progress_callback("Combinaison des segments audio...", 95)
            
            if len(audio_segments) > 1:
                combined = audio_segments[0]
                for segment in audio_segments[1:]:
                    combined += segment
                combined.export(output_path, format="mp3")
            else:
                audio_segments[0].export(output_path, format="mp3")
            
            logger.info(f"Audio généré avec succès: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Erreur avec gTTS: {e}")
            return False
    
    def _pyttsx3_convert(self, text: str, output_path: str) -> bool:
        """Conversion avec pyttsx3 (offline)"""
        try:
            if not self.engine:
                self._init_pyttsx3()
            
            # Traiter les pauses dans le texte
            text = self._process_pauses(text)
            
            # Sauvegarder dans un fichier temporaire
            temp_path = output_path.replace('.mp3', '.wav')
            self.engine.save_to_file(text, temp_path)
            self.engine.runAndWait()
            
            # Convertir en MP3 avec pydub
            audio = AudioSegment.from_wav(temp_path)
            
            # Appliquer les pauses dans l'audio
            audio = self._apply_pauses_to_audio(audio, text)
            
            audio.export(output_path, format="mp3")
            os.remove(temp_path)
            
            logger.info(f"Audio généré avec succès: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Erreur avec pyttsx3: {e}")
            return False
    
    def _process_pauses(self, text: str) -> str:
        """
        Traite les marqueurs de pause dans le texte
        Les remplace par des pauses appropriées pour pyttsx3
        """
        # Remplacer les marqueurs de pause par des pauses réelles
        # pyttsx3 utilise des pauses silencieuses via des points
        
        # Pause longue (paragraphe) = plusieurs points
        text = text.replace('[PAUSE_LONGUE]', '. . . ')
        text = text.replace('[PAUSE_TITRE]', '. . ')
        text = text.replace('[PAUSE_PHRASE]', '. ')
        text = text.replace('[PAUSE_MOYENNE]', '. ')
        text = text.replace('[PAUSE_COURTE]', ', ')
        
        return text
    
    def _apply_pauses_to_audio(self, audio: AudioSegment, original_text: str) -> AudioSegment:
        """
        Applique des pauses supplémentaires dans l'audio si nécessaire
        """
        # Pour l'instant, les pauses sont gérées via le texte
        # On pourrait ajouter des pauses silencieuses ici si nécessaire
        return audio
    
    def get_available_languages_gtts(self) -> dict:
        """
        Retourne les langues disponibles pour gTTS
        
        Returns:
            Dictionnaire des langues disponibles
        """
        return {
            'fr': 'Français',
            'en': 'Anglais',
            'es': 'Espagnol',
            'de': 'Allemand',
            'it': 'Italien',
            'pt': 'Portugais',
            'nl': 'Néerlandais',
            'ru': 'Russe',
            'zh': 'Chinois',
            'ja': 'Japonais',
            'ar': 'Arabe',
            'pl': 'Polonais',
            'cs': 'Tchèque',
            'hi': 'Hindi',
            'ko': 'Coréen'
        }

