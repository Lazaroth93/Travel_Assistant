# Backend - Travel Assistant API

## Instalación

```bash
cd backend
python -m venv venv

# En Windows
venv\Scripts\activate

# En Mac/Linux
source venv/bin/activate

pip install -r requirements.txt
```

## Configuración

1. Copiar `.env.example` a `.env`
2. Agregar tu API key de OpenAI
3. (Opcional) Configurar LangSmith para observabilidad

```bash
cp .env.example .env
# Editar .env con tus credenciales
```

## Ejecución

```bash
python run.py
```

La API estará disponible en `http://localhost:8000`

### Documentación interactiva (Swagger UI)
- `http://localhost:8000/docs`

### ReDoc
- `http://localhost:8000/redoc`

## Endpoints principales

### Búsqueda de destinos
```bash
POST /api/search-destinations
{
    "query": "playa",
    "budget": "medio"
}
```

### Actividades de un destino
```bash
POST /api/get-activities
{
    "destination": "París",
    "activity_type": "cultural"
}
```

### Información de destino
```bash
POST /api/get-destination-info
{
    "destination": "París"
}
```

### Recomendaciones personalizadas
```bash
POST /api/get-recommendation
{
    "budget": "medio",
    "duration_days": 7,
    "preferences": "cultural, playa"
}
```

### Human-in-the-loop: Aprobación
```bash
POST /api/request-approval
{
    "action_id": "action_123",
    "approved": true,
    "feedback": "Aprobado para proceder"
}
```

## Estructura del proyecto

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # API FastAPI principal
│   ├── config.py            # Configuración
│   ├── tools/
│   │   ├── __init__.py
│   │   └── travel_tools.py  # Herramientas del agente
│   └── agents/
│       ├── __init__.py
│       └── travel_agent.py  # Agente LangGraph
├── run.py                   # Script de ejecución
├── requirements.txt         # Dependencias
├── .env.example             # Variables de entorno
└── README.md               # Este archivo
```

## Herramientas disponibles

1. **search_destinations**: Busca destinos por criterios
2. **get_activities**: Obtiene actividades de un destino
3. **get_destination_info**: Información detallada
4. **get_travel_recommendation**: Recomendaciones personalizadas
5. **request_human_approval**: Point de human-in-the-loop

## Observabilidad con LangSmith

Para habilitar tracking con LangSmith:

1. Obtener API key en https://smith.langchain.com/
2. Agregar a `.env`:
```
LANGSMITH_API_KEY=your_key
LANGSMITH_ENABLED=true
```

Luego acceder a https://smith.langchain.com/ para ver logs de ejecución.

## Notas de desarrollo

- El agente actualmente usa simulación de datos para rápido desarrollo
- En producción, integrar APIs reales (Google Places, Tripadvisor, etc.)
- El punto de human-in-the-loop está implementado en `/api/request-approval`
