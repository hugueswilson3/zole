# 🐳 Guide Docker — Projet kinera-filmfixers

> **Date :** Mars 2026  
> **Stack :** Django 5.2 · Python 3.11 · Gunicorn · WhiteNoise · SQLite

---

## 📋 Table des matières

1. [Pourquoi Docker ?](#1-pourquoi-docker)
2. [Structure des fichiers Docker](#2-structure-des-fichiers-docker)
3. [Explication du Dockerfile](#3-explication-du-dockerfile)
4. [Explication du docker-compose.yml](#4-explication-du-docker-composeyml)
5. [Explication de entrypoint.sh](#5-explication-de-entrypointsh)
6. [Configuration de l'environnement (.env)](#6-configuration-de-lenvironnement-env)
7. [Modifications apportées à settings.py](#7-modifications-apportées-à-settingspy)
8. [Problèmes corrigés](#8-problèmes-corrigés)
9. [Commandes pour construire et lancer le projet](#9-commandes-pour-construire-et-lancer-le-projet)
10. [Commandes utiles](#10-commandes-utiles)
11. [Architecture du conteneur](#11-architecture-du-conteneur)
12. [Dépannage (Troubleshooting)](#12-dépannage-troubleshooting)

---

## 1. Pourquoi Docker ?

Docker permet de **packager votre application et toutes ses dépendances** dans un conteneur isolé. Avantages :

| Sans Docker | Avec Docker |
|-------------|-------------|
| "Ça marche sur ma machine" | Même comportement partout |
| Installation manuelle de Python, libs système | Automatique via Dockerfile |
| Conflits de versions entre projets | Isolation totale |
| Déploiement compliqué | `docker compose up` suffit |

---

## 2. Structure des fichiers Docker

```
projet_production/
├── Dockerfile          ← Recette pour construire l'image
├── docker-compose.yml  ← Orchestration des services (web, db…)
├── entrypoint.sh       ← Script lancé au démarrage du conteneur
├── .env                ← Variables secrètes (ne PAS committer sur Git)
├── .env.example        ← Modèle de .env à partager
└── API/
    └── backend/        ← Code Django (copié dans le conteneur)
```

---

## 3. Explication du Dockerfile

Le **Dockerfile** est la "recette" pour construire une image Docker.  
Chaque instruction `RUN`, `COPY`, `FROM` crée une **couche (layer)** dans l'image.

```
┌─────────────────────────────────────────────────┐
│  FROM python:3.11-slim                          │ ← Image de base (OS + Python)
├─────────────────────────────────────────────────┤
│  ENV PYTHONDONTWRITEBYTECODE PYTHONUNBUFFERED   │ ← Variables d'env Python
├─────────────────────────────────────────────────┤
│  RUN apt-get install ...                        │ ← Libs système (MySQL, Pillow, PDF)
├─────────────────────────────────────────────────┤
│  WORKDIR /app                                   │ ← Dossier de travail dans le conteneur
├─────────────────────────────────────────────────┤
│  COPY requirements.txt + pip install            │ ← Dépendances Python (mis en cache)
├─────────────────────────────────────────────────┤
│  COPY API/backend/ .                            │ ← Code source Django
├─────────────────────────────────────────────────┤
│  COPY entrypoint.sh + chmod +x                 │ ← Script de démarrage
├─────────────────────────────────────────────────┤
│  EXPOSE 8000                                    │ ← Port exposé
├─────────────────────────────────────────────────┤
│  ENTRYPOINT ["/entrypoint.sh"]                  │ ← Commande au lancement
└─────────────────────────────────────────────────┘
```

### Pourquoi `python:3.11-slim` ?

- `3.11` : correspond exactement à votre version de production (venv Python 3.11)
- `slim` : image minimaliste (~150MB vs ~900MB pour l'image complète)

### Pourquoi copier `requirements.txt` AVANT le code ?

```dockerfile
COPY requirements.txt .       ← couche A
RUN pip install ...           ← couche B (mise en cache si A n'a pas changé)
COPY API/backend/ .           ← couche C
```

Si vous modifiez uniquement votre code (pas requirements.txt), Docker **réutilise le cache** des couches A et B → rebuild beaucoup plus rapide !

### Dépendances système ajoutées

| Paquet | Rôle |
|--------|------|
| `build-essential` | Compilateur C (pour mysqlclient) |
| `pkg-config` | Détection des libs système |
| `default-libmysqlclient-dev` | MySQL |
| `libpq-dev` | PostgreSQL |
| `libjpeg-dev`, `zlib1g-dev` | Pillow (images) |
| `libpango*`, `libcairo2` | WeasyPrint (génération PDF) |
| `libffi-dev` | Certaines dépendances Python |
| `fonts-dejavu-core` | Polices pour WeasyPrint/PDF |

---

## 4. Explication du docker-compose.yml

`docker-compose.yml` orchestre vos services. Actuellement : 1 service (`web`).

```yaml
services:
  web:
    build: .              # Utilise le Dockerfile à la racine
    container_name: kinera_web
    restart: unless-stopped   # Redémarre si crash (pas si vous faites docker stop)
    ports:
      - "8000:8000"       # PORT_HOTE:PORT_CONTENEUR
    env_file:
      - .env              # Charge les variables du fichier .env
    volumes:
      - media_data:/app/media        # Fichiers uploadés
      - static_data:/app/staticfiles # Fichiers CSS/JS collectés
      - ./API/backend/db.sqlite3:/app/db.sqlite3  # Base de données
      - ./API/backend/logs:/app/logs              # Logs
```

### Volumes : pourquoi c'est important ?

Un conteneur est **éphémère** : sans volumes, toutes les données (photos, vidéos uploadées, base de données) seraient **perdues** à chaque `docker compose down`.

```
Machine hôte                    Conteneur Docker
─────────────────────────────────────────────────
./API/backend/db.sqlite3  ←──→  /app/db.sqlite3
./API/backend/logs/       ←──→  /app/logs/
[volume Docker media_data]←──→  /app/media/
[volume Docker static_data]←──→ /app/staticfiles/
```

---

## 5. Explication de entrypoint.sh

Ce script s'exécute **à chaque démarrage du conteneur** :

```bash
# Étape 1 : Migrations
python manage.py migrate --noinput
# → Crée/met à jour les tables de la base de données

# Étape 2 : Fichiers statiques
python manage.py collectstatic --noinput --clear
# → Rassemble tous les CSS/JS/images dans /app/staticfiles/
# → WhiteNoise les sert directement depuis Gunicorn (sans Nginx)

# Étape 3 : Gunicorn (serveur de production)
exec gunicorn backend.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers 3 \
    --timeout 120
# → Lance 3 processus worker pour gérer les requêtes HTTP
```

> ⚠️ `exec` est important : il remplace le shell par Gunicorn, ce qui permet à Docker de gérer correctement les signaux SIGTERM (arrêt propre).

---

## 6. Configuration de l'environnement (.env)

```bash
# Copier le modèle
cp .env.example .env

# Éditer le fichier
nano .env
```

Variables **obligatoires** pour la production :

```env
DEBUG=False
SECRET_KEY=une-clé-secrète-de-50-caractères-minimum
ALLOWED_HOSTS=votre-domaine.com,www.votre-domaine.com
```

> ⚠️ Ne jamais committer le fichier `.env` sur Git ! Ajoutez `.env` dans `.gitignore`.

---

## 7. Modifications apportées à settings.py

Trois modifications pour rendre Django compatible avec Docker :

### a) Variables d'environnement dynamiques
```python
# Avant (statique, dangereux)
SECRET_KEY = 'django-insecure-...'
DEBUG = True
ALLOWED_HOSTS = []

# Après (lu depuis .env)
SECRET_KEY = os.environ.get('SECRET_KEY', 'fallback-dev-key')
DEBUG = os.environ.get('DEBUG', 'True') == 'True'
ALLOWED_HOSTS = [h.strip() for h in os.environ.get('ALLOWED_HOSTS', 'localhost').split(',')]
```

### b) WhiteNoise middleware (fichiers statiques sans Nginx)
```python
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # ← AJOUTÉ (2e position)
    ...
]
```

### c) STATIC_ROOT pour collectstatic
```python
STATIC_ROOT = BASE_DIR / 'staticfiles'  # ← AJOUTÉ
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'
```

---

## 8. Problèmes corrigés

| Problème | Ancien | Corrigé |
|----------|--------|---------|
| Mauvaise version Python | `python:3.10-slim` | `python:3.11-slim` |
| Mauvais module WSGI | `project.wsgi:application` | `backend.wsgi:application` |
| Dépendances WeasyPrint manquantes | Absent | `libpango*`, `libcairo2`, `libffi-dev` |
| `pkg-config` manquant | Absent | Ajouté (requis par mysqlclient) |
| Pas de collectstatic | Absent | Ajouté dans entrypoint.sh |
| `STATIC_ROOT` non défini | Absent | Ajouté dans settings.py |
| `ALLOWED_HOSTS = []` bloque Docker | Statique | Dynamique via .env |
| Pas de volumes pour les données | Absent | media, static, db, logs |
| docker-compose trop minimal | 7 lignes | Complet avec volumes, restart, healthcheck |
| `whitenoise` non configuré | Dans requirements mais ignoré | Middleware + storage ajoutés |

---

## 9. Commandes pour construire et lancer le projet

### Première fois (ou après modification du Dockerfile/requirements.txt)

```bash
# 1. Se placer à la racine du projet
cd /home/star/Desktop/projet_production

# 2. Créer le fichier .env depuis le modèle
cp .env.example .env
# Éditer .env avec vos vraies valeurs :
nano .env

# 3. Construire l'image Docker
docker compose build

# 4. Lancer le conteneur en arrière-plan
docker compose up -d

# 5. Vérifier que tout fonctionne
docker compose logs -f
```

### Après une modification du code Django

```bash
# Reconstruire et relancer
docker compose up -d --build
```

### Arrêter le projet

```bash
docker compose down          # Arrête et supprime les conteneurs (données préservées)
docker compose down -v       # ⚠️  Supprime aussi les volumes (perte des données!)
```

---

## 10. Commandes utiles

```bash
# Voir les logs en temps réel
docker compose logs -f web

# Ouvrir un shell dans le conteneur
docker exec -it kinera_web bash

# Lancer une commande Django depuis l'hôte
docker exec kinera_web python manage.py createsuperuser
docker exec kinera_web python manage.py shell
docker exec kinera_web python manage.py makemigrations
docker exec kinera_web python manage.py migrate

# Voir l'état des conteneurs
docker compose ps

# Voir les images Docker
docker images

# Nettoyer les images inutilisées
docker image prune
```

---

## 11. Architecture du conteneur

```
┌──────────────────────────────────────────────────────┐
│                  Machine hôte (Linux)                │
│                                                      │
│  http://localhost:8000                               │
│          │                                           │
│  ┌───────▼──────────────────────────────────────┐   │
│  │         Conteneur Docker: kinera_web          │   │
│  │                                              │   │
│  │  entrypoint.sh                               │   │
│  │   ├── migrate                                │   │
│  │   ├── collectstatic                          │   │
│  │   └── Gunicorn :8000                         │   │
│  │         │                                    │   │
│  │         ├── Worker 1 ──► Django App          │   │
│  │         ├── Worker 2 ──► Django App          │   │
│  │         └── Worker 3 ──► Django App          │   │
│  │                 │                            │   │
│  │         ┌───────┴────────┐                   │   │
│  │         │   WhiteNoise   │ (fichiers static) │   │
│  │         │   SQLite DB    │ (via volume)       │   │
│  │         │   Media files  │ (via volume)       │   │
│  └──────────────────────────────────────────────┘   │
│                                                      │
└──────────────────────────────────────────────────────┘
```

---

## 12. Dépannage (Troubleshooting)

### ❌ `ModuleNotFoundError: No module named 'backend'`
**Cause :** Le répertoire de travail est incorrect ou le WSGI path est mauvais.  
**Vérification :** `docker exec kinera_web ls /app` → vous devez voir `manage.py`, `backend/`, `produition/`

### ❌ `django.core.exceptions.ImproperlyConfigured: ALLOWED_HOSTS`
**Cause :** Le fichier `.env` n'existe pas ou `ALLOWED_HOSTS` est vide.  
**Fix :** `cp .env.example .env` puis renseigner `ALLOWED_HOSTS=localhost,127.0.0.1`

### ❌ Erreur lors de `pip install mysqlclient`
**Cause :** `pkg-config` ou `default-libmysqlclient-dev` manquant dans l'image.  
**Fix :** Déjà corrigé dans le nouveau Dockerfile. Faire `docker compose build --no-cache`.

### ❌ Les fichiers statiques (CSS/JS) ne s'affichent pas
**Cause :** `STATIC_ROOT` non défini ou `collectstatic` non exécuté.  
**Fix :** Déjà corrigé. Vérifier dans les logs que `[2/3] Collecte des fichiers statiques...` apparaît.

### ❌ Les photos/vidéos uploadées disparaissent après redémarrage
**Cause :** Volume `media_data` non configuré.  
**Fix :** Déjà corrigé dans docker-compose.yml.

### ❌ WeasyPrint / génération PDF échoue
**Cause :** Librairies système `libpango` ou `libcairo2` manquantes.  
**Fix :** Déjà corrigé dans le Dockerfile.

### Voir les logs d'erreur complets
```bash
docker compose logs web 2>&1 | grep -i error
docker exec kinera_web cat /app/logs/email.log
```
