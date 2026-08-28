# Travel Assistant

> Asistente de planificación de viajes con IA de pila completa: orquestación multi-agente, streaming en tiempo real y flujos de aprobación human-in-the-loop.

[![Next.js](https://img.shields.io/badge/Next.js-14-black)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-009688)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.0.34-blue)](https://langchain-ai.github.io/langgraph/)

---

## ¿Qué es?

Una aplicación que permite a los usuarios planificar viajes a través de un asistente conversacional. El backend, construido con LangGraph, orquesta múltiples agentes (buscador de destinos, planificador de actividades, optimizador de presupuesto, gestor de aprobaciones, etc.) para construir y refinar recomendaciones de viaje. El frontend de Next.js ofrece una **vista única de planificación para el usuario final** (mobile-first) y una **demo técnica** con los paneles de seguimiento del sistema.

## Vistas de la aplicación

| Ruta    | Descripción                                                                                                                     |
|---------|---------------------------------------------------------------------------------------------------------------------------------|
| `/`     | **Planificador de viajes** — vista única pensada para el usuario: tarjeta de ubicación (permiso GPS, respaldo por IP y clima real) seguida de un flujo coherente de chat / formulario progresivo y recomendaciones personalizadas. |
| `/demo` | **Demo técnica** — paneles de desarrollo (estado del sistema, grafo de agentes, flujo LangGraph, aprobaciones humanas, monitor de ejecución, chat, búsqueda de destinos y actividades) y la ficha tecnológica del proyecto. |

## Características

- **Vista única de planificación** — experiencia mobile-first: ubicación → chat o formulario → recomendaciones en una sola pantalla
- **Contexto de ubicación persistente** — ciudad, clima y temporada se guardan para no volver a solicitarlos en cada visita
- **Planificación multi-agente** — varios agentes especializados cooperan para generar planes de viaje
- **Chat conversacional** — respuestas en streaming (SSE) del asistente
- **Aprobaciones human-in-the-loop** — las recomendaciones costosas o arriesgadas se pausan y esperan confirmación del usuario
- **Observabilidad en vivo** — logs de ejecución, visualización del grafo de agentes y dashboard de salud del backend (en `/demo`)
- **Geolocalización y clima** — GPS con geocodificación inversa (OpenStreetMap), respaldo por IP y clima en tiempo real (Open-Meteo)
- **Formulario progresivo** — configuración del viaje paso a paso (propósito, actividades, viajeros, etc.)

## Stack Tecnológico

| Capa            | Tecnologías                                        |
|-----------------|----------------------------------------------------|
| Frontend        | Next.js 14, TypeScript, TailwindCSS, Zustand, Axios |
| Backend         | FastAPI, LangGraph, LangChain, OpenAI GPT-4 / Grok  |
| Observabilidad  | LangSmith                                          |

## Estructura del proyecto

```
Travel_Assistant/
├── backend/     # API multi-agente: FastAPI + LangGraph
└── frontend/    # Aplicación web Next.js 14 (planificador + demo técnica)
```

Documentación detallada:
- [Documentación del backend](./backend/README.md)
- [Documentación del frontend](./frontend/README.md)

## Flujo de trabajo del repositorio

El repositorio sigue un flujo sencillo de dos ramas:

```
main      -> estable, listo para producción
develop   -> rama de integración; todo el trabajo de funcionalidades llega aquí primero
feature/* -> ramas de corta duración creadas desde develop, fusionadas mediante PRs
```

- **`develop`** es la rama de trabajo por defecto donde se integran los cambios de backend y frontend.
- El trabajo nuevo siempre se crea desde `develop` (p. ej. `feature/chat-streaming`).
- **`main`** solo recibe merges de `develop` cuando una versión está lista para publicarse.

## Inicio rápido

### Requisitos previos

- Node.js 18+ y npm
- Python 3.10+
- Una clave de OpenAI (o una clave de Grok como proveedor alternativo de LLM)

### 1. Iniciar el backend

```bash
cd backend
python -m venv .venv            # crear el entorno virtual
.venv\Scripts\activate          # Windows      (macOS/Linux: source .venv/bin/activate)
cp .env.example .env            # y añadir tu OPENAI_API_KEY
pip install -r requirements.txt # instalar dependencias
bash restart_backend.sh         # o: .venv\Scripts\python.exe run.py
```

La API queda disponible en `http://localhost:8000` con documentación interactiva en `http://localhost:8000/docs`.

### 2. Iniciar el frontend

```bash
cd frontend
npm install                     # instalar dependencias
cp .env.example .env.local      # configurar NEXT_PUBLIC_API_URL
npm run dev                     # iniciar el servidor de desarrollo
```

Abre `http://localhost:3000` en tu navegador: verás el planificador (`/`) y, desde su pie de página, el acceso a la demo técnica (`/demo`).

---

**Creado por [Lazaroth93](https://github.com/Lazaroth93)**