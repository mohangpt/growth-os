#!/usr/bin/env bash
set -e

echo "=========================================="
echo "🚀 Quick Commerce Growth OS - Setup & Boot"
echo "=========================================="

# Determine Docker Compose command
if command -v docker-compose &> /dev/null; then
    DOCKER_COMPOSE="docker-compose"
elif docker compose version &> /dev/null; then
    DOCKER_COMPOSE="docker compose"
else
    echo "❌ Error: Neither docker-compose nor docker compose plugin found."
    exit 1
fi

echo "📦 Building and starting Docker containers using '$DOCKER_COMPOSE'..."
$DOCKER_COMPOSE up -d --build

echo "⌛ Waiting for services to become healthy..."

ODOO_URL="http://localhost:8069"
API_URL="http://localhost:8000/docs"

MAX_RETRIES=60
RETRY_INTERVAL=3

check_url() {
    local url=$1
    local status
    status=$(curl -s -o /dev/null -w "%{http_code}" -L "$url" || echo "000")
    if [ "$status" -eq 200 ]; then
        return 0
    else
        return 1
    fi
}

echo "🔍 Checking Analytics API ($API_URL)..."
count=0
until check_url "$API_URL"; do
    count=$((count + 1))
    if [ $count -ge $MAX_RETRIES ]; then
        echo "❌ Timeout waiting for Analytics API to return HTTP 200."
        exit 1
    fi
    echo "   Attempt $count/$MAX_RETRIES: Analytics API not ready yet. Retrying in ${RETRY_INTERVAL}s..."
    sleep $RETRY_INTERVAL
done
echo "✅ Analytics API is UP and HEALTHY (HTTP 200)."

echo "🔍 Checking Odoo Web Server ($ODOO_URL)..."
count=0
until check_url "$ODOO_URL"; do
    count=$((count + 1))
    if [ $count -ge $MAX_RETRIES ]; then
        echo "❌ Timeout waiting for Odoo Web Server to return HTTP 200."
        exit 1
    fi
    echo "   Attempt $count/$MAX_RETRIES: Odoo web server not ready yet. Retrying in ${RETRY_INTERVAL}s..."
    sleep $RETRY_INTERVAL
done
echo "✅ Odoo Web Server is UP and HEALTHY (HTTP 200)."

echo "=========================================="
echo "🎉 All services are up, healthy, and running!"
echo "   - Odoo 17 Web Interface: http://localhost:8069"
echo "   - FastAPI Analytics API:  http://localhost:8000/docs"
echo "=========================================="
