"""
Module de gestion des fichiers audio
"""
import logging
import os
from typing import Optional
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


class AudioManager:
    """Classe pour gérer les fichiers audio générés"""
    
    def __init__(self, output_directory: str = "output"):
        """
        Initialise le gestionnaire audio
        
        Args:
            output_directory: Dossier de sortie par défaut
        """
        self.output_directory = output_directory
        self._ensure_output_directory()
    
    def _ensure_output_directory(self):
        """Crée le dossier de sortie s'il n'existe pas"""
        try:
            Path(self.output_directory).mkdir(parents=True, exist_ok=True)
        except Exception as e:
            logger.error(f"Erreur lors de la création du dossier: {e}")
    
    def set_output_directory(self, directory: str):
        """
        Définit le dossier de sortie
        
        Args:
            directory: Chemin vers le dossier de sortie
        """
        self.output_directory = directory
        self._ensure_output_directory()
    
    def generate_output_filename(self, pdf_path: str, prefix: str = "audio") -> str:
        """
        Génère un nom de fichier unique pour l'audio
        
        Args:
            pdf_path: Chemin du PDF source
            prefix: Préfixe pour le nom de fichier
            
        Returns:
            Chemin complet du fichier audio
        """
        # Extraire le nom du PDF sans extension
        pdf_name = Path(pdf_path).stem
        
        # Ajouter un timestamp pour éviter les collisions
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Générer le nom de fichier
        filename = f"{prefix}_{pdf_name}_{timestamp}.mp3"
        
        # Retourner le chemin complet
        return os.path.join(self.output_directory, filename)
    
    def get_output_path(self, filename: str) -> str:
        """
        Retourne le chemin complet pour un fichier de sortie
        
        Args:
            filename: Nom du fichier
            
        Returns:
            Chemin complet
        """
        return os.path.join(self.output_directory, filename)
    
    def list_audio_files(self) -> list:
        """
        Liste tous les fichiers audio dans le dossier de sortie
        
        Returns:
            Liste des chemins des fichiers audio
        """
        try:
            audio_files = []
            for file in Path(self.output_directory).glob("*.mp3"):
                audio_files.append(str(file))
            return sorted(audio_files, reverse=True)  # Plus récents en premier
        except Exception as e:
            logger.error(f"Erreur lors de la liste des fichiers: {e}")
            return []
    
    def delete_audio_file(self, file_path: str) -> bool:
        """
        Supprime un fichier audio
        
        Args:
            file_path: Chemin du fichier à supprimer
            
        Returns:
            True si la suppression réussit
        """
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Fichier supprimé: {file_path}")
                return True
            return False
        except Exception as e:
            logger.error(f"Erreur lors de la suppression: {e}")
            return False
    
    def get_file_size(self, file_path: str) -> str:
        """
        Retourne la taille d'un fichier formatée
        
        Args:
            file_path: Chemin du fichier
            
        Returns:
            Taille formatée (ex: "5.2 MB")
        """
        try:
            size = os.path.getsize(file_path)
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size < 1024.0:
                    return f"{size:.2f} {unit}"
                size /= 1024.0
            return f"{size:.2f} TB"
        except Exception as e:
            logger.error(f"Erreur lors du calcul de la taille: {e}")
            return "N/A"

