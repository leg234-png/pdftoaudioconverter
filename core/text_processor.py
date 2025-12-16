"""
Module de préparation et nettoyage du texte pour améliorer la qualité de la lecture TTS
"""
import re
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class TextProcessor:
    """Classe pour préparer et nettoyer le texte avant la synthèse vocale"""
    
    def __init__(self, language: str = 'fr'):
        """
        Initialise le processeur de texte
        
        Args:
            language: Langue du texte ('fr', 'en', etc.)
        """
        self.language = language
        self._init_patterns()
    
    def _init_patterns(self):
        """Initialise les patterns de regex pour le traitement"""
        # Patterns pour les numéros de téléphone français
        self.phone_pattern = re.compile(r'(\+33|0)[1-9](?:[.\s-]?[0-9]{2}){4}')
        
        # Patterns pour les dates
        self.date_pattern = re.compile(r'\b(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})\b')
        
        # Patterns pour les heures
        self.time_pattern = re.compile(r'\b(\d{1,2})[h:](\d{2})\b')
        
        # Patterns pour les nombres décimaux
        self.decimal_pattern = re.compile(r'\b(\d+)[,.](\d+)\b')
        
        # Patterns pour les formules mathématiques simples
        self.math_patterns = [
            (re.compile(r'(\d+)\s*[×x]\s*(\d+)'), r'\1 multiplié par \2'),
            (re.compile(r'(\d+)\s*÷\s*(\d+)'), r'\1 divisé par \2'),
            (re.compile(r'(\d+)\s*\+\s*(\d+)'), r'\1 plus \2'),
            (re.compile(r'(\d+)\s*-\s*(\d+)'), r'\1 moins \2'),
            (re.compile(r'(\d+)\s*=\s*(\d+)'), r'\1 égale \2'),
            (re.compile(r'(\d+)\s*±\s*(\d+)'), r'\1 plus ou moins \2'),
            (re.compile(r'(\d+)\s*≤\s*(\d+)'), r'\1 inférieur ou égal à \2'),
            (re.compile(r'(\d+)\s*≥\s*(\d+)'), r'\1 supérieur ou égal à \2'),
            (re.compile(r'(\d+)\s*≠\s*(\d+)'), r'\1 différent de \2'),
            (re.compile(r'(\d+)\s*<\s*(\d+)'), r'\1 inférieur à \2'),
            (re.compile(r'(\d+)\s*>\s*(\d+)'), r'\1 supérieur à \2'),
        ]
        
        # Patterns pour les unités scientifiques
        self.unit_patterns = [
            (re.compile(r'(\d+)\s*m²'), r'\1 mètres carrés'),
            (re.compile(r'(\d+)\s*m³'), r'\1 mètres cubes'),
            (re.compile(r'(\d+)\s*km/h'), r'\1 kilomètres par heure'),
            (re.compile(r'(\d+)\s*m/s'), r'\1 mètres par seconde'),
            (re.compile(r'(\d+)\s*kg'), r'\1 kilogrammes'),
            (re.compile(r'(\d+)\s*g'), r'\1 grammes'),
            (re.compile(r'(\d+)\s*°C'), r'\1 degrés Celsius'),
            (re.compile(r'(\d+)\s*°F'), r'\1 degrés Fahrenheit'),
            (re.compile(r'(\d+)\s*%'), r'\1 pour cent'),
        ]
        
        # Expressions courantes mal lues
        self.expression_replacements = {
            'etc.': 'et cetera',
            'ex.': 'exemple',
            'cf.': 'confer',
            'p.': 'page',
            'pp.': 'pages',
            'vol.': 'volume',
            'n°': 'numéro',
            'N°': 'numéro',
            '°': 'degré',
            '€': 'euros',
            '$': 'dollars',
            '£': 'livres',
            '§': 'paragraphe',
        }
    
    def process(self, text: str) -> str:
        """
        Traite le texte pour améliorer la qualité de la lecture
        
        Args:
            text: Texte à traiter
            
        Returns:
            Texte traité et optimisé pour la lecture
        """
        if not text:
            return text
        
        # Étape 1: Normaliser les espaces
        text = self._normalize_spaces(text)
        
        # Étape 1.5: Améliorer la prononciation des accents français
        if self.language == 'fr':
            text = self._improve_french_accents(text)
        
        # Étape 2: Traiter les formules mathématiques
        text = self._process_math_formulas(text)
        
        # Étape 3: Traiter les unités scientifiques
        text = self._process_units(text)
        
        # Étape 4: Traiter les numéros de téléphone
        text = self._process_phone_numbers(text)
        
        # Étape 5: Traiter les dates
        text = self._process_dates(text)
        
        # Étape 6: Traiter les heures
        text = self._process_times(text)
        
        # Étape 7: Traiter les nombres décimaux
        text = self._process_decimals(text)
        
        # Étape 8: Traiter les majuscules (épeler si nécessaire)
        text = self._process_uppercase(text)
        
        # Étape 9: Remplacer les expressions courantes
        text = self._replace_expressions(text)
        
        # Étape 10: Améliorer la ponctuation pour les pauses
        text = self._improve_punctuation(text)
        
        # Étape 11: Traiter les nombres
        text = self._process_numbers(text)
        
        return text
    
    def _normalize_spaces(self, text: str) -> str:
        """Normalise les espaces multiples"""
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'\n\s*\n', '\n\n', text)
        return text.strip()
    
    def _improve_french_accents(self, text: str) -> str:
        """
        Améliore la prononciation des accents français
        En normalisant et en ajoutant des pauses pour que pyttsx3 les prononce mieux
        """
        # Améliorer la prononciation en ajoutant de petites pauses après les mots accentués
        # Cela aide pyttsx3 à mieux distinguer les sons accentués
        
        # Pattern pour les mots se terminant par é, è, ê, ë - ajouter une micro-pause
        # En ajoutant un espace supplémentaire, on force une meilleure prononciation
        text = re.sub(r'(\w+[éèêë])([,.!?;:])', r'\1 \2', text)
        text = re.sub(r'(\w+[éèêë])\s+([A-ZÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞ])', r'\1. \2', text)
        
        # Améliorer la prononciation des mots avec "à" et "â"
        text = re.sub(r'(\w+[àâ])([,.!?;:])', r'\1 \2', text)
        
        # Améliorer la prononciation des mots avec "ù" et "û"
        text = re.sub(r'(\w+[ùû])([,.!?;:])', r'\1 \2', text)
        
        # Améliorer la prononciation des mots avec "ô" et "ö"
        text = re.sub(r'(\w+[ôö])([,.!?;:])', r'\1 \2', text)
        
        # Améliorer la prononciation des mots avec "ç"
        text = re.sub(r'(\w+ç)([,.!?;:])', r'\1 \2', text)
        
        # Pour les mots accentués suivis d'un autre mot, s'assurer qu'il y a un espace
        # Cela améliore la distinction des sons
        text = re.sub(r'(\w+[àáâãäåæçéèêëìíîïðñòóôõöøùúûüýþ])([a-zàáâãäåæçèêëìíîïðñòóôõöøùúûüýþ])', r'\1 \2', text)
        
        # Mais ne pas ajouter d'espace si c'est déjà un espace ou une ponctuation
        # Corriger les espaces multiples créés
        text = re.sub(r'(\w+[àáâãäåæçéèêëìíîïðñòóôõöøùúûüýþ])\s+([a-zàáâãäåæçèêëìíîïðñòóôõöøùúûüýþ])', r'\1 \2', text)
        
        # Normaliser les espaces multiples
        text = re.sub(r'\s+', ' ', text)
        
        return text
    
    def _process_math_formulas(self, text: str) -> str:
        """Traite les formules mathématiques simples"""
        for pattern, replacement in self.math_patterns:
            text = pattern.sub(replacement, text)
        
        # Traiter les puissances (x², x³, etc.)
        text = re.sub(r'(\w+)\²', r'\1 au carré', text)
        text = re.sub(r'(\w+)\³', r'\1 au cube', text)
        text = re.sub(r'(\w+)\^(\d+)', r'\1 puissance \2', text)
        
        # Traiter les fractions simples
        text = re.sub(r'(\d+)/(\d+)', r'\1 sur \2', text)
        
        # Traiter les racines
        text = re.sub(r'√(\d+)', r'racine carrée de \1', text)
        text = re.sub(r'∛(\d+)', r'racine cubique de \1', text)
        
        return text
    
    def _process_units(self, text: str) -> str:
        """Traite les unités scientifiques"""
        for pattern, replacement in self.unit_patterns:
            text = pattern.sub(replacement, text)
        return text
    
    def _process_phone_numbers(self, text: str) -> str:
        """Traite les numéros de téléphone français"""
        def format_phone(match):
            phone = match.group(0)
            # Nettoyer le numéro
            cleaned = re.sub(r'[.\s-]', '', phone)
            # Formater pour la lecture
            if cleaned.startswith('+33'):
                cleaned = cleaned[3:]
            elif cleaned.startswith('0'):
                cleaned = cleaned[1:]
            
            # Grouper par paires
            parts = []
            for i in range(0, len(cleaned), 2):
                parts.append(cleaned[i:i+2])
            
            return ' '.join(parts)
        
        return self.phone_pattern.sub(format_phone, text)
    
    def _process_dates(self, text: str) -> str:
        """Traite les dates"""
        def format_date(match):
            day, month, year = match.groups()
            return f"{day} {self._month_name(int(month))} {year}"
        
        return self.date_pattern.sub(format_date, text)
    
    def _month_name(self, month: int) -> str:
        """Retourne le nom du mois en français"""
        months = {
            1: 'janvier', 2: 'février', 3: 'mars', 4: 'avril',
            5: 'mai', 6: 'juin', 7: 'juillet', 8: 'août',
            9: 'septembre', 10: 'octobre', 11: 'novembre', 12: 'décembre'
        }
        return months.get(month, str(month))
    
    def _process_times(self, text: str) -> str:
        """Traite les heures"""
        def format_time(match):
            hour, minute = match.groups()
            return f"{hour} heures {minute}"
        
        return self.time_pattern.sub(format_time, text)
    
    def _process_decimals(self, text: str) -> str:
        """Traite les nombres décimaux"""
        def format_decimal(match):
            integer, decimal = match.groups()
            return f"{integer} virgule {decimal}"
        
        return self.decimal_pattern.sub(format_decimal, text)
    
    def _process_uppercase(self, text: str) -> str:
        """Traite les mots en majuscules"""
        # Détecter les mots entièrement en majuscules (au moins 2 caractères)
        def process_uppercase_word(match):
            word = match.group(0)
            # Si c'est un acronyme connu, le laisser tel quel
            common_acronyms = {
                'PDF', 'TTS', 'API', 'URL', 'HTML', 'CSS', 'JS', 'XML',
                'HTTP', 'HTTPS', 'FTP', 'IP', 'DNS', 'CPU', 'RAM', 'USB',
                'GPS', 'DVD', 'CD', 'TV', 'PC', 'OS', 'UI', 'UX'
            }
            
            if word in common_acronyms:
                return word
            
            # Si le mot est court (1-2 lettres), l'épeler
            if len(word) <= 2:
                return ' '.join(word)
            
            # Si le mot est en majuscules et fait plus de 2 caractères,
            # vérifier s'il devrait être épelé ou non
            # On épèle seulement si c'est un nom propre ou un acronyme
            # Pour l'instant, on épèle les mots de 3-5 caractères en majuscules
            if 3 <= len(word) <= 5:
                return ' '.join(word)
            
            # Pour les mots plus longs, on les laisse en majuscules mais on ajoute une pause
            return word
        
        # Pattern pour les mots entièrement en majuscules
        pattern = re.compile(r'\b[A-ZÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞ]{2,}\b')
        return pattern.sub(process_uppercase_word, text)
    
    def _replace_expressions(self, text: str) -> str:
        """Remplace les expressions courantes"""
        for old, new in self.expression_replacements.items():
            text = text.replace(old, new)
        return text
    
    def _improve_punctuation(self, text: str) -> str:
        """Améliore la ponctuation pour les pauses"""
        # Gérer les sauts de ligne multiples (paragraphes)
        # Remplacer les doubles sauts de ligne par une pause longue
        text = re.sub(r'\n\s*\n\s*\n+', '\n\n[PAUSE_LONGUE]\n\n', text)
        text = re.sub(r'\n\s*\n', '\n\n[PAUSE_MOYENNE]\n\n', text)
        
        # Gérer les titres (lignes courtes suivies d'un saut de ligne)
        # Détecter les lignes qui ressemblent à des titres (moins de 80 caractères, seules sur une ligne)
        lines = text.split('\n')
        processed_lines = []
        for i, line in enumerate(lines):
            stripped = line.strip()
            # Si la ligne est courte et suivie d'un saut de ligne, c'est probablement un titre
            if stripped and len(stripped) < 80:
                # Vérifier si c'est suivi d'un saut de ligne ou d'une ligne vide
                if i < len(lines) - 1 and (not lines[i+1].strip() or len(lines[i+1].strip()) < 80):
                    processed_lines.append(stripped + ' [PAUSE_TITRE]')
                else:
                    processed_lines.append(stripped)
            else:
                processed_lines.append(line)
        text = '\n'.join(processed_lines)
        
        # Ajouter des pauses après certains signes de ponctuation
        # Point, point d'exclamation, point d'interrogation = pause longue
        text = re.sub(r'([.!?])\s*', r'\1 [PAUSE_PHRASE] ', text)
        
        # Point-virgule = pause moyenne
        text = re.sub(r';\s*', '; [PAUSE_MOYENNE] ', text)
        
        # Deux-points = pause moyenne
        text = re.sub(r':\s*', ': [PAUSE_MOYENNE] ', text)
        
        # Virgule = petite pause
        text = re.sub(r',\s*', ', [PAUSE_COURTE] ', text)
        
        # Gérer les caractères spéciaux et les remplacer par des équivalents lisibles
        text = self._process_special_characters(text)
        
        return text
    
    def _process_special_characters(self, text: str) -> str:
        """Traite les caractères spéciaux pour améliorer la lecture"""
        # Dictionnaire de remplacement pour les caractères spéciaux
        special_chars = {
            '—': ' - ',  # Em dash
            '–': ' - ',  # En dash
            '…': '...',  # Ellipsis
            '«': '"',    # Guillemets français ouvrant
            '»': '"',    # Guillemets français fermant
            '„': '"',    # Guillemets allemands
            '‚': "'",    # Apostrophe allemande
            '‹': "'",    # Guillemet simple ouvrant
            '›': "'",    # Guillemet simple fermant
            '¿': '',     # Point d'interrogation inversé
            '¡': '',     # Point d'exclamation inversé
            '§': 'paragraphe',  # Paragraphe
            '†': '',     # Dagger
            '‡': '',     # Double dagger
            '•': '-',    # Bullet point
            '·': '-',    # Middle dot
            '→': 'vers', # Flèche droite
            '←': 'depuis', # Flèche gauche
            '↑': 'vers le haut', # Flèche haut
            '↓': 'vers le bas', # Flèche bas
            '⇒': 'donc', # Double flèche droite
            '⇐': 'puisque', # Double flèche gauche
            '∞': 'infini', # Infini
            '≠': 'différent de', # Différent
            '≤': 'inférieur ou égal à', # Inférieur ou égal
            '≥': 'supérieur ou égal à', # Supérieur ou égal
            '≈': 'environ', # Environ
            '±': 'plus ou moins', # Plus ou moins
            '×': 'multiplié par', # Multiplié
            '÷': 'divisé par', # Divisé
            '∑': 'somme de', # Somme
            '∏': 'produit de', # Produit
            '√': 'racine carrée de', # Racine carrée
            '∫': 'intégrale de', # Intégrale
            '∂': 'dérivée partielle', # Dérivée partielle
            '∇': 'nabla', # Nabla
            'α': 'alpha', # Alpha
            'β': 'bêta', # Beta
            'γ': 'gamma', # Gamma
            'δ': 'delta', # Delta
            'ε': 'epsilon', # Epsilon
            'θ': 'thêta', # Theta
            'λ': 'lambda', # Lambda
            'μ': 'mu', # Mu
            'π': 'pi', # Pi
            'σ': 'sigma', # Sigma
            'φ': 'phi', # Phi
            'ω': 'oméga', # Omega
            '°': 'degré', # Degré
            '′': 'prime', # Prime
            '″': 'seconde', # Seconde
            '‰': 'pour mille', # Pour mille
            '‱': 'pour dix mille', # Pour dix mille
        }
        
        # Remplacer les caractères spéciaux
        for char, replacement in special_chars.items():
            text = text.replace(char, replacement)
        
        # Gérer les espaces insécables et autres espaces spéciaux
        text = text.replace('\u00A0', ' ')  # Espace insécable
        text = text.replace('\u2000', ' ')  # En quad
        text = text.replace('\u2001', ' ')  # Em quad
        text = text.replace('\u2002', ' ')  # En space
        text = text.replace('\u2003', ' ')  # Em space
        text = text.replace('\u2004', ' ')  # Three-per-em space
        text = text.replace('\u2005', ' ')  # Four-per-em space
        text = text.replace('\u2006', ' ')  # Six-per-em space
        text = text.replace('\u2007', ' ')  # Figure space
        text = text.replace('\u2008', ' ')  # Punctuation space
        text = text.replace('\u2009', ' ')  # Thin space
        text = text.replace('\u200A', ' ')  # Hair space
        text = text.replace('\u202F', ' ')  # Narrow no-break space
        text = text.replace('\u205F', ' ')  # Medium mathematical space
        text = text.replace('\u3000', ' ')  # Ideographic space
        
        return text
    
    def _process_numbers(self, text: str) -> str:
        """Traite les nombres pour améliorer leur lecture"""
        # Traiter les grands nombres (ajouter des espaces pour la lisibilité)
        # Mais ne pas modifier les nombres dans les formules déjà traitées
        
        # Traiter les années (4 chiffres)
        text = re.sub(r'\b(19|20)(\d{2})\b', r'\1 \2', text)
        
        # Traiter les nombres à 4 chiffres ou plus (sauf ceux déjà traités)
        def format_large_number(match):
            number = match.group(0)
            # Ne pas modifier si c'est dans une formule déjà traitée
            if 'multiplié' in text or 'divisé' in text:
                return number
            # Ajouter des espaces pour les grands nombres
            if len(number) > 4:
                return ' '.join(number[i:i+3] for i in range(0, len(number), 3))
            return number
        
        # Pattern pour les nombres de 4 chiffres ou plus
        pattern = re.compile(r'\b\d{4,}\b')
        text = pattern.sub(format_large_number, text)
        
        return text
    
    def set_language(self, language: str):
        """Change la langue du processeur"""
        self.language = language
        self._init_patterns()

