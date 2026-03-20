# ============================================================
# Dockerfile — Projet Django (kinera-filmfixers)
# Python 3.11 | Gunicorn | WhiteNoise | WeasyPrint
# ============================================================

# 1. Image de base : Python 3.11 (identique au serveur de prod)
FROM python:3.11-slim

# 2. Variables d'environnement Python
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 3. Dépendances système
#    - build-essential, pkg-config     : compilation de paquets C (mysqlclient, etc.)
#    - default-libmysqlclient-dev      : client MySQL
#    - libpq-dev                       : client PostgreSQL
#    - libjpeg-dev, zlib1g-dev         : Pillow (traitement d'images)
#    - libpango*, libcairo2, libffi-dev: WeasyPrint (génération PDF)
#    - shared-mime-info, fonts-dejavu  : polices par défaut pour WeasyPrint
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    pkg-config \
    default-libmysqlclient-dev \
    libpq-dev \
    libjpeg-dev \
    zlib1g-dev \
    libpango-1.0-0 \
    libpangocairo-1.0-0 \
    libpangoft2-1.0-0 \
    libcairo2 \
    libffi-dev \
    shared-mime-info \
    fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

# 4. Répertoire de travail dans le conteneur
WORKDIR /app

# 5. Installer les dépendances Python en premier (cache Docker optimisé)
COPY API/backend/requirements.txt ./requirements.txt
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# 6. Copier le code source du backend Django
COPY API/backend/ .

# 7. Créer les répertoires nécessaires au runtime
RUN mkdir -p /app/staticfiles /app/media /app/logs

# 8. Script d'entrée (migrations + collectstatic + gunicorn)
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# 9. Exposer le port de l'application
EXPOSE 8000

# 10. Lancer le script d'entrée au démarrage du conteneur
ENTRYPOINT ["/entrypoint.sh"]
