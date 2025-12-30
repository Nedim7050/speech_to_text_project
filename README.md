# speech_to_text_project

Petit projet de reconnaissance vocale (mots isolés) utilisé pour apprentissage et démonstration.

## Contenu
- `app/` : application / scripts
- `data/` : dataset (ex. Google Speech Commands small subset)
- `models/` : modèles entraînés (fichiers `.joblib` suivis via Git LFS)
- `notebooks/` : notebooks d'exploration et d'entraînement

## Installation
1. Créer un environnement Python (ex. venv) :
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Installer Git LFS (requis pour les fichiers `.joblib`).

## Usage
- Ouvrir les notebooks dans `notebooks/` pour reproduire les étapes d'entraînement.
- Les modèles entraînés sont dans `models/` (pouvant être volumineux - gérés par Git LFS).

## Remarques sur Git LFS
Ce dépôt utilise **Git LFS** pour les fichiers binaires (`.joblib`). Si vous clonez le dépôt, installez `git lfs` puis exécutez `git lfs install`.

## Contribution
- Ouvrez une issue ou soumettez une PR.
- Respectez le `.gitignore` et n'ajoutez pas de clés/secret files.

## Licence
(à ajuster) MIT
