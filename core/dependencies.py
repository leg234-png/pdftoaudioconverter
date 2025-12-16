"""
Module de vérification des dépendances système
"""
import logging
import subprocess
import sys
import os
from typing import Tuple, List

logger = logging.getLogger(__name__)


class DependencyChecker:
    """Classe pour vérifier les dépendances système"""
    
    @staticmethod
    def check_poppler() -> Tuple[bool, str]:
        """
        Vérifie si Poppler est installé et accessible
        
        Returns:
            Tuple (is_installed, message)
        """
        try:
            # Essayer d'exécuter pdftoppm (outil Poppler)
            result = subprocess.run(
                ['pdftoppm', '-v'],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0 or 'pdftoppm' in result.stderr.lower():
                return True, "Poppler est installé"
        except FileNotFoundError:
            pass
        except Exception as e:
            logger.debug(f"Erreur lors de la vérification de Poppler: {e}")
        
        # Vérifier les chemins Windows communs
        if sys.platform == 'win32':
            common_paths = [
                r'C:\Program Files\poppler\bin',
                r'C:\poppler\bin',
                r'C:\Program Files (x86)\poppler\bin',
            ]
            for path in common_paths:
                if os.path.exists(os.path.join(path, 'pdftoppm.exe')):
                    return False, f"Poppler trouvé mais pas dans le PATH: {path}\nAjoutez ce dossier au PATH système."
        
        return False, "Poppler n'est pas installé"
    
    @staticmethod
    def check_tesseract() -> Tuple[bool, str]:
        """
        Vérifie si Tesseract est installé et accessible
        
        Returns:
            Tuple (is_installed, message)
        """
        try:
            import pytesseract
            # Essayer d'obtenir la version
            version = pytesseract.get_tesseract_version()
            return True, f"Tesseract est installé (version {version})"
        except Exception as e:
            error_msg = str(e)
            if "tesseract" in error_msg.lower() or "not found" in error_msg.lower():
                return False, "Tesseract n'est pas installé ou pas dans le PATH"
            return False, f"Erreur lors de la vérification de Tesseract: {error_msg}"
    
    @staticmethod
    def check_all_dependencies() -> List[Tuple[str, bool, str]]:
        """
        Vérifie toutes les dépendances
        
        Returns:
            Liste de tuples (nom, is_installed, message)
        """
        results = []
        
        # Vérifier Poppler
        poppler_ok, poppler_msg = DependencyChecker.check_poppler()
        results.append(("Poppler", poppler_ok, poppler_msg))
        
        # Vérifier Tesseract
        tesseract_ok, tesseract_msg = DependencyChecker.check_tesseract()
        results.append(("Tesseract", tesseract_ok, tesseract_msg))
        
        return results
    
    @staticmethod
    def get_installation_instructions() -> str:
        """
        Retourne les instructions d'installation pour toutes les dépendances
        
        Returns:
            Instructions formatées
        """
        instructions = """
═══════════════════════════════════════════════════════════════
  INSTRUCTIONS D'INSTALLATION DES DÉPENDANCES
═══════════════════════════════════════════════════════════════

📦 POPPLER (nécessaire pour l'OCR des PDF scannés)
───────────────────────────────────────────────────────────────

Windows:
  1. Téléchargez depuis: https://github.com/oschwartz10612/poppler-windows/releases/
  2. Extrayez l'archive (par exemple dans C:\\poppler)
  3. Ajoutez le dossier 'bin' au PATH système:
     - Ouvrez "Variables d'environnement"
     - Ajoutez C:\\poppler\\Library\\bin au PATH
  4. Redémarrez l'application

Linux:
  sudo apt-get install poppler-utils

macOS:
  brew install poppler


🔍 TESSERACT OCR (nécessaire pour l'OCR)
───────────────────────────────────────────────────────────────

Windows:
  1. Téléchargez depuis: https://github.com/UB-Mannheim/tesseract/wiki
  2. Installez l'exécutable
  3. Ajoutez au PATH si nécessaire

Linux:
  sudo apt-get install tesseract-ocr tesseract-ocr-fra

macOS:
  brew install tesseract


═══════════════════════════════════════════════════════════════
"""
        return instructions


