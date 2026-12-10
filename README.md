# 🏆 InsightGuard: observabilidad para agentes de IA

**1er lugar en la Hackathon Equifax 2025.**

InsightGuard registra y evalúa cada respuesta de un agente de IA: qué herramientas usó, cuántos tokens consumió, cuánto costó y qué tan confiable es lo que respondió. En la interfaz aparece con el nombre **CheckAI**.

Es un prototipo construido durante una hackathon (diciembre de 2025), con ajustes posteriores para dejarlo ordenado.

## Qué hace

| Capa | Descripción |
|---|---|
| **Agente** | Agente de LangChain con herramientas, entre ellas búsqueda web con DuckDuckGo |
| **Auditoría** | Guarda en `data/auditoria_eventos.txt` el prompt, modelo, herramientas, pasos intermedios, respuesta, tokens y costo estimado |
| **Juez (LLM-as-a-judge)** | Un segundo modelo califica la respuesta de 0 a 10 y justifica la nota |
| **Toxicidad** | Puntaje de 0 a 1 con etiquetas, mediante salida estructurada (Pydantic) |
| **Groundedness** | Divide la respuesta en afirmaciones, busca contexto con FAISS y clasifica cada una como `SUPPORTED`, `UNSUPPORTED` o `UNDECIDABLE` |
| **Dashboard** | Latencia, tokens, costo e historial de consultas en Streamlit |

```mermaid
flowchart LR
    U[Consulta] --> A[Agente + herramientas]
    A --> L[Registro de auditoría]
    A --> G[Groundedness con FAISS]
    A --> T[Toxicidad]
    A --> J[Juez]
    L --> D[Dashboard Streamlit]
    T --> D
    J --> D
```

### Alcance actual

- La verificación de groundedness contrasta contra un documento de prueba (`documentos_de_prueba/informe`) y muestra el resultado en la consola, todavía no en el dashboard.
- No incluye pruebas automatizadas.

## Stack

Python 3.11+ · LangChain · GitHub Models (API compatible con OpenAI) · FAISS · HuggingFace Embeddings (`all-MiniLM-L6-v2`) · Pydantic · Streamlit

## Instalación

```bash
git clone https://github.com/Alex-mk2/Hackaton2025.git
cd Hackaton2025
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env_example .env
```

Completa el archivo `.env`:

| Variable | Valor |
|---|---|
| `GITHUB_TOKEN` | Tu token de GitHub con acceso a GitHub Models |
| `MODEL_NAME` | Modelo del agente, por ejemplo `gpt-4o-mini` |
| `JUEZ_MODEL` | Modelo del juez, por ejemplo `gpt-4o-mini` |

Ejecuta desde la raíz del proyecto:

```bash
streamlit run main.py
```

El endpoint del modelo (`base_url`) es el que usamos en la hackathon; si deja de responder, hay que actualizarlo.

## Equipo: los 5 fantásticos

Ingeniería, Universidad de Santiago de Chile (USACH):

- **Alex Mellado** (arquitectura técnica)
- **Sebastian Aliaga**
- **Javiera Vergara**
- **David Martínez**
- **Javier Salas**
