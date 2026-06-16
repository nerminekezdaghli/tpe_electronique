# Smart Traffic Light System 🚦

Ce projet utilise l'IA (YOLOv8) pour détecter la densité du trafic en temps réel et ajuster dynamiquement la durée du feu vert.

## 🚀 Installation & Test (PC)

### 1. Prérequis
Assurez-vous d'avoir Python installé. Les bibliothèques nécessaires sont listées dans `requirements.txt`.

### 2. Installation
Les bibliothèques ont été installées automatiquement pendant la configuration du projet.
Si besoin, lancez manuellement :
```bash
pip install -r requirements.txt
```

### 3. Exécution
Pour tester avec la caméra de votre PC :
```bash
python src/main.py
```
*Le modèle YOLOv8n sera téléchargé automatiquement lors du premier lancement.*

## 🍓 Configuration pour Raspberry Pi

1. **Hardware** : Connectez vos LED (Rouge, Jaune, Vert) aux pins GPIO ou utilisez un Arduino/ESP32 connecté en USB.
2. **Config** : Modifiez `config.yaml` :
   - `hardware.enabled: true`
   - `hardware.port: "/dev/ttyUSB0"` (ou le port série correspondant).
3. **Optimisation** : YOLOv8n est déjà la version la plus légère, idéale pour la Raspberry Pi.

## 📁 Structure du Projet
- `src/detection/` : Logique de vision par ordinateur.
- `src/control/` : Algorithme de gestion des feux.
- `src/hardware/` : Communication avec les microcontrôleurs.
- `config.yaml` : Tous les réglages (temps, seuils, ports).
