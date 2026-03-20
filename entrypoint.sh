#!/bin/sh
# ============================================================
# entrypoint.sh — Script de démarrage du conteneur Django
# Exécuté à chaque lancement du conteneur
# ============================================================

set -e  # Arrêter immédiatement si une commande échoue

echo "============================================="
echo "  Démarrage du projet kinera-filmfixers"
echo "============================================="

# 0. Attendre que PostgreSQL soit disponible
echo "[0/3] En attente de PostgreSQL..."
until python -c "
import os, sys
try:
    import psycopg2
    conn = psycopg2.connect(
        dbname=os.environ.get('POSTGRES_DB', 'kinera_db'),
        user=os.environ.get('POSTGRES_USER', 'kinera_user'),
        password=os.environ.get('POSTGRES_PASSWORD', 'kinera_password'),
        host=os.environ.get('POSTGRES_HOST', 'db'),
        port=os.environ.get('POSTGRES_PORT', '5432'),
    )
    conn.close()
    sys.exit(0)
except Exception:
    sys.exit(1)
"; do
    echo "   PostgreSQL non disponible, nouvelle tentative dans 2s..."
    sleep 2
done
echo "   PostgreSQL prêt !"

# 1. Appliquer les migrations de base de données
echo "[1/3] Application des migrations..."
python manage.py migrate --noinput

# 2. Collecter les fichiers statiques (CSS, JS, images)
echo "[2/3] Collecte des fichiers statiques..."
python manage.py collectstatic --noinput --clear

# 3. Lancer Gunicorn (serveur WSGI de production)
#    PORT            : port défini dynamiquement par Railway (défaut 8000)
#    WEB_CONCURRENCY : nombre de workers (défaut 2)
#    --timeout 120   : délai max par requête (120s pour les vidéos lourdes)
echo "[3/3] Lancement de Gunicorn sur le port ${PORT:-8000}..."
exec gunicorn backend.wsgi:application \
    --bind "0.0.0.0:${PORT:-8000}" \
    --workers "${WEB_CONCURRENCY:-2}" \
    --timeout 120 \
    --access-logfile - \
    --error-logfile -
