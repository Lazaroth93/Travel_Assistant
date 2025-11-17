#!/bin/bash
# Script para reiniciar el backend con los nuevos cambios

echo "🔄 Reiniciando Travel Assistant Backend..."
echo ""

# Ir al directorio del backend
cd "$(dirname "$0")"

# Verificar que existe el entorno virtual
if [ ! -d ".venv" ]; then
    echo "❌ Error: No se encontró el entorno virtual .venv"
    echo "Por favor, ejecuta primero: python -m venv .venv && .venv/Scripts/pip install -r requirements.txt"
    exit 1
fi

# Verificar archivo .env
if [ ! -f ".env" ]; then
    echo "⚠️  Advertencia: No se encontró el archivo .env"
    echo "Asegúrate de tener configuradas las variables de entorno"
fi

echo "✅ Entorno virtual encontrado"
echo "✅ Iniciando servidor FastAPI..."
echo ""
echo "📍 URL: http://localhost:8000"
echo "📚 Docs: http://localhost:8000/docs"
echo ""
echo "Presiona Ctrl+C para detener el servidor"
echo "================================================================"
echo ""

# Iniciar el servidor
.venv/Scripts/python.exe run.py
