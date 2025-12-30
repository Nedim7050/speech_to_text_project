@echo off
cd /d "%~dp0"
echo === Préparation du dépôt ===

REM Vérifier Git
git --version >nul 2>nul || (echo Git non trouvé. Installez Git: https://git-scm.com && pause & exit /b)

REM Init si nécessaire
if not exist .git (
  git init
  git branch -M main
  echo Repository initialisé.
)

REM Installer Git LFS et tracker .joblib
git lfs version >nul 2>nul || (echo Installation de Git LFS... & git lfs install)
git lfs install
git lfs track "*.joblib"
echo *.joblib filter=lfs diff=lfs merge=lfs -text > .gitattributes

REM Créer .gitignore et README si manquant
if not exist .gitignore (
  echo __pycache__/ > .gitignore
  echo .ipynb_checkpoints/ >> .gitignore
  echo .venv/ >> .gitignore
  echo .env >> .gitignore
  echo .gitignore créé.
)
if not exist README.md (
  echo # speech_to_text_project > README.md
  echo README.md créé.
)

REM Ajouter et committer
git add .gitattributes .gitignore README.md 2>nul
git add .
git commit -m "Initial commit (with LFS setup)" || echo "Rien à committer."

REM Config remote (modifiez l'URL si besoin)
git remote remove origin 2>nul
git remote add origin https://github.com/Nedim7050/speech_to_text_project.git

echo === Push vers GitHub (authentification requise) ===
REM Pushing may prompt for credentials; recommend using gh auth login before running this script
git push -u origin main
if %errorlevel% neq 0 (
  echo Erreur lors du push. Si c'est une erreur d'authentification, faites 'gh auth login' ou utilisez un PAT.
) else (
  echo Push réussi !
)

echo === Fin ===
pause
