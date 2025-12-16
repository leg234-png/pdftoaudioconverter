# 📄 PDF to Audio Converter

Un convertisseur PDF vers Audio moderne et modulaire avec interface graphique élégante et multiples options de personnalisation.

## ✨ Fonctionnalités

- 🎨 **Interface graphique moderne** avec CustomTkinter
- 📖 **Extraction de texte** depuis PDF standards (avec texte extractible)
- 🔊 **Text-to-Speech** avec choix entre Google TTS (en ligne) et pyttsx3 (offline)
- 🌍 **Multi-langues** : Français, Anglais, Espagnol, Allemand, Italien, Portugais, Néerlandais, Russe, Chinois, Japonais, Arabe
- 📁 **Choix du dossier de sortie** pour les fichiers audio
- 🎯 **Architecture modulaire** et extensible

**Note** : Cette version traite uniquement les PDF avec texte extractible (non scannés). Les PDF scannés ne sont pas supportés.

## 🚀 Installation

### Prérequis

1. **Python 3.8+**

### Installation des dépendances

```bash
pip install -r requirements.txt
```

## 📦 Structure du projet

```
pdftoaudio/
├── core/                    # Modules de logique métier
│   ├── __init__.py
│   ├── pdf_processor.py     # Extraction de texte depuis PDF
│   ├── tts_engine.py        # Text-to-Speech
│   ├── audio_manager.py     # Gestion des fichiers audio
│   └── converter.py         # Module principal de conversion
├── gui/                     # Interface graphique
│   ├── __init__.py
│   └── main_window.py       # Fenêtre principale
├── main.py                  # Point d'entrée
├── requirements.txt         # Dépendances Python
└── README.md               # Documentation
```

## 🎯 Utilisation

### Lancement de l'application

```bash
python main.py
```

### Utilisation via l'interface

1. **Sélectionner un PDF** : Cliquez sur "Parcourir" et choisissez votre fichier PDF
   - **Important** : Le PDF doit contenir du texte extractible (pas un PDF scanné)
2. **Choisir la langue** : Sélectionnez la langue du document dans le menu déroulant
3. **Sélectionner le moteur TTS** :
   - **Google TTS** : Nécessite une connexion internet, qualité supérieure
   - **Offline (pyttsx3)** : Fonctionne sans internet, qualité variable selon le système
4. **Dossier de sortie** : Choisissez où sauvegarder le fichier audio
5. **Convertir** : Cliquez sur "🚀 Convertir en Audio"

### Utilisation en ligne de commande (exemple)

```python
from core.converter import PDFToAudioConverter

converter = PDFToAudioConverter(
    output_directory="output",
    language="fr",
    tts_engine="gtts",
    use_ocr=False
)

result = converter.convert("document.pdf")
print(f"Audio généré: {result}")
```

## 🔧 Configuration

### Langues supportées

- **OCR** : Toutes les langues supportées par Tesseract
- **TTS** : Français, Anglais, Espagnol, Allemand, Italien, Portugais, Néerlandais, Russe, Chinois, Japonais, Arabe, et plus

### Moteurs TTS

- **gTTS (Google TTS)** : 
  - ✅ Qualité supérieure
  - ✅ Support multi-langues étendu
  - ❌ Nécessite internet
  - ❌ Limite de ~5000 caractères par requête (géré automatiquement)

- **pyttsx3** :
  - ✅ Fonctionne offline
  - ✅ Pas de limite de taille
  - ❌ Qualité variable selon le système
  - ❌ Langues limitées selon les voix installées

## 🛠️ Développement

### Architecture modulaire

Le projet est conçu de manière modulaire pour faciliter l'extension :

- **core/pdf_processor.py** : Gère l'extraction de texte standard
- **core/ocr_engine.py** : Gère l'OCR pour PDF scannés
- **core/tts_engine.py** : Gère la synthèse vocale
- **core/audio_manager.py** : Gère les fichiers audio
- **core/converter.py** : Orchestre tous les modules

### Ajouter une nouvelle fonctionnalité

1. Créer un nouveau module dans `core/` si nécessaire
2. Importer et utiliser dans `converter.py`
3. Ajouter l'interface dans `gui/main_window.py` si besoin

## 📝 Notes

- Les fichiers audio sont générés au format MP3
- Les noms de fichiers incluent un timestamp pour éviter les collisions
- Les logs sont sauvegardés dans `pdf_to_audio.log`
- Pour les PDF très longs, la conversion peut prendre du temps

## 🐛 Dépannage

### Erreur "Unable to get page count. Is poppler installed and in PATH?"
**C'est l'erreur la plus courante pour l'OCR !**

Cette erreur signifie que Poppler n'est pas installé ou n'est pas dans le PATH système.

**Solution Windows :**
1. Téléchargez Poppler depuis [poppler-windows releases](https://github.com/oschwartz10612/poppler-windows/releases/)
2. Extrayez l'archive (par exemple dans `C:\poppler`)
3. Ajoutez le dossier `Library\bin` au PATH :
   - Appuyez sur `Win + R`, tapez `sysdm.cpl` et appuyez sur Entrée
   - Onglet "Avancé" > "Variables d'environnement"
   - Dans "Variables système", trouvez "Path" et cliquez "Modifier"
   - Cliquez "Nouveau" et ajoutez `C:\poppler\Library\bin` (ou votre chemin)
   - Cliquez "OK" partout
4. **Redémarrez votre terminal/IDE** pour que les changements prennent effet
5. Redémarrez l'application

**Solution Linux :**
```bash
sudo apt-get update
sudo apt-get install poppler-utils
```

**Solution macOS :**
```bash
brew install poppler
```

**Vérification :**
Après installation, vous pouvez vérifier dans un terminal :
```bash
pdftoppm -v
```
Si cela fonctionne, Poppler est correctement installé.

### Erreur "Tesseract not found"
- Assurez-vous que Tesseract est installé
- Sur Windows, ajoutez Tesseract au PATH ou configurez `pytesseract.pytesseract.tesseract_cmd`

### Erreur avec gTTS
- Vérifiez votre connexion internet
- Certains pays peuvent bloquer l'accès à Google TTS

### Qualité audio médiocre (pyttsx3)
- Installez des voix supplémentaires pour votre système
- Windows: Paramètres > Heure et langue > Voix
- Linux: `sudo apt-get install espeak espeak-data libespeak1 libespeak-dev`

## 📄 Licence

Ce projet est libre d'utilisation pour des projets personnels et commerciaux.

## 🤝 Contribution

Les contributions sont les bienvenues ! N'hésitez pas à ouvrir une issue ou une pull request.

---

**Développé avec ❤️ pour rendre les PDF accessibles en audio**

