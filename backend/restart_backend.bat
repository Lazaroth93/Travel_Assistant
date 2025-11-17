@echo off
REM Script para reiniciar el backend en Windows

echo 🔄 Reiniciando Travel Assistant Backend...
echo.

cd /d %~dp0

if not exist ".venv" (
    echo ❌ Error: No se encontró el entorno virtual .venv
    echo Por favor, ejecuta primero: python -m venv .venv
    exit /b 1
)

if not exist ".env" (
    echo ⚠️  Advertencia: No se encontró el archivo .env
    echo Asegúrate de tener configuradas las variables de entorno
)

echo ✅ Entorno virtual encontrado
echo ✅ Iniciando servidor FastAPI...
echo.
echo 📍 URL: http://localhost:8000
echo 📚 Docs: http://localhost:8000/docs
echo.
echo Presiona Ctrl+C para detener el servidor
echo ================================================================
echo.

.venv\Scripts\python.exe run.py
