"""
Script utilitaire pour vérifier les dépendances système
"""
import sys
from core.dependencies import DependencyChecker

def main():
    """Vérifie toutes les dépendances et affiche le résultat"""
    print("=" * 60)
    print("  VÉRIFICATION DES DÉPENDANCES")
    print("=" * 60)
    print()
    
    dependencies = DependencyChecker.check_all_dependencies()
    
    all_ok = True
    for name, is_installed, message in dependencies:
        status = "✓" if is_installed else "✗"
        color = "\033[92m" if is_installed else "\033[91m"
        reset = "\033[0m"
        print(f"{color}{status} {name}:{reset} {message}")
        if not is_installed:
            all_ok = False
    
    print()
    
    if all_ok:
        print("\033[92m✓ Toutes les dépendances sont installées!\033[0m")
        return 0
    else:
        print("\033[91m✗ Certaines dépendances sont manquantes.\033[0m")
        print()
        print(DependencyChecker.get_installation_instructions())
        return 1

if __name__ == "__main__":
    sys.exit(main())


