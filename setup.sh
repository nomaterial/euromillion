#!/bin/bash
# Script d'initialisation de l'environnement virtuel

echo "🚀 Configuration de l'environnement Euromillions..."

# Créer l'environnement virtuel s'il n'existe pas
if [ ! -d "venv" ]; then
    echo "📦 Création de l'environnement virtuel..."
    python3 -m venv venv
else
    echo "✅ Environnement virtuel déjà créé"
fi

# Activer l'environnement virtuel
echo "🔧 Activation de l'environnement virtuel..."
source venv/bin/activate

# Installer les dépendances
echo "📥 Installation des dépendances..."
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "✅ Configuration terminée !"
echo ""
echo "Pour activer l'environnement virtuel manuellement :"
echo "  source venv/bin/activate"
echo ""
echo "Pour lancer l'analyse :"
echo "  python analyze_euromillions.py"


