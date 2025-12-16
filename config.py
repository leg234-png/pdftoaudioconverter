"""
Configuration par défaut de l'application
"""
import os
from pathlib import Path

# Chemins
DEFAULT_OUTPUT_DIR = "output"
DEFAULT_LANGUAGE = "fr"
DEFAULT_TTS_ENGINE = "gtts"

# Configuration Tesseract (optionnel - décommenter si nécessaire)
# import pytesseract
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'  # Windows
# pytesseract.pytesseract.tesseract_cmd = '/usr/bin/tesseract'  # Linux
# pytesseract.pytesseract.tesseract_cmd = '/usr/local/bin/tesseract'  # macOS

# Langues disponibles
SUPPORTED_LANGUAGES = {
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
    'ar': 'Arabe'
}

# Configuration OCR
OCR_DPI = 300  # Résolution pour la conversion PDF -> Image

# Configuration TTS
TTS_CHUNK_SIZE = 4500  # Taille maximale des chunks pour gTTS

# Interface
APP_TITLE = "PDF to Audio Converter"
APP_WIDTH = 900
APP_HEIGHT = 700


