"""
Point d'entrée principal de l'application PDF to Audio Converter
"""
import logging
import sys
from pathlib import Path

# Charger les variables d'environnement depuis .env
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv est optionnel

# Configuration du logging avec encodage UTF-8 pour Windows
import io
if sys.platform == 'win32':
    # Forcer UTF-8 pour les logs sur Windows
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('pdf_to_audio.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def main():
    """Fonction principale"""
    try:
        from gui.main_window import MainWindow
        
        logger.info("Démarrage de l'application PDF to Audio Converter")
        
        # Créer et lancer l'application
        app = MainWindow()
        app.mainloop()
        
    except ImportError as e:
        logger.error(f"Erreur d'import: {e}")
        print("Erreur: Certaines dépendances sont manquantes.")
        print("Veuillez installer les dépendances avec: pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Erreur fatale: {e}")
        print(f"Erreur fatale: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

