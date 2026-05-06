# 🏆 InsightGuard: Orquestador de Agentes RAG para Observabilidad Escalable

Este proyecto fue desarrollado en el marco de la **Hackathon Equifax 2025**, obteniendo el **1er Lugar**. La solución consiste en una plataforma de observabilidad inteligente que utiliza arquitecturas de Generación Aumentada por Recuperación (RAG) para procesar y analizar grandes volúmenes de datos mediante agentes de IA.

## 🚀 El Equipo (Los 5 Fantásticos)
El éxito de este proyecto fue el resultado de una colaboración interdisciplinaria de ingenieros de la **USACH**:
* **Alex Mellado** 
* **Sebastian Aliaga** 
* **Javiera Vergara** 
* **David Martínez** 
* **Javier Salas** 

## 🎯 El Desafío
El objetivo fue construir una herramienta capaz de transformar datos complejos y masivos (logs, métricas y bases de datos) en *insights* accionables en tiempo real, permitiendo a los equipos de TI realizar consultas en lenguaje natural sobre infraestructuras críticas.

## 🛠️ Stack Tecnológico
* **Lenguaje:** Python 3.11+
* **Orquestación de IA:** LangChain & OpenAI GPT-4o
* **Frontend:** Streamlit (Prototipado rápido y funcional)
* **Evaluación de Métricas:** Ragas (Framework de validación científica)
* **Procesamiento de Datos:** Pandas, NumPy & Vector Databases (FAISS/Chroma)

## 🏗️ Arquitectura del Sistema
La solución implementa una tubería (pipeline) de **RAG Avanzado**:
1.  **Ingesta:** Procesamiento de datos crudos y generación de embeddings.
2.  **Recuperación (Retrieval):** Búsqueda semántica en bases de datos vectoriales.
3.  **Agentes:** Orquestación de lógica mediante LangChain para determinar si la respuesta requiere herramientas externas o análisis matemático profundo.
4.  **Evaluación:** Uso de **Ragas** para medir la fidelidad (*Faithfulness*) y relevancia de las respuestas generadas, garantizando una arquitectura libre de alucinaciones.

## 📊 Evaluación y Métricas
Para asegurar la fiabilidad técnica del sistema, implementamos un módulo de evaluación continua con **Ragas**, monitoreando:
* **Faithfulness:** Precisión de la respuesta basada en los documentos recuperados.
* **Answer Relevance:** Qué tan bien responde el agente a la duda real del usuario.

## ⚙️ Instalación y Configuración

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/Alex-mk2/Hackaton2025.git
   