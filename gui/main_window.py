"""
Interface graphique moderne pour PDF to Audio Converter
"""
import customtkinter as ctk
import tkinter.filedialog as filedialog
import tkinter.messagebox as messagebox
import logging
import threading
from pathlib import Path
import os

from core.converter import PDFToAudioConverter

# Configuration de customtkinter
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

logger = logging.getLogger(__name__)


class MainWindow(ctk.CTk):
    """Fenêtre principale de l'application"""
    
    def __init__(self):
        super().__init__()
        
        self.title("PDF to Audio Converter")
        self.geometry("900x700")
        self.minsize(800, 600)
        
        # Variables
        self.pdf_path = None
        self.output_directory = "output"
        self.language = "fr"
        self.tts_engine = "gtts"
        self.converter = None
        
        # Interface
        self._create_widgets()
        self._setup_layout()
        
        # Initialiser le convertisseur
        self._init_converter()
    
    def _create_widgets(self):
        """Crée tous les widgets de l'interface"""
        
        # Titre
        self.title_label = ctk.CTkLabel(
            self,
            text="📄 PDF to Audio Converter",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        
        # Section PDF
        self.pdf_frame = ctk.CTkFrame(self)
        self.pdf_label = ctk.CTkLabel(
            self.pdf_frame,
            text="Fichier PDF:",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.pdf_entry = ctk.CTkEntry(
            self.pdf_frame,
            placeholder_text="Aucun fichier sélectionné",
            width=500
        )
        self.pdf_button = ctk.CTkButton(
            self.pdf_frame,
            text="Parcourir",
            command=self._select_pdf,
            width=120
        )
        
        # Section Options
        self.options_frame = ctk.CTkFrame(self)
        self.options_label = ctk.CTkLabel(
            self.options_frame,
            text="Options",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        
        # Langue
        self.language_label = ctk.CTkLabel(
            self.options_frame,
            text="Langue:"
        )
        self.language_menu = ctk.CTkComboBox(
            self.options_frame,
            values=["Français", "Anglais", "Espagnol", "Allemand", "Italien", 
                   "Portugais", "Néerlandais", "Russe", "Chinois", "Japonais", "Arabe"],
            command=self._on_language_change,
            width=200
        )
        self.language_menu.set("Français")
        
        # Moteur TTS
        self.tts_label = ctk.CTkLabel(
            self.options_frame,
            text="Moteur TTS:"
        )
        self.tts_menu = ctk.CTkComboBox(
            self.options_frame,
            values=["Google TTS (en ligne)", "Offline (pyttsx3)"],
            command=self._on_tts_change,
            width=200
        )
        self.tts_menu.set("Google TTS (en ligne)")
        
        
        # Dossier de sortie
        self.output_label = ctk.CTkLabel(
            self.options_frame,
            text="Dossier de sortie:"
        )
        self.output_entry = ctk.CTkEntry(
            self.options_frame,
            placeholder_text=self.output_directory,
            width=400
        )
        self.output_entry.insert(0, self.output_directory)
        self.output_button = ctk.CTkButton(
            self.options_frame,
            text="Choisir",
            command=self._select_output_directory,
            width=100
        )
        
        # Bouton de conversion
        self.convert_button = ctk.CTkButton(
            self,
            text="🚀 Convertir en Audio",
            command=self._convert_pdf,
            font=ctk.CTkFont(size=16, weight="bold"),
            height=50,
            fg_color=("#3B82F6", "#2563EB"),
            hover_color=("#2563EB", "#1D4ED8")
        )
        
        # Barre de progression
        self.progress_frame = ctk.CTkFrame(self)
        self.progress_label = ctk.CTkLabel(
            self.progress_frame,
            text="Prêt",
            font=ctk.CTkFont(size=12)
        )
        self.progress_bar = ctk.CTkProgressBar(self.progress_frame)
        self.progress_bar.set(0)
        
        # Zone de statut
        self.status_text = ctk.CTkTextbox(
            self,
            height=150,
            font=ctk.CTkFont(size=11)
        )
        self.status_text.insert("1.0", "Bienvenue! Sélectionnez un fichier PDF pour commencer.\n")
        self.status_text.configure(state="disabled")
    
    def _setup_layout(self):
        """Configure la mise en page"""
        
        # Titre
        self.title_label.pack(pady=20)
        
        # PDF
        self.pdf_frame.pack(fill="x", padx=20, pady=10)
        self.pdf_label.pack(anchor="w", padx=10, pady=(10, 5))
        self.pdf_entry.pack(side="left", padx=10, pady=10, fill="x", expand=True)
        self.pdf_button.pack(side="right", padx=10, pady=10)
        
        # Options
        self.options_frame.pack(fill="both", expand=True, padx=20, pady=10)
        self.options_label.pack(anchor="w", padx=10, pady=(10, 15))
        
        # Langue
        self.language_label.pack(anchor="w", padx=10)
        self.language_menu.pack(anchor="w", padx=10, pady=5)
        
        # TTS
        self.tts_label.pack(anchor="w", padx=10, pady=(10, 0))
        self.tts_menu.pack(anchor="w", padx=10, pady=5)
        
        # Option de traitement de texte avancé (pour pyttsx3)
        self.text_processing_checkbox = ctk.CTkCheckBox(
            self.options_frame,
            text="Traitement de texte avancé (améliore la lecture des formules, nombres, etc.)",
            command=self._on_text_processing_change
        )
        self.text_processing_checkbox.pack(anchor="w", padx=10, pady=10)
        self.text_processing_enabled = True  # Activé par défaut
        
        # Dossier de sortie
        self.output_label.pack(anchor="w", padx=10, pady=(10, 0))
        self.output_entry.pack(side="left", padx=10, pady=5, fill="x", expand=True)
        self.output_button.pack(side="right", padx=10, pady=5)
        
        # Bouton conversion
        self.convert_button.pack(pady=20)
        
        # Progression
        self.progress_frame.pack(fill="x", padx=20, pady=10)
        self.progress_label.pack(pady=5)
        self.progress_bar.pack(fill="x", padx=10, pady=5)
        
        # Statut
        self.status_text.pack(fill="both", expand=True, padx=20, pady=(0, 20))
    
    def _init_converter(self):
        """Initialise le convertisseur"""
        self.converter = PDFToAudioConverter(
            output_directory=self.output_directory,
            language=self.language,
            tts_engine=self.tts_engine,
            enable_text_processing=self.text_processing_enabled
        )
    
    def _select_pdf(self):
        """Ouvre le dialogue de sélection de PDF"""
        file_path = filedialog.askopenfilename(
            title="Sélectionner un fichier PDF",
            filetypes=[("Fichiers PDF", "*.pdf"), ("Tous les fichiers", "*.*")]
        )
        if file_path:
            self.pdf_path = file_path
            self.pdf_entry.delete(0, "end")
            self.pdf_entry.insert(0, file_path)
            self._log_status(f"Fichier sélectionné: {Path(file_path).name}")
    
    def _select_output_directory(self):
        """Ouvre le dialogue de sélection du dossier de sortie"""
        directory = filedialog.askdirectory(
            title="Choisir le dossier de sortie"
        )
        if directory:
            self.output_directory = directory
            self.output_entry.delete(0, "end")
            self.output_entry.insert(0, directory)
            self.converter.set_output_directory(directory)
            self._log_status(f"Dossier de sortie: {directory}")
    
    def _on_language_change(self, value):
        """Gère le changement de langue"""
        language_map = {
            "Français": "fr",
            "Anglais": "en",
            "Espagnol": "es",
            "Allemand": "de",
            "Italien": "it",
            "Portugais": "pt",
            "Néerlandais": "nl",
            "Russe": "ru",
            "Chinois": "zh",
            "Japonais": "ja",
            "Arabe": "ar"
        }
        self.language = language_map.get(value, "fr")
        if self.converter:
            self.converter.set_language(self.language)
        self._log_status(f"Langue changée: {value}")
    
    def _on_tts_change(self, value):
        """Gère le changement de moteur TTS"""
        if "Google" in value:
            self.tts_engine = "gtts"
        else:
            self.tts_engine = "pyttsx3"
        if self.converter:
            self.converter.set_tts_engine(self.tts_engine)
        self._log_status(f"Moteur TTS: {value}")
    
    def _on_text_processing_change(self):
        """Gère le changement de l'option de traitement de texte"""
        self.text_processing_enabled = self.text_processing_checkbox.get()
        if self.converter:
            self.converter.enable_text_processing = self.text_processing_enabled
        self._log_status(f"Traitement de texte avancé: {'Activé' if self.text_processing_enabled else 'Désactivé'}")
    
    def _update_progress(self, message: str, percentage: float):
        """Met à jour la barre de progression"""
        self.progress_label.configure(text=message)
        self.progress_bar.set(percentage / 100)
        self._log_status(message)
        self.update()
    
    def _log_status(self, message: str):
        """Ajoute un message au journal de statut"""
        self.status_text.configure(state="normal")
        self.status_text.insert("end", f"{message}\n")
        self.status_text.see("end")
        self.status_text.configure(state="disabled")
    
    def _convert_pdf(self):
        """Lance la conversion du PDF"""
        if not self.pdf_path or not Path(self.pdf_path).exists():
            messagebox.showerror("Erreur", "Veuillez sélectionner un fichier PDF valide.")
            return
        
        # Mettre à jour les paramètres
        output_dir = self.output_entry.get()
        if output_dir:
            self.output_directory = output_dir
            self.converter.set_output_directory(output_dir)
        
        # Mettre à jour le traitement de texte
        self.text_processing_enabled = self.text_processing_checkbox.get()
        if self.converter:
            self.converter.enable_text_processing = self.text_processing_enabled
        
        # Désactiver le bouton pendant la conversion
        self.convert_button.configure(state="disabled")
        self.progress_bar.set(0)
        
        # Lancer la conversion dans un thread séparé
        thread = threading.Thread(target=self._convert_thread)
        thread.daemon = True
        thread.start()
    
    def _convert_thread(self):
        """Thread de conversion"""
        try:
            def progress_callback(message, percentage):
                self.after(0, self._update_progress, message, percentage)
            
            result = self.converter.convert(self.pdf_path, progress_callback)
            
            if result:
                self.after(0, self._conversion_success, result)
            else:
                self.after(0, self._conversion_error)
                
        except Exception as e:
            logger.error(f"Erreur dans le thread de conversion: {e}")
            self.after(0, self._conversion_error, str(e))
        finally:
            self.after(0, self._enable_convert_button)
    
    def _conversion_success(self, output_path: str):
        """Gère le succès de la conversion"""
        self._log_status(f"✅ Conversion réussie!")
        self._log_status(f"Fichier audio: {output_path}")
        messagebox.showinfo(
            "Succès",
            f"Conversion terminée avec succès!\n\nFichier audio:\n{output_path}"
        )
        self.progress_bar.set(1.0)
        self.progress_label.configure(text="Terminé!")
    
    def _conversion_error(self, error_message: str = None):
        """Gère les erreurs de conversion"""
        error_msg = error_message or "Une erreur est survenue lors de la conversion."
        self._log_status(f"❌ Erreur: {error_msg}")
        
        # Message spécial pour rate limiting
        if "429" in error_msg or "Too Many Requests" in error_msg or "rate limit" in error_msg.lower():
            detailed_msg = (
                f"{error_msg}\n\n"
                "Limite de requêtes Google TTS atteinte.\n\n"
                "Solutions:\n"
                "1. Attendez quelques minutes et réessayez\n"
                "2. Utilisez le moteur TTS offline (pyttsx3) dans les options\n"
                "3. Divisez votre document en plusieurs parties plus petites"
            )
            messagebox.showerror("Erreur - Limite de requêtes", detailed_msg)
        else:
            messagebox.showerror("Erreur", f"Échec de la conversion.\n\n{error_msg}")
        
        self.progress_bar.set(0)
        self.progress_label.configure(text="Erreur")
    
    def _enable_convert_button(self):
        """Réactive le bouton de conversion"""
        self.convert_button.configure(state="normal")

